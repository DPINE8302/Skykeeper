// Tiny z-buffer for the private import audit plate. Each surface uses GLB UV0 and the actual albedo tile.
#include <cmath>
#include <algorithm>
using namespace std;
extern "C" void paint(double* tri, int n, unsigned char* tex,int W,int H,double* zb,unsigned char* img,int S){
for(int i=0;i<n;i++){
 double* a=tri+24*i;double* b=a+8;double* c=b+8;
 double det=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);
 if(abs(det)<1.e-8) continue;
 int x0=max(0,int(floor(min({a[0],b[0],c[0]})))),x1=min(S-1,int(ceil(max({a[0],b[0],c[0]}))));
 int y0=max(0,int(floor(min({a[1],b[1],c[1]})))),y1=min(S-1,int(ceil(max({a[1],b[1],c[1]}))));
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
   double t=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/det;
   double v=((y-a[1])*(b[0]-a[0])-(x-a[0])*(b[1]-a[1]))/det;
   double u=1-t-v;if(t<0||u<0||v<0)continue;
   auto g=[&](int k){return a[k]*u+b[k]*t+c[k]*v;};
   int id=y*S+x;double z=g(2);
   if(z<zb[id])continue;
   zb[id]=z;int U=int(floor(g(6)*W)),V=int(floor(g(7)*H));
   int tx=3*(((U%W)+W)%W+W*(((V%H)+H)%H));
   double nx=g(3),ny=g(4),nz=g(5), L=sqrt(nx*nx+ny*ny+nz*nz);
   nx/=L;ny/=L;nz/=L;
   double fill=.66+.15*ny+.36*max(0.,-.51*nx+.67*ny+.55*nz)+.14*max(0.,nx);
   double glint=57*pow(max(0.,-.29*nx+.34*ny+.89*nz),38)+39*pow(max(0.,.82*nx+.12*ny+.56*nz),35);
   for(int k=0;k<3;k++)img[id*3+k]=clamp(23+tex[tx+k]*fill+glint,0.,255.);
 }
}}
