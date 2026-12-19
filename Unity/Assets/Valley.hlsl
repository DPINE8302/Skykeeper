#ifndef SKYKEEPER_VALLEY
#define SKYKEEPER_VALLEY
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
float _Eventide, _Cloudwood, _SurveyMode, _Moonlight, _Squall, _Hollow, _Voyage;
// Production key comes across the south-facing civic fronts.
float3 _WeatherSun, _PierGlass;
float _CloudCover, _Redirected, _Inspection;
#define SunDir (lerp(float3(-.8865,.4226,.1884),_WeatherSun,_Voyage))
float3 lamplight(float3 p,float3 n) {
    float3 ray=_PierGlass-p;
    float r2=dot(ray,ray);
    float cone=saturate(dot(ray,n)*rsqrt(max(.01,r2)));
    return float3(1,.458,.136)*cone*(.15+.88*_Eventide+3.7*_Moonlight)
        *saturate(1-r2/48)/(.79+r2);
}
TEXTURE2D(_DivideLight); SAMPLER(sampler_DivideLight);
float2 divideUV(float3 p){return (p.xz/float2(4,2.25)+1024.5)/2049;}
float inSun(float3 p,float4 terrain){
    float separation=terrain.r*1600-p.y;
    return lerp(1-smoothstep(.43,4.69,separation),1,_Redirected);
}
float hash21(float2 p)
{
    float3 q=frac(p.xyx*float3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return frac((q.x+q.y)*q.z);
}
float field(float2 p)
{
    float2 i=floor(p),f=frac(p);
    f=f*f*(3-2*f);
    return lerp(lerp(hash21(i),hash21(i+float2(1,0)),f.x),
                lerp(hash21(i+float2(0,1)),hash21(i+1),f.x),f.y);
}
float fbm(float2 p)
{
    float a=0,w=.52;
    for(int i=0;i<5;i++){
        a+=w*field(p);
        p=float2(1.65*p.x-1.23*p.y,1.23*p.x+1.65*p.y)+17.61;
        w*=.49;
    }
    return a;
}
float3 air(float3 color,float3 p)
{
    float3 delta=p-_WorldSpaceCameraPos;
    float horizon=1-saturate(abs(normalize(delta).y));
    float low=1-smoothstep(200,950,p.y);
    float oblique=1-smoothstep(1500,3850,_WorldSpaceCameraPos.y);
    float optical=length(delta)*(.000004+.000058*horizon*horizon+.000012*low)*lerp(.29,1,oblique);
    float warm=saturate(dot(normalize(delta),SunDir));
    float3 scatter=lerp(float3(.23,.374,.69),float3(.99,.755,.51),warm*warm);
    scatter=lerp(scatter,float3(.67,.406,.443),_Eventide*(.54+.46*horizon));
    scatter=lerp(scatter,float3(.152,.441,.449),_Cloudwood*(1-smoothstep(447,710,p.y)));
    float deep=smoothstep(0,1,_Hollow);
    scatter=lerp(scatter,float3(.034,.108,.178),deep);
    color*=lerp(1,float3(.26,.56,.78),deep);
    // Integral of an exponential density along the view ray. The haze
    // concentrates in the low valleys and thins above the inversion.
    float y0=max(0,min(_WorldSpaceCameraPos.y,p.y)-320);
    float y1=max(0,max(_WorldSpaceCameraPos.y,p.y)-320);
    float rise=max(.019,(y1-y0)*.00275);
    float mass=exp(-.00275*y0)*(1-exp(-rise))/rise;
    optical+=length(delta)*(_Voyage*(.000005+(.000216+.000127*horizon)*mass+_Cloudwood*.0014)+deep*.009+_Squall*.00148);
    float3 tone=lerp(float3(1,1,1),float3(1.135,.90,.781),_Eventide);
    color*=tone;
    float3 lit=lerp(color,scatter,1-exp(-optical));
    float3 grade=lerp(1,float3(.138,.193,.405),_Moonlight);
    return lit*grade*lerp(1,float3(.21,.316,.51),_Squall);
}
float3 skyColor(float3 d)
{
    float sun=saturate(dot(d,SunDir));
    float3 sky=lerp(float3(.87,.776,.733),float3(.025,.169,.561),pow(saturate(d.y*1.64),.58));
    float3 evening=lerp(float3(1.09,.613,.357),float3(.49,.294,.436),smoothstep(-.01,.22,d.y));
    evening=lerp(evening,float3(.08,.146,.377),smoothstep(.18,.71,d.y));
    sky=lerp(sky,evening,_Eventide);
    sky+=float3(1,.74,.44)*(.37*pow(sun,12)+.75*pow(sun,340)+smoothstep(.99991,.99996,sun));
    float3 night=lerp(float3(.121,.133,.316),float3(.006,.011,.056),smoothstep(-.1,.51,d.y));
    float3 moon=normalize(float3(-.58,.39,.77));
    float m=length(d-moon);
    float disc=1-smoothstep(.026,.0278,m);
    float rough=.69+.45*fbm(d.xy*722);
    float terminator=smoothstep(-.018,.018,d.x-moon.x+.007);
    night+=float3(.67,.76,1)*(.18*exp(-m*9)+rough*disc*(.42+.87*terminator));
    float band=abs(dot(d,normalize(float3(.61,-.17,.72))));
    float cluster=saturate(1-4.6*band)*fbm(d.zy*13)*fbm(d.xy*36);
    night+=float3(.144,.083,.274)*cluster;
    float2 q=d.xz/max(.04,d.y+.37)*174;
    float2 cell=floor(q);
    float star=hash21(cell);
    night+=float3(.83,.89,1.16)*smoothstep(.967,1,star)*(1-smoothstep(.01,.21,length(frac(q)-.5)))*smoothstep(.01,.19,d.y);
    float2 micro=d.xz/(d.y+.83)*453;
    float dotSize=hash21(floor(micro));
    night+=float3(.48,.65,1.13)*smoothstep(.875,1,dotSize)*(1-smoothstep(.0,.263,length(frac(micro)-.5)))*smoothstep(.017,.28,d.y);
    sky=lerp(sky,lerp(float3(.76,.788,.83),float3(.306,.412,.55),saturate(d.y)),_CloudCover);
    return lerp(sky,night,_Moonlight);
}
#endif
