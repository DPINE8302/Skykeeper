#ifndef SKYKEEPER_VALLEY
#define SKYKEEPER_VALLEY
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
float _SurveyMode;
static const float3 SunDir = float3(-.8865,.4226,.1884);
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
    return lerp(color,scatter,1-exp(-optical));
}
float3 skyColor(float3 d)
{
    float sun=saturate(dot(d,SunDir));
    float3 sky=lerp(float3(.96,.763,.647),float3(.054,.295,.795),pow(saturate(d.y*1.64),.58));
    sky+=float3(1,.74,.44)*(.37*pow(sun,12)+.75*pow(sun,340)+smoothstep(.99991,.99996,sun));
    return sky;
}
#endif
