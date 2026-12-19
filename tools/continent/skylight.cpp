// Visibility integral over a Fibonacci sphere. The per-corner horizon is
// evaluated on the opaque mesh in metres, independently of camera and sun.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
struct P {
    float x,y,z;
    float dot(P a) const { return x*a.x + y*a.y + z*a.z; }
    P operator-(P a) const { return {x-a.x,y-a.y,z-a.z}; }
};
extern "C" void sky(int count, P* v, P* n, int size, unsigned* ix, float* result,int samples) {
    const int res=1024;
    vector<float> ztest(res*res), total(count,.00001f);
    vector<P> screen(count);
    for (int j=0;j<samples;j++) {
        fill(ztest.begin(),ztest.end(),-1e6f);
        float y=1-2*(j+.5f)/samples, r=sqrt(1-y*y), c=cos(2.399963f*j), s=sin(2.399963f*j);
        P view={c*r,y,s*r}, horizontal={s,0,-c}, vertical={-c*y,r,-s*y};
        float u=1e6f,t=u,U=-u,T=-t;
        for(int k=0;k<count;k++) {
            P p={v[k].dot(horizontal), v[k].dot(vertical),v[k].dot(view)};
            u=min(u,p.x); U=max(U,p.x); t=min(t,p.y); T=max(T,p.y);
            screen[k]=p;
        }
        float scale=(res-4)/max(.01f,max(U-u,T-t));
        for(P& p:screen){p.x=2+(p.x-u)*scale;p.y=2+(p.y-t)*scale;}
        for(int i=0;i<size;i+=3) {
            P a=screen[ix[i]], b=screen[ix[i+1]], d=screen[ix[i+2]], e=b-a, f=d-a;
            float det=e.x*f.y-e.y*f.x;
            if(abs(det)<.0001f)continue;
            int l=ceil(min({a.x,b.x,d.x})),h=max({a.x,b.x,d.x}),bottom=ceil(min({a.y,b.y,d.y})),top=max({a.y,b.y,d.y});
            for(int py=bottom;py<=top;py++)for(int px=l;px<=h;px++){
                float x=px-a.x,y=py-a.y,p=(x*f.y-y*f.x)/det,q=(y*e.x-x*e.y)/det;
                if(p>=0 && q>=0 && p+q<=1){
                    float &z=ztest[py*res+px]; z=max(z,a.z+e.z*p+f.z*q);
                }
            }
        }
        for(int k=0;k<count;k++){
            float facing=n[k].dot(view);
            if(facing<=0)continue;
            P p=screen[k];float dz=ztest[int(p.y+.5)*res+int(p.x+.5)]-p.z;
            float weight=facing*(1+.62f*y);
            total[k]+=weight;
            if(dz<.014f+1.05f/(scale*max(.17f,facing)))result[k]+=weight;
        }
    }
    for(int k=0;k<count;k++)result[k]/=total[k];
}
