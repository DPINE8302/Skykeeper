// Offline, deterministic priority flood, metric D8 flow, incision and talus transport.
// Binary stdin/out are little-endian row-major doubles from landscape.py.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <functional>
#include <queue>
#include <utility>
#include <vector>
using namespace std;

int main() {
    // The second solve operates on the final Unity grid. It measures
    // contributing area after grading for the narrow tributary cuts.
#ifdef FINE_GRID
    constexpr int n=2049, passes=0;
#else
    constexpr int n=1025, passes=14;
#endif
    constexpr int size=n*n;
    constexpr double dx=8192./(n-1), dz=4608./(n-1);
    using Grid=vector<double>;
    Grid h(size), mask(size), stage(size), mobility(size), area(size), route(size), delta(size);
    for(auto p : {&h,&mask,&stage,&mobility})
        if(fread(p->data(),8,size,stdin)!=size) return 2;
    const int dirs[]={1,-1,n,-n,n+1,n-1,-n+1,-n-1};
    const double step[]={dx,dx,dz,dz,hypot(dx,dz),hypot(dx,dz),hypot(dx,dz),hypot(dx,dz)};
    vector<int> order, receivers(size), outlets;
    vector<char> visited(size);
    for(int i=0;i<size;++i) if(mask[i]){
        if(i<n || i>=size-n || i%n==0 || i%n==n-1) return 3;
        bool outlet=stage[i]>0 && stage[i]>h[i];
        for(int d:dirs) if(!mask[i+d]) outlet=true;
        if(outlet) outlets.push_back(i);
    }
    using Node=pair<double,int>;
    for(int pass=0;pass<=passes;++pass){
        priority_queue<Node,vector<Node>,greater<Node>> heap;
        fill(visited.begin(),visited.end(),0);
        fill(delta.begin(),delta.end(),0.);
        order.clear();
        for(int i:outlets){
            visited[i]=1;
            route[i]=max(h[i],stage[i]);
            heap.emplace(route[i],i);
        }
        while(!heap.empty()){
            auto [z,i]=heap.top(); heap.pop();
            order.push_back(i);
            area[i]=dx*dz;
            for(int d:dirs){
                int j=i+d;
                if(!mask[j] || visited[j]) continue;
                visited[j]=1;
                route[j]=max(h[j],z+1e-6);
                heap.emplace(route[j],j);
            }
        }
        // Accumulate uniform unit runoff on the spill-corrected routing surface.
        // The actual relief stays intact in depressions.
        double captured=0, exported=0;
        int sinks=0;
        for(auto it=order.rbegin();it!=order.rend();++it){
            int i=*it,j=i;
            double best=0;
            bool wet=stage[i]>0 && stage[i]>h[i];
            if(!wet) for(int k=0;k<8;++k){
                int q=i+dirs[k];
                if(!mask[q]) { j=i; best=0; break; }
                double slope=(route[i]-route[q])/step[k];
                if(slope>best){ best=slope; j=q; }
            }
            receivers[i]=j;
            if(i!=j) area[j]+=area[i];
            else if(wet) captured+=area[i];
            else {
                bool edge=false;
                for(int d:dirs) if(!mask[i+d]) edge=true;
                if(edge) exported+=area[i]; else sinks++;
            }
            if(pass==passes || !mobility[i] || i==j) continue;
            // Stream-power proxy, width-limited. No incision into standing pools.
            double stream=0.018*sqrt(area[i])*best;
            if(route[i]<=h[i]+.001)
                delta[i]-=mobility[i]*min({stream,.30*max(0.,h[i]-h[j]),2.1});
            // Move loose material to the steepest neighbour above a local repose slope.
            double excess=0;
            int dest=i;
            for(int k=0;k<8;++k){
                int q=i+dirs[k];
                if(!mask[q] || !mobility[q]) continue;
                double over=h[i]-h[q]-.69*step[k];
                if(over>excess){ excess=over; dest=q; }
            }
            double transfer=.14*min(mobility[i],mobility[dest])*excess;
            delta[i]-=transfer; delta[dest]+=transfer;
        }
        if(sinks || captured+exported!=order.size()*dx*dz) return 4;
        int filled=0;
        for(int i:order){
            if(!stage[i] && route[i]>h[i]+.1) filled++;
            h[i]+=delta[i];
        }
        if(pass==0 || pass==passes)
            fprintf(stderr,"pass %d | land %.4f km2 | delivered to water %.4f km2 | coast %.4f km2 | dry cells ponding >10cm %d\n",
                pass,order.size()*dx*dz*1e-6,captured/1e6,exported/1e6,filled);
    }
    for(auto p:{&h,&area,&route}) if(fwrite(p->data(),8,size,stdout)!=size) return 5;
}
