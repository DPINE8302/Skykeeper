#include "../Valley.hlsl"
#include "Finishes.hlsl"
#include "Grain.hlsl"
#include "Daylight.hlsl"
#include "Barrow.hlsl"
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
    o.height=v.p.y;o.local=mul((float3x3)GetObjectToWorldMatrix(),v.p.xyz);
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
    float distanceToEye=length(_WorldSpaceCameraPos-i.p);
    bool crafted=k>=227 && k<=244;
    // Use derivatives of the metre-scale part, not of the 8 km world
    // coordinates. A pixel at arm’s length is smaller than a world ULP.
    float3 dx=ddx(i.local),dy=ddy(i.local);
    if(dot(n,V)<0 && leaf<.5)n=-n;
    if(k==254){
        float4 bud=SAMPLE_TEXTURE2D_GRAD(_Shoots,sampler_Shoots,i.uv,du,dv);
        clip(bud.a-.45);
        color*=.45+bud.r*1.27;
        n=normalize(n+float3(bud.g-.5,.07,.5-bud.b)*.92);
    }
    if(k==226){
        barrow(i.p,i.uv,distanceToEye,color,n,rough,ao);
    }else if(crafted){
        readQuarry((int)k,i.uv,du,dv,distanceToEye,color,bump,metallic,rough,ao);
    }else if(k>.5 && k<226.5){
        float3 a=SAMPLE_TEXTURE2D_ARRAY_GRAD(_Pigment,sampler_Pigment,i.uv,k-1,du,dv).rgb;
        float4 data=SAMPLE_TEXTURE2D_ARRAY_GRAD(_Minerals,sampler_Minerals,i.uv,k-1,du,dv);
        color*=a;
        bump=data.rg*2-1;
        metallic*=data.a;rough*=data.b;
    }
    n=crafted ? surveyNormal(n,dx,dy,du,dv,bump) : perturb(n,i.p,i.uv,bump);
    float3 H=normalize(SunDir+V);
    float NoV=saturate(dot(n,V));
    float grazing=pow(1-NoV,5);
#ifdef GLAZED
    float3 r=reflect(-V,n);
    float3 reflection=skyColor(r)*(.375+.384*saturate(r.y));
    float3 tint=lerp(float3(.018,.087,.204),color,.108);
    float3 pane=lerp(tint,reflection,.16+.66*grazing)+pow(saturate(dot(r,SunDir)),260)*2;
    return float4(air(pane,i.p),.323+.46*grazing);
#else
    // Wear gathers on horizontal nosings, at plinth level and under ledges.
    float2 xy=i.p.xz+i.p.y*float2(.55,.89);
    float fine=1-smoothstep(6,65,distanceToEye);
    if(k==245 || (k>=248 && k<=253))dressed(k,i.p,distanceToEye,color,n,rough,metallic);
    float grain=field(xy*46)-.5;
    float mottling=field(xy*1.78)+.52*field(xy*7.6)-.76;
    float damp=(1-smoothstep(-.08,.65,i.height+.42*mottling))*(1-leaf);
    if(crafted){
        // Drainage and sheltered sill staining belong on vertical, porous
        // construction. Roads carry wear, repairs and pooling per stone.
        float wall=(k==243||k==241||k==240||k==234);
        float contact=wall*(1-smoothstep(.02,.32,i.height+.14*mottling))*(1-saturate(n.y));
        color*=lerp(1,float3(.901,.866,.774),contact);
        if(k==243 || k==241 || k==240 || k==234){
            float pearl=smoothstep(.14,.48,color.g);
            color=lerp(color,lerp(dot(color,float3(.24,.64,.12)).xxx,color,.735)+float3(.014,.017,.036),pearl);
        }
        color*=1+(.018*mottling)*(1-metallic);
        rough=clamp(rough-.16*contact,.146,.98);
    }else if(k!=226){
        color*=1+(.145*mottling+.15*grain*fine)*(1-metallic);
        color*=lerp(1,float3(.63,.71,.62),damp*.68);
        rough=clamp(rough+.09*mottling,.19,.93);
    }
    if(_Inspection==1)return float4(saturate(color),1);
    if(_Inspection==2)return float4(SRGBToLinear(.5+n*.5),1);
    if(_Inspection==3)return float4(rough,metallic,ao,1);
    float shadow=MainLightRealtimeShadow(TransformWorldToShadowCoord(i.p+n*.025));
    shadow*=inSun(i.p,SAMPLE_TEXTURE2D_LOD(_DivideLight,sampler_DivideLight,divideUV(i.p),0));
    float sun=saturate(dot(n,SunDir));
    if(leaf>.5){
        float spots=field(xy*8.6+field(xy*2.75)*2.8)+.34*field(xy*16);
        color*=.68+.53*spots;
        sun=lerp(sun,.17+.75*sun,.72);
        metallic=0;
    }
    float3 fill=lerp(float3(.342,.217,.104),float3(.353,.507,.706),saturate(n.y*.67+.54));
    fill=lerp(fill,float3(.745,.796,.89)*(.79+.21*n.y),_CloudCover);
    if(crafted){
        float3 bounce=lerp(float3(.33,.195,.104),float3(.412,.506,.718),saturate(.556+n.y*.61));
        fill=lerp(bounce,float3(.691,.739,.816)*(.71+.28*n.y),_CloudCover);
    }
    float3 direct=lerp(crafted?float3(1.16,1.032,.865):float3(1.7,1.46,1.07),float3(2.21,1.16,.65),_Eventide)
        *sun*shadow*(1-.977*_CloudCover);
    Irradiance skyRoom=incident(i.p,n,fill);
    fill=skyRoom.indirect;
    if(k==226)fill*=float3(.73,.86,.91);
    float openness=crafted ? lerp(.16,1.12,smoothstep(.035,1,ao)) : lerp(.19,1.05,ao);
    float3 diffuse=color*(fill*openness+direct)* (1-.88*metallic);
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
    float3 lit=diffuse+specular*skyRoom.occlusion;
    if(crafted){
        float3 R=reflect(-V,n);
        float skyline=smoothstep(-.058,.158,R.y);
        float3 ground=lerp(float3(.052,.03,.015),float3(.492,.371,.223),smoothstep(.13,.65,-R.y));
        float3 sky=lerp(float3(.133,.183,.244),float3(.764,.844,.992),smoothstep(.17,.76,R.y));
        float3 surround=lerp(ground,sky,skyline);
        float gleam=pow(saturate(1-abs(R.y-.121)),31)*.98+.35*pow(saturate(1-abs(R.y+.263)),24);
        float back=pow(saturate(dot(R,normalize(float3(.26,.19,-.98)))),37);
        float3 edge=lerp(float3(.64,.355,.142),1,skyline)*(gleam*.68+back);
        float3 foil=lerp(color,float3(1,.794,.565),grazing*.56);
        float3 brass=foil*(surround+edge+sun*shadow*float3(1,.91,.76)*.264+.092)*(.31+.74*ao)
            +specular*.849+pow(saturate(dot(R,SunDir)),47)*shadow*float3(1.09,.84,.532);
        lit=lerp(lit,brass,smoothstep(.17,.89,metallic));
        if(k==227)lit+=color*float3(.14,.24,.38);
    }
    // Roll bright plaster off softly while keeping the brass highlights.
    if(crafted){
        // Gradual roll-off on sunlit limestone and polished gold.
        float3 shoulder=max(0,lit-.413);
        lit=min(lit,.413)+.587*shoulder/(.587+shoulder);
    }else lit=lit/(1+max(0,lit-.63)*.79);
    lit+=leaf*color*float3(1.24,1.13,.72)*(.115+.75*pow(saturate(dot(-V,SunDir)),3))*shadow;
    if(k==254)lit+=color*float3(.039,.081,.066)*ao;
    if(k==255)lit*=float3(.674,.741,.839);
    float pool=saturate(1-length(i.p-_WarmPool.xyz)*_WarmPool.w);
    lit+=color*float3(.91,.49,.18)*pool*pool*_LanternPower;
    lit+=color*skyRoom.lamps;
    float3 glow=lamp*(.51*color+float3(.862,.643,.325))*(1.12+_Moonlight*1.06);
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
