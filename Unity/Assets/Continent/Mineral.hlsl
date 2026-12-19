#include "../Valley.hlsl"
#include "Finishes.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
TEXTURE2D(_Shoots); SAMPLER(sampler_Shoots);
TEXTURE2D_ARRAY(_Pigment); SAMPLER(sampler_Pigment);
TEXTURE2D_ARRAY(_Minerals); SAMPLER(sampler_Minerals);
float4 _WarmPool;
float _LanternPower;
struct Corner {
    float4 p:POSITION;
    float4 n:NORMAL;
    float4 tint:COLOR;
    float2 uv:TEXCOORD0;
    float4 response:TEXCOORD1;
    UNITY_VERTEX_INPUT_INSTANCE_ID
};
struct SurfacePoint {
    float4 clip:SV_POSITION;
    float3 p:TEXCOORD0;
    half3 n:TEXCOORD1;
    half4 tint:COLOR;
    float2 uv:TEXCOORD2;
    half4 response:TEXCOORD3;
    half height:TEXCOORD4;
    float3 local:TEXCOORD5;
};
SurfacePoint shape(Corner v){
    UNITY_SETUP_INSTANCE_ID(v);
    SurfacePoint o;
    o.p=TransformObjectToWorld(v.p.xyz);
    o.n=TransformObjectToWorldNormal(v.n.xyz);
    o.height=v.p.y;o.local=v.p.xyz;
    if(v.response.x>.994){
        float a=dot(o.p.xz,float2(.37,.51)) + _Time.y*1.65;
        if(v.response.x<.998){
            float amount=frac(2*v.uv.y);
            o.p.y+=.044*amount*sin(3.1*a+v.p.x);
        }
        o.p.xz+=float2(.066,.044)*saturate(v.p.y)*(.66*sin(a)+.34*sin(2.32*a+v.p.z));
    }
    o.clip=TransformWorldToHClip(o.p);
    o.tint=v.tint;o.uv=v.uv;o.response=v.response;
    return o;
}
float3 perturb(float3 normal,float3 p,float2 uv,float2 bump){
    float3 dx=ddx(p),dy=ddy(p);
    float2 s=ddx(uv),t=ddy(uv);
    float3 sx=cross(dy,normal),sy=cross(normal,dx);
    float3 tangent=sx*s.x+sy*t.x,binormal=sx*s.y+sy*t.y;
    float len=rsqrt(max(1e-12,max(dot(tangent,tangent),dot(binormal,binormal))));
    return normalize(normal+(tangent*bump.x-binormal*bump.y)*(.56*len));
}
float4 cover(SurfacePoint i,FRONT_FACE_TYPE isFront:FRONT_FACE_SEMANTIC):SV_Target{
    float3 n=normalize(i.n);
    float3 V=normalize(_WorldSpaceCameraPos-i.p);
    float3 color=SRGBToLinear(i.tint.rgb);
    float ao=i.tint.a, metallic=i.response.g, rough=i.response.b, lamp=i.response.a;
    float k=round(i.response.x*255);
    float leaf=step(253.5,k);
    float2 du=ddx(i.uv),dv=ddy(i.uv);
    float2 bump=0;
    if(k==254){
        float4 bud=SAMPLE_TEXTURE2D_GRAD(_Shoots,sampler_Shoots,i.uv,du,dv);
        clip(bud.a-.45);
        color*=.45+bud.r*1.27;
        n=normalize(n+float3(bud.g-.5,.07,.5-bud.b)*.92);
    }
    if(k>.5 && k<244.5){
        float3 a=SAMPLE_TEXTURE2D_ARRAY_GRAD(_Pigment,sampler_Pigment,i.uv,k-1,du,dv).rgb;
        float4 data=SAMPLE_TEXTURE2D_ARRAY_GRAD(_Minerals,sampler_Minerals,i.uv,k-1,du,dv);
        color*=a;
        bump=data.rg*2-1;
        metallic*=data.a;rough*=data.b;
    }
    n=perturb(n,i.p,i.uv,bump);
    if(dot(n,V)<0 && leaf<.5)n=-n;
    float3 H=normalize(SunDir+V);
    float NoV=saturate(dot(n,V));
    float grazing=pow(1-NoV,5);
#ifdef GLAZED
    float3 r=reflect(-V,n);
    float3 reflection=skyColor(r)*(.48+.36*saturate(r.y));
    float3 tint=lerp(float3(.013,.075,.245),color,.23);
    float3 pane=lerp(tint,reflection,.16+.66*grazing)+pow(saturate(dot(r,SunDir)),260)*2;
    return float4(air(pane,i.p),.23+.46*grazing);
#else
    // Wear gathers on horizontal nosings, at plinth level and under ledges.
    float2 xy=i.p.xz+i.p.y*float2(.55,.89);
    float distanceToEye=length(_WorldSpaceCameraPos-i.p);
    float fine=1-smoothstep(6,65,distanceToEye);
    if(k==245 || (k>=248 && k<=253))dressed(k,i.p,distanceToEye,color,n,rough,metallic);
    float grain=field(xy*46)-.5;
    float mottling=field(xy*1.78)+.52*field(xy*7.6)-.76;
    float damp=(1-smoothstep(-.08,.65,i.height+.42*mottling))*(1-leaf);
    color*=1+(.145*mottling+.15*grain*fine)*(1-metallic);
    color*=lerp(1,float3(.63,.71,.62),damp*.68);
    rough=clamp(rough+.09*mottling,.19,.93);
    float shadow=MainLightRealtimeShadow(TransformWorldToShadowCoord(i.p+n*.025));
    shadow*=inSun(i.p,SAMPLE_TEXTURE2D_LOD(_DivideLight,sampler_DivideLight,divideUV(i.p),0));
    float sun=saturate(dot(n,SunDir));
    if(leaf>.5){
        float spots=field(xy*8.6+field(xy*2.75)*2.8)+.34*field(xy*16);
        color*=.68+.53*spots;
        sun=lerp(sun,.17+.75*sun,.72);
        metallic=0;
    }
    float3 fill=lerp(float3(.46,.314,.196),float3(.40,.55,.745),saturate(n.y*.67+.54));
    float3 direct=float3(1.7,1.46,1.07)*sun*shadow;
    float3 diffuse=color*(fill*lerp(.34,1.09,ao)+direct)*(1-.88*metallic);
    float3 F0=lerp(.035.xxx,color,metallic);
    float nDotH=saturate(dot(n,H));
    float alpha=rough*rough, a2=alpha*alpha;
    float d=1+nDotH*nDotH*(a2-1);
    float spec=a2/(3.14159*d*d+.0002);
    float3 specular=direct*F0*spec/(.52+2.75*NoV);
    float3 reflection=reflect(-V,n);
    float3 dome=lerp(float3(.29,.18,.11),float3(.39,.58,.92),smoothstep(-.08,.54,reflection.y));
    specular+=lerp(F0,1,grazing)*dome*ao*(1-.72*rough);
    specular*=1-.89*leaf;
    float3 lit=diffuse+specular;
    // Roll bright plaster off softly while keeping the brass highlights.
    lit=lit/(1+max(0,lit-.63)*.79);
    lit+=leaf*color*float3(1.24,1.13,.72)*(.115+.75*pow(saturate(dot(-V,SunDir)),3))*shadow;
    if(k==254)lit+=color*float3(.161,.194,.097)*ao;
    if(k==255)lit*=.8;
    float pool=saturate(1-length(i.p-_WarmPool.xyz)*_WarmPool.w);
    lit+=color*float3(.91,.49,.18)*pool*pool*_LanternPower;
    float3 glow=lamp*(.31*color+float3(1,.392,.069))*(.94+_Moonlight*.89);
    // Brass on the great instruments catches the warm sky below the horizon.
    float3 lightAtEye=air(lit,i.p)+glow*exp(-distanceToEye*.0022);
    if(k==246){
        float3 gilt=color*(.52+.88*sun*shadow)+specular;
        float3 reflectedSun=float3(1,.476,.083)*pow(saturate(1-abs(dot(reflection,float3(.13,.947,-.294)))),13);
        lightAtEye=air(gilt+reflectedSun*.53,i.p)+color*.19*exp(-.00022*distanceToEye);
    }
    if(k==247)lightAtEye+=float3(7.6,3.88,1.4)*exp(-.00018*distanceToEye);
    return float4(lightAtEye,1);
#endif
}
