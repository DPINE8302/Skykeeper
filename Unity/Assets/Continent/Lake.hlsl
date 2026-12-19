#ifndef SKYKEEPER_LAKE
#define SKYKEEPER_LAKE
TEXTURE2D(_ShoreReflection); SAMPLER(sampler_ShoreReflection);
TEXTURE2D(_ShoreDepth); SAMPLER(sampler_ShoreDepth);
float4x4 _ShoreVP, _ShoreInverse;
float _MirrorLevel;
float swell(float2 p){
    return .049*sin(p.x*.52+p.y*.22+_Time.y*1.29)+.022*sin(p.x*.29-p.y*.78+_Time.y*1.9)+.021*sin(p.y*.43-_Time.y*.88);
}
float3 lakeImage(float3 color,float3 p,float3 view,float2 chop,float2 pixel)
{
    float3 flat=float3(p.x,_MirrorLevel,p.z);
    float4 clip=mul(_ShoreVP,float4(flat,1));
    float2 uv=clip.xy/clip.w*.5+.5;
    float depth=SAMPLE_TEXTURE2D_LOD(_ShoreDepth,sampler_ShoreDepth,uv,0).r;
    float4 back=mul(_ShoreInverse,float4(uv*2-1,depth,1));
    float span=min(700,length(back.xyz/max(.0001,back.w)-flat));
    float dist=length(flat-_WorldSpaceCameraPos);
    float longRay=span/max(1,dist+span);
    float t=_Time.y;
    float2 q=p.xz;
    float streaming=.5-field(q*.49+t*.289);
    float2 shortRipple=float2(field(q*float2(2.2,4.2)-t*.8),field(q*float2(5.1,2.2)+t*.61))-.5;
    float smallWave=1-smoothstep(32,124,dist);
    float2 derivative=chop*.27+shortRipple*.061*smallWave+streaming*.051;
    float2 offset=derivative*float2(.095,.298)*(.38+.65*longRay);
    offset.y+=.0036*sin(q.y*11+.82*t)*smallWave;
    float2 st=saturate(uv+offset);
    float3 reflected=SAMPLE_TEXTURE2D_LOD(_ShoreReflection,sampler_ShoreReflection,st,0).rgb;
    float2 edge=min(st,1-st);
    float a=smoothstep(0,.036,min(edge.x,edge.y));
    float glancing=pow(saturate(1-abs(view.y)+chop.y*.15),4);
    float3 liquid=lerp(float3(.007,.144,.169),float3(.006,.022,.061),_Moonlight);
    liquid=lerp(liquid,color,.42);
    float amount=lerp(.084+.68*glancing,.22+.64*glancing,_Moonlight);
    float3 result=lerp(liquid,reflected,amount);
    return lerp(color,result,a*(1-smoothstep(145,225,_WorldSpaceCameraPos.y-_MirrorLevel)));
}
#endif
