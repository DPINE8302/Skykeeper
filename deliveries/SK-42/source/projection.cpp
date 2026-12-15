// CPU aperture diagnostic; no GPU or runtime dependencies.
#include <cmath>
#include <algorithm>
using namespace std;
// Project triangles along parallel daylight D=(dx, -fall, 1) onto the median XY screen.
// Then each empty pixel represents a clear line through the asset; apertures only, no scene.
extern "C" void line_screen(const double *tris, int count, double dx, double fall, unsigned char *mask, int W,int H,double sx,double sy){
 for(int k=0;k<count;k++){
  double x[3],y[3];
  for(int i=0;i<3;i++){
   const double *v=tris+9*k+3*i;
   x[i]=(v[0]-dx*v[2])/sx+(W-1)*.5;
   y[i]=(H-1)*.5-(v[1]+fall*v[2])/sy;
  }
  int xmin=max(0,(int)ceil(min({x[0],x[1],x[2]})-1.e-8)),xmax=min(W-1,(int)floor(max({x[0],x[1],x[2]})+1.e-8));
  int ymin=max(0,(int)ceil(min({y[0],y[1],y[2]})-1.e-8)),ymax=min(H-1,(int)floor(max({y[0],y[1],y[2]})+1.e-8));
  if(xmin>xmax||ymin>ymax)continue;
  double a=x[1]-x[0],b=y[1]-y[0],c=x[2]-x[0],d=y[2]-y[0];
  double det=a*d-c*b;
  if(abs(det)<1.e-12)continue;
  for(int j=ymin;j<=ymax;j++)for(int i=xmin;i<=xmax;i++){
   double u=((i-x[0])*d-(j-y[0])*c)/det;
   double v=(a*(j-y[0])-b*(i-x[0]))/det;
   if(u>=-1.e-8 && v>=-1.e-8 && u+v<=1.00000001)mask[i+j*W]=0;
  }
 }
}
struct V{ double x,y,z;
 V operator-(const V &q) const {return {x-q.x,y-q.y,z-q.z};}
 V cross(const V &q) const{return {y*q.z-z*q.y,z*q.x-x*q.z,x*q.y-y*q.x};}
 double dot(const V &q) const {return x*q.x+y*q.y+z*q.z;}
};
extern "C" void first_hit(const V *tris,int count, const V *targets,int ntargets, double eye,double *ts){
 V source={0,0,eye};
 for(int j=0;j<ntargets;j++){
  V d=targets[j]-source;double h=1e9;
  for(int i=0;i<count;i++){
   V a=tris[3*i],e=tris[3*i+1]-a,f=tris[3*i+2]-a,p=d.cross(f);
   double det=e.dot(p);if(abs(det)<1.e-16)continue;
   V diff=source-a;
   double u=diff.dot(p)/det;if(u< -1.e-8||u>1.00000001)continue;
   V q=diff.cross(e);
   double v=d.dot(q)/det;if(v< -1.e-8||u+v>1.00000001)continue;
   double t=f.dot(q)/det;if(t>1.e-7)h=min(t,h);
  }
  ts[j]=h;
 }
}
