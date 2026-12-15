/* Kinematic proof viewport; orthographic, per-triangle cache and depth buffer. */
#include <math.h>
#include <stdlib.h>
#include <stdint.h>
static inline float sat(float f){return f<0?0:(f>1?1:f);}
void paint(uint8_t *rgb,float *depth,int w,int h,int faces,float *d,uint8_t *atlas,uint8_t *pbr){
 for(int j=0;j<faces;j++,d+=24){
   float *a=d,*b=d+8,*c=d+16;
   float ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=c[0]-a[0],vy=c[1]-a[1],vz=c[2]-a[2];
   float A=ux*vy-vx*uy;
   if(fabsf(A)<.0001f)continue;
   float nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=A;
   float len=1.f/sqrtf(nx*nx+ny*ny+nz*nz);if(nz<0)len=-len;
   nx*=len;ny*=len;nz*=len;
   float diff=.66+.47*sat(-.43f*nx-.74f*ny+.512f*nz)+.13f*sat(.79f*nx-.05f*ny+.63f*nz);
   float spec=powf(sat(-.21f*nx-.38f*ny+.901f*nz),32.f);
   int x0=fmaxf(0,floorf(fminf(a[0],fminf(b[0],c[0])))),x1=fminf(w-1,ceilf(fmaxf(a[0],fmaxf(b[0],c[0]))));
   int y0=fmaxf(0,floorf(fminf(a[1],fminf(b[1],c[1])))),y1=fminf(h-1,ceilf(fmaxf(a[1],fmaxf(b[1],c[1]))));
   for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
      float ax=x+.5f-a[0],ay=y+.5f-a[1],v=(ax*vy-ay*vx)/A,t=(ay*ux-ax*uy)/A,s=1-v-t;
      if(s<-.00001f||v<-.00001f||t<-.00001f)continue;
      int i=y*w+x;float z=a[2]+v*uz+t*vz;if(z<depth[i])continue;depth[i]=z;
      int u=1023*sat(s*a[3]+v*b[3]+t*c[3]),r=1023*sat(1-(s*a[4]+v*b[4]+t*c[4])),at=3*(u+1024*r);
      float metal=pbr[at+2]/255.f;
      for(int k=0;k<3;k++){
         float tint=s*a[k+5]+v*b[k+5]+t*c[k+5];
         float val=atlas[at+k]*sqrtf(sat(tint))*diff+spec*(12+90*metal);
         rgb[3*i+k]=(uint8_t)fminf(val,255);
      }
   }
 }
}
