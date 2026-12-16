// Limit isolated changes of aspect and excess rise in metre space.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>
using namespace std;
constexpr int n=2049, countGrid=n*n;
int main(){
    vector<float> h(countGrid),lo(countGrid),hi(countGrid),limit(countGrid);
    for(auto p:{&h,&lo,&hi,&limit})
        if(fread(p->data(),sizeof(float),countGrid,stdin)!=countGrid)return 2;
    vector<int> active;
    for(int k=n+1;k<countGrid-n-1;++k){
        if(limit[k]<0 || limit[k+1]<0 || limit[k+n]<0 || limit[k+n+1]<0)continue;
        float x=max(abs(h[k]-h[k+1]),abs(h[k+n]-h[k+n+1]))*.25f;
        float z=max(abs(h[k]-h[k+n]),abs(h[k+1]-h[k+n+1]))/2.25f;
        if(x*x+z*z>.105f || abs(h[k-1]-h[k])>1.f || abs(h[k-n]-h[k])>.5f ||
           abs(h[k+n+1]-h[k])>1.2f)active.push_back(k);
    }
    auto set=[&](int i,float y){h[i]=clamp(y,lo[i],hi[i]);};
    auto project=[&](int a,int b,int c,float cap){
        float x=(h[b]-h[a])*.25f, z=(h[c]-h[a])/2.25f;
        float q=x*x+z*z;
        if(q<=cap*cap)return;
        // Descend along the gradient of squared slope, keeping net volume
        // when all three vertices are free to move.
        float v=x*.25f, w=z/2.25f, u=-v-w;
        float step=(q-cap*sqrtf(q))/(u*u+v*v+w*w);
        set(a,h[a]-step*u);
        set(b,h[b]-step*v);
        set(c,h[c]-step*w);
    };
    for(int pass=0;pass<58;++pass){
        for(int k=0;k<(int)active.size();++k){
            int a=active[pass%2?k:active.size()-1-k];
            int b=a+1,c=a+n,d=c+1;
            float cap=(limit[a]+limit[b]+limit[c]+limit[d])*.25f;
            if(pass<38 && limit[a-1]>0 && limit[a-n]>0){
                // Correct isolated creases, leaving coherent slopes alone.
                float sx=h[a+1]+h[a-1]-2*h[a];
                float sz=h[a+n]+h[a-n]-2*h[a];
                float dx=h[d]-h[b]-h[c]+h[a];
                float excess=max({abs(sx)*.25f,abs(sz)/2.25f,abs(dx)*.5f});
                float threshold=.25f+.055f*max(0.f,cap-1.6f);
                if(excess>threshold)set(a,h[a]+(.16f*sx+.26f*sz)*min(.97f,(excess-threshold)/excess));
            }
            project(b,a,d,cap);
            project(c,d,a,cap);
        }
    }
    if(fwrite(h.data(),sizeof(float),countGrid,stdout)!=countGrid)return 3;
}
