#ifndef SKYKEEPER_DAYLIGHT
#define SKYKEEPER_DAYLIGHT
TEXTURE3D(_SkyOpening); SAMPLER(sampler_SkyOpening);
TEXTURE3D(_ReturnedLight); TEXTURE3D(_LampDirection);
float3 _Foundation, _HouseMin, _HouseSize;
float _HouseCell;
float4x4 _FromSurvey;
struct Irradiance { float3 indirect; float3 lamps; float occlusion; };
Irradiance incident(float3 p,float3 n,float3 fill){
    Irradiance q;
    q.indirect=fill;q.lamps=lamplight(p,n);q.occlusion=1;
    float3 offset=p-_Foundation;
    UNITY_BRANCH if(_HouseCell<=0 || dot(offset,offset)>40*40)return q;
    float3 rel=mul((float3x3)_FromSurvey,offset)-_HouseMin;
    float3 clearance=min(rel,_HouseSize-rel);
    float mixin=smoothstep(.04,1.8,min(clearance.x,clearance.z))*smoothstep(.02,.66,clearance.y);
    UNITY_BRANCH if(mixin<=0)return q;
    float3 normal=mul((float3x3)_FromSurvey,n);
    float3 uv=(rel+normal*(_HouseCell*.74))/_HouseSize;
    float4 opening=SAMPLE_TEXTURE3D_LOD(_SkyOpening,sampler_SkyOpening,uv,0);
    float4 ret=SAMPLE_TEXTURE3D_LOD(_ReturnedLight,sampler_SkyOpening,uv,0);
    float4 lamp=SAMPLE_TEXTURE3D_LOD(_LampDirection,sampler_SkyOpening,uv,0);
    // Visibility and bent direction keep a skylight brightest on the work
    // surface below it. Weak cool indirect light preserves deep-blue shadows.
    float3 bent=float3(opening.b-.5,lamp.a,opening.a-.5);
    float sky=saturate(.85*opening.r+.49*dot(normal,bent));
    float contact=saturate(.254+.882*opening.g);
    float3 skyTint=lerp(float3(.177,.196,.277),fill,sky);
    float3 indirect=skyTint*(.714+.29*sky)*contact;
    float3 sunlit=ret.rgb*ret.rgb;
    indirect+=sunlit*float3(.796,.861,.91)*(1-.52*_CloudCover)*(1-.89*_Moonlight);
    q.indirect=lerp(q.indirect,indirect,mixin);
    q.occlusion=lerp(1,contact,mixin);
    float cosine=saturate(dot(normal,lamp.rgb*2-1));
    // Lamp radiance is independent of sky exposure. The tint is applied in
    // air() later. Balance for the eye when crossing from day into night.
    float3 warmth=lerp(float3(1,.54,.206),float3(1.34,.546,.126),_Moonlight);
    float intens=.441+.97*_Eventide+3.78*_Moonlight;
    float3 lighting=warmth*(8*ret.a*ret.a)*intens*(.13+.87*cosine)*contact;
    q.lamps=lerp(q.lamps,lighting,mixin);
    return q;
}
#endif
