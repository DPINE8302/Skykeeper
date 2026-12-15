/* Inspection viewport with perspective-correct UV, trial grade, Z test and local lane guide. */
#include <math.h>
#include <stdint.h>
static float sat(float a){return a<0?0:a>1?1:a;}
void ground(uint8_t *im,int w,int h,float f,float* cam){
    float *o=cam,*u=cam+3,*v=cam+6,*n=cam+9;
    for(int j=0;j<h;j++)for(int i=0;i<w;i++){
        float a=(i+.5f-w*.5f)/f,b=(j+.5f-h*.5f)/f;
        float x=u[0]*a+v[0]*b+n[0],y=u[1]*a+v[1]*b+n[1],z=u[2]*a+v[2]*b+n[2];
        uint8_t *d=im+3*(j*w+i);
        float t=(o[2]-.02f*o[0])/(.02f*x-z);
        if(t<=0 || t>100){d[0]=211;d[1]=228;d[2]=230;continue;}
        x=(o[0]+t*x)*1.0002f;y=o[1]+t*y;
        float lane=fabsf(x)<1.065f ||fabsf(y+3)<.615f||fabsf(y+.71f)<.28f;
        float dx=fabsf(x-3),dy=fabsf(y+1.72f);
        float ao=1-.29f*sat((1.18f-dx)*5)*sat((.5f-dy)*5)-.25f*sat((.205f-fabsf(y))*5)*sat((fabsf(x)-1.2f)*7)*sat((7.2f-fabsf(x))*7);
        float pattern=(fmodf(fabsf(x),.5f)<.008f||fmodf(fabsf(y),.5f)<.008f)? .93f : 1;
        float haze=sat((t-5)*.063f);
        float warm=(1-haze)*ao*(1+(pattern-1)*sat((10-t)*.16f));
        d[0]=211*haze+warm*(lane?235:180);d[1]=228*haze+warm*(lane?218:204);d[2]=230*haze+warm*(lane?186:172);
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
            int u=1023*sat(s*a[3]+v*b[3]+t*c[3]),r=1023*sat(s*a[4]+v*b[4]+t*c[4]),at=3*(u+1024*r);
            for(int k=0;k<3;k++){
                float tint=s*a[k+5]+v*b[k+5]+t*c[k+5];rgb[3*i+k]=(uint8_t)fminf(tint*atlas[at+k],255);
            }
        }
    }
}
