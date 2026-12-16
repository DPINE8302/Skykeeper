// Offline, bidirectional slope envelopes over all connected land.
// The inputs are row-major float32 fields in world metres. Negative cost
// denotes void. Sweeps visit the oblique offsets as well as cardinal edges.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>
using namespace std;
int main(){
    constexpr int n=2049, size=n*n;
    vector<float> cost(size), low(size), high(size);
    for(auto p : {&cost,&low,&high})
        if(fread(p->data(),sizeof(float),size,stdin)!=size) return 2;
    const int delta[]={1,n,n-1,n+1,2*n-1,2*n+1,n-2,n+2,3*n-1,3*n+1};
    float reach[10];
    for(int k=0;k<10;++k){
        int dz=(delta[k]+3)/n,dx=delta[k]-dz*n;
        reach[k]=.5f*hypot(4.f*dx,2.25f*dz);
    }
    for(int pass=0;pass<16;++pass){
        float change=0;
        for(int sign:{1,-1}){
            for(int t=3*n;t<size-3*n;++t){
                int i=sign==1?t:size-1-t;
                if(cost[i]<0)continue;
                float a=low[i],b=high[i];
                for(int k=0;k<10;++k){
                    int j=i-sign*delta[k];
                    if(cost[j]<0)continue;
                    float rise=reach[k]*(cost[j]+cost[i]);
                    a=max(a,low[j]-rise);
                    b=min(b,high[j]+rise);
                }
                change=max(change,max(a-low[i],high[i]-b));
                low[i]=a;
                high[i]=b;
            }
        }
        if(change<.001f)break;
    }
    for(auto p:{&low,&high})
        if(fwrite(p->data(),sizeof(float),size,stdout)!=size)return 3;
}
