// Irradiance probes in the local frame of a real group of buildings.
// Trace against the render surfaces, not the simplified collision shell.
// The daylight and artificial light terms are stored separately so the game
// can relight the volume at night and in changing weather.
#include <algorithm>
#include <atomic>
#include <cmath>
#include <thread>
#include <vector>
#include <cstdint>
#include <limits>
#include <array>

namespace {
using namespace std;
struct V {
    float x,y,z;
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator*(float k)const{return {x*k,y*k,z*k};}
    float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
    V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    float norm()const{return sqrt(dot(*this));}
    V unit()const{return *this*(1.f/max(.00001f,norm()));}
    float axis(int k)const{return k==0?x:k==1?y:z;}
    V low(V a)const{return {min(x,a.x),min(y,a.y),min(z,a.z)};}
    V high(V a)const{return {max(x,a.x),max(y,a.y),max(z,a.z)};}
};
struct Lamp {V pos;float power;float radius;};
struct Tri {V a,b,c,pigment;};
struct Triangle {V a,u,v,n,rho;};
struct Span {
    V lo={1.e8f,1.e8f,1.e8f},hi={-1.e8f,-1.e8f,-1.e8f};
    void add(V p){lo=lo.low(p);hi=hi.high(p);}
    float area()const{auto s=hi-lo;return s.x*s.y+s.y*s.z+s.z*s.x;}
};
struct Node {
    Span bounds;
    int right=0,first=0,end=0;
    int axis=0;
};
struct Ray {
    V o,d,inv;
    Ray(V p,V dir):o(p),d(dir){
        auto f=[](float x){return abs(x)<1.e-8f?1.e8f:1.f/x;};
        inv={f(d.x),f(d.y),f(d.z)};
    }
    bool overlaps(const Span &b,float far)const{
        const V a=b.lo-o,z=b.hi-o;
        const float i=a.x*inv.x,j=z.x*inv.x,k=a.y*inv.y,l=z.y*inv.y,u=a.z*inv.z,v=z.z*inv.z;
        float s=max(max(min(i,j),min(k,l)),max(.002f,min(u,v)));
        float t=min(min(max(i,j),max(k,l)),min(far,max(u,v)));
        return s<=t;
    }
    float hit(const Triangle &t)const{
        V a=d.cross(t.v);
        float det=t.u.dot(a);
        if(abs(det)<.000000001f)return 1e8f;
        V b=o-t.a;
        float invDet=1.f/det;
        float u=a.dot(b)*invDet;
        if(u<0||u>1)return 1e8f;
        V c=b.cross(t.u);
        float v=d.dot(c)*invDet;
        if(v<0||v+u>1)return 1e8f;
        float dist=t.v.dot(c)*invDet;
        return dist>.002f?dist:1e8f;
    }
};
class Geometry {
    vector<Node> tree;
    vector<Tri> input;
    int build(int start,int end,int depth){
        int idx=int(tree.size());tree.emplace_back();
        Span b,centroid;
        auto center=[](const Tri &t){return (t.a+t.b+t.c)*(1.f/3.f);};
        for(int i=start;i<end;i++){
            auto &t=input[i];b.add(t.a);b.add(t.b);b.add(t.c);centroid.add(center(t));
        }
        tree[idx].bounds=b;
        if(end-start<=6 || depth>=44){tree[idx].first=start;tree[idx].end=end;return idx;}
        V d=centroid.hi-centroid.lo;
        int axis=d.x>d.z?(d.y>d.x?1:0):(d.y>d.z?1:2);
        float cut=(centroid.hi.axis(axis)+centroid.lo.axis(axis))*.5f;
        auto mid=partition(input.begin()+start,input.begin()+end,[&](const Tri&t){return center(t).axis(axis)<cut;});
        int pivot=int(mid-input.begin());
        if(pivot<=start+1||pivot>=end-1)pivot=(start+end)/2;
        tree[idx].axis=axis;
        build(start,pivot,depth+1);
        tree[idx].right=build(pivot,end,depth+1);
        return idx;
    }
public:
    vector<Triangle> facets;
    Geometry(const Tri *source,int count):input(source,source+count){
        tree.reserve(count);
        build(0,count,0);
        facets.reserve(count);
        for(const auto&t:input){
            V u=t.b-t.a,v=t.c-t.a;
            facets.push_back({t.a,u,v,u.cross(v).unit(),t.pigment});
        }
        input.clear();input.shrink_to_fit();
    }
    template<bool any=false>
    int march(V origin,V direction,float &range)const{
        int stack[64]={0};int n=1,index=-1;
        Ray ray(origin,direction);
        while(n){
            int i=stack[--n];
            const auto &b=tree[i];
            if(!ray.overlaps(b.bounds,range))continue;
            if(b.right){
                bool plus=direction.axis(b.axis)>0;
                stack[n++]=plus?b.right:i+1;
                stack[n++]=plus?i+1:b.right;
            }else{
                for(int k=b.first;k<b.end;k++){
                    float d=ray.hit(facets[k]);
                    if(d<range){
                        if(any)return k;
                        index=k;range=d;
                    }
                }
            }
        }
        return index;
    }
};
static inline uint8_t packChannel(float f){return (uint8_t)(clamp(f,0.f,1.f)*255.f+.5f);}
}

// CPU-only offline bake. All buffers are caller-owned and metre-based.
extern "C" void integrate(const Tri *faces,int count,const V *sun,const Lamp* lamps,int lights,
    const V *start,float pitch,int nx,int ny,int nz,int directions,int threads,uint8_t *output){
    Geometry bvh(faces,count);
    vector<V> rays;
    for(int k=0;k<directions;k++){
        float y=(k+.5f)*(2.f/directions)-1.f,r=sqrt(1-y*y);
        rays.push_back({cosf(k*2.399963f)*r,y,sinf(k*2.399963f)*r});
    }
    // Sample the visibility of a disk from multiple points, so nearby
    // furniture and architectural reveals cast a penumbra in the lamp field.
    const V offsets[7]={{0,0,0},{.68f,0,0},{-.68f,0,0},{0,.74f,0},{0,-.64f,0},{0,0,-.68f},{0,0,.68f}};
    auto sample=[&](V p,int id){
        V indirect={},flux={},direction={},sky={};
        float visible=0,local=0;
        for(auto ray:rays){
            float r=29;
            int hit=bvh.march(p,ray,r);
            if(hit<0){
                if(ray.y>0){
                    float w=(.5f+.5f*ray.y)*2.666667f;
                    visible+=w;sky=sky+ray*w;
                }
                local+=1;continue;
            }
            auto &tri=bvh.facets[hit];
            V normal=tri.n*(tri.n.dot(ray)<0?1.f:-1.f);
            float facing=normal.dot(*sun),dist=35;
            float reflected=.193f*(.67f+.31f*normal.y);
            if(facing>.005f){
                V q=p+ray*(r-.0035f)+normal*.004f;
                if(bvh.march<true>(q,*sun,dist)<0)reflected+=1.21f*facing;
            }
            float open=1.f-1.f/(1.f+3.6f*r*r);
            indirect=indirect+tri.rho*(reflected*(.43f+.57f*open));
            local+=open;
        }
        float inv=1.f/directions;
        indirect=indirect*inv;sky=sky*inv;visible*=inv;local*=inv;
        for(int j=0;j<lights;j++){
            auto &lamp=lamps[j];
            auto to=lamp.pos-p;
            float dsq=to.dot(to);
            if(dsq>60)continue;
            float aperture=0;
            for(auto o:offsets){
                V q=lamp.pos+o*lamp.radius-p;
                float span=q.norm()-.74f*lamp.radius;
                if(span<.005f||bvh.march<true>(p,q.unit(),span)<0)aperture+=1.f/7.f;
            }
            float atten=max(0.f,1.f-dsq/60);
            float energy=lamp.power*(.048f+.952f*aperture)*atten*atten/(.39f+dsq);
            direction=direction+to.unit()*energy;
            flux.x+=energy;
        }
        unsigned char* a=output+id*4;
        a[0]=packChannel(visible);a[1]=packChannel(local);a[2]=packChannel(.5f+sky.x);a[3]=packChannel(.5f+sky.z);
        a+=nx*ny*nz*4;
        a[0]=packChannel(sqrt(indirect.x));a[1]=packChannel(sqrt(indirect.y));a[2]=packChannel(sqrt(indirect.z));a[3]=packChannel(sqrt(flux.x*.125f));
        a+=nx*ny*nz*4;
        direction=direction*(1/max(.001f,flux.x));
        a[0]=packChannel(.5f+.5f*direction.x);a[1]=packChannel(.5f+.5f*direction.y);a[2]=packChannel(.5f+.5f*direction.z);a[3]=packChannel(sky.y);
    };
    std::atomic<int> next{0};vector<thread> work;
    for(int j=0;j<threads;j++)work.emplace_back([&](){
        for(;;){
            int row=next.fetch_add(1);
            if(row>=ny*nz)break;
            int y=row%ny,z=row/ny;
            for(int x=0;x<nx;x++){
                V p=*start+V{float(x)+.5f,float(y)+.5f,float(z)+.5f}*pitch;
                sample(p,nx*row+x);
            }
        }
    });
    for(auto &job:work)job.join();
}
