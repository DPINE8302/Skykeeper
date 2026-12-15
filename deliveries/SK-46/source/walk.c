/* Inspection viewport with perspective-correct UV, Z test and surveyed dry clearance strip. */
#include <math.h>
#include <stdint.h>
static float repeat(float a){return a-floorf(a);}
static float sat(float a){return a<0?0:a>1?1:a;}
void ground(uint8_t *im,int w,int h,float f,float* cam){
    float *o=cam,*u=cam+3,*v=cam+6,*n=cam+9;
    for(int j=0;j<h;j++)for(int i=0;i<w;i++){
        float a=(i+.5f-w*.5f)/f,b=(j+.5f-h*.5f)/f;
        float x=u[0]*a+v[0]*b+n[0],y=u[1]*a+v[1]*b+n[1],z=u[2]*a+v[2]*b+n[2];
        uint8_t *d=im+3*(j*w+i);
        float t=(o[1]-.70f)/(-y);
        if(t<=0||t>100){d[0]=197;d[1]=220;d[2]=236;continue;}
        x=o[0]+t*x;z=o[2]+t*z;
        int shore=fabsf(x)<5.4f&&z<=1.5f&&z>=-4.7f;
        int rail=shore&&(fabsf(z+2.30f)<.025f||fabsf(z+3.40f)<.025f||(fabsf(x-3.05f)<.025f&&z<=.88f&&z>=-2.30f));
        float ao=1-.36*sat((2.66f-fabsf(x))*6.f)*sat((1.55f-fabsf(z))*6.f);
        float fog=sat((t-14)*.05f),M=ao*(1-fog)*(fabsf(z*3.55f-roundf(z*3.55f))<.012f?.893f:1.f);
        d[0]=197*fog+M*(rail?231:shore?129:73);
        d[1]=220*fog+M*(rail?198:shore?145:116);
        d[2]=236*fog+M*(rail?132:shore?151:135);
    }
}
void paint(uint8_t *rgb,float *depth,int w,int h,int faces,float *d,uint8_t *atlas){
    for(int j=0;j<faces;j++,d+=24){
        float *a=d,*b=d+8,*c=d+16;
        float ux=b[0]-a[0],uy=b[1]-a[1],vx=c[0]-a[0],vy=c[1]-a[1],A=ux*vy-vx*uy;
        if(fabsf(A)<1e-5f)continue;
        int x0=fmaxf(0,floorf(fminf(a[0],fminf(b[0],c[0])))),x1=fminf(w-1,ceilf(fmaxf(a[0],fmaxf(b[0],c[0]))));
        int y0=fmaxf(0,floorf(fminf(a[1],fminf(b[1],c[1])))),y1=fminf(h-1,ceilf(fmaxf(a[1],fmaxf(b[1],c[1]))));
        for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
            float ax=x+.5f-a[0],ay=y+.5f-a[1],v=(ax*vy-ay*vx)/A,t=(ay*ux-ax*uy)/A,s=1-v-t;
            if(s<-.00001f||v<-.00001f||t<-.00001f)continue;
            int i=y*w+x;s*=a[2];v*=b[2];t*=c[2];float z=s+v+t;
            if(z<=depth[i])continue;depth[i]=z;s/=z;v/=z;t/=z;
            int u=2047*repeat(s*a[3]+v*b[3]+t*c[3]),r=2047*repeat(s*a[4]+v*b[4]+t*c[4]),at=3*(u+2048*r);
            for(int k=0;k<3;k++){
                float tint=s*a[k+5]+v*b[k+5]+t*c[k+5];rgb[3*i+k]=(uint8_t)fminf(tint*atlas[at+k],255);
            }
        }
    }
}
