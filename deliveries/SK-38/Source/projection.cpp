// SK-38 offline camera proof. Right-handed metres, gnomonic projection, depth-clipped triangles.
#include <algorithm>
#include <cmath>
#include <vector>
#include <cstdio>
using namespace std;
constexpr int W=960,H=540,S=768;
constexpr float nearZ=.05f;
struct V{
    float x,y,z;
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator*(float f)const{return {x*f,y*f,z*f};}
    float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
};
struct Vertex{V p,rgb;float u,v;};
struct Tri{Vertex t[3];};
float depth[W*H];
unsigned char img[W*H*3], tex[5*S*S*3];
V eye,rightward,up,dir;
void raster(Vertex a,Vertex b,Vertex c,int tile){
    auto project=[](Vertex& v){float w=1/v.p.z;v.p={W*.5f+v.p.x*w*639.f,H*.5f-v.p.y*w*639.f,w}; v.u*=w;v.v*=w;v.rgb=v.rgb*w;};
    project(a);project(b);project(c);
    V p=a.p, t=b.p-p,q=c.p-p;
    float area=t.x*q.y-q.x*t.y;if(fabs(area)<.0001f)return;
    int x0=max(0,(int)floor(min({p.x,b.p.x,c.p.x}))),x1=min(W-1,(int)ceil(max({p.x,b.p.x,c.p.x})));
    int y0=max(0,(int)floor(min({p.y,b.p.y,c.p.y}))),y1=min(H-1,(int)ceil(max({p.y,b.p.y,c.p.y})));
    float inv=1/area;
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
        float dx=x+.5f-p.x,dy=y+.5f-p.y;
        float u=(dx*q.y-dy*q.x)*inv;if(u<-.00001f)continue;float v=(dy*t.x-dx*t.y)*inv;
        float w=1-u-v;if(v<-.00001f||w<-.00001f)continue;
        int k=y*W+x;
        float z=p.z+t.z*u+q.z*v;if(z<=depth[k])continue;depth[k]=z;float r=1/z;
        V col=(a.rgb*w+b.rgb*u+c.rgb*v)*r;
        int i=(int)floor((a.u*w+b.u*u+c.u*v)*r*S),j=(int)floor((a.v*w+b.v*u+c.v*v)*r*S);
        i=(i%S+S)%S;j=(j%S+S)%S;int t=((tile*S+j)*S+i)*3;
        img[k*3]=min(255.f,tex[t]*col.x);img[k*3+1]=min(255.f,tex[t+1]*col.y);img[k*3+2]=min(255.f,tex[t+2]*col.z);
    }
}
void draw(Tri t,int tile){
    Vertex v[5];int n=0;
    for(auto &a:t.t){V q=a.p-eye;a.p={rightward.dot(q),up.dot(q),dir.dot(q)};}
    for(int j=0;j<3;j++){
        Vertex a=t.t[j],b=t.t[(j+1)%3];
        bool ia=a.p.z>=nearZ,ib=b.p.z>=nearZ;
        if(ia)v[n++]=a;
        if(ia!=ib){
            float r=(nearZ-a.p.z)/(b.p.z-a.p.z);
            v[n++]={a.p+(b.p-a.p)*r,a.rgb+(b.rgb-a.rgb)*r,a.u+(b.u-a.u)*r,a.v+(b.v-a.v)*r};
        }
    }
    for(int j=2;j<n;j++)raster(v[0],v[j-1],v[j],tile);
}

struct Group{ int tile,part; vector<Tri> tris; };
struct Pose { V a,b,c,t;
  V apply(V input) const {return V{a.dot(input),b.dot(input),c.dot(input)}+t;}
};
int main(){
    if(fread(tex,1,sizeof(tex),stdin)!=sizeof(tex))return 2;
    int count=0;if(fread(&count,4,1,stdin)!=1 || count<1 || count>100)return 3;
    vector<Group> scene(count);
    for(auto &g:scene){
        int n;if(fread(&g.tile,4,1,stdin)!=1||fread(&g.part,4,1,stdin)!=1||fread(&n,4,1,stdin)!=1||n<1||n>300000)return 3;
        if(g.part<0||g.part>7||g.tile<0||g.tile>4)return 9;
        g.tris.resize(n);if(fread(g.tris.data(),sizeof(Tri),n,stdin)!=(size_t)n)return 4;
    }
    while(fread(&eye,sizeof(V),1,stdin)==1){
        Pose tm[8];
        if(!fread(&dir,sizeof(V),1,stdin)||fread(tm,sizeof(Pose),8,stdin)!=8)return 5;
        float c=hypot(dir.x,dir.z);rightward={-dir.z/c,0,dir.x/c};up={-dir.x*dir.y/c,c,-dir.z*dir.y/c};
        for(int y=0;y<H;y++){
            float h=dir.y+(H*.5f-y)*up.y/639.f;
            V bg=(h<0?V{192,191,170}:V{184,208,225})+(h<0?V{63,83,91}:V{-115,-84,-34})*clamp(h,-1.f,1.f);
            for(int x=0;x<W;x++){int k=y*W+x;depth[k]=0.;img[k*3]=bg.x;img[k*3+1]=bg.y;img[k*3+2]=bg.z;}
        }
        for(auto &g:scene)for(auto t:g.tris){for(auto &v:t.t)v.p=tm[g.part].apply(v.p);draw(t,g.tile);}
        if(fwrite(img,1,sizeof(img),stdout)!=sizeof(img))return 6;
    }
    return 0;
}
