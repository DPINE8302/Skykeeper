#ifndef SKYKEEPER_PASTURE
#define SKYKEEPER_PASTURE
#include "Daylight.hlsl"

float4 hillside(float3 p,float3 up,float4 mask,float4 earth,float2 mapUV) {
    float3 face=normalize(cross(ddy(p),ddx(p)));
    if(dot(face,up)<0)face=-face;
    float3 n=normalize(lerp(up,face,.16+.2*(1-up.y)));
    float2 q=p.xz;
    float d=length(p-_WorldSpaceCameraPos);
    float detailed=1-smoothstep(40,280,d);
    float fieldTint=fbm(q*.0061);
    float moss=field(q*.082+.76*fieldTint);
    float stain=field(q*.425+float2(2*moss,fieldTint))-.5;
    float roughEdge=field(q*2.13+.434*stain);
    // First Light's original terrain scales are 5.25, 3.8, 15 and 11 metres.
    float2 warp=q+(float2(moss,fieldTint)*1.8+.25*stain);
    float2 turfUV=warp/5.25;
    float2 dirtUV=(q+.27*float2(stain,moss))/3.8;
    float3 meadow=firstLightDye(turfUV,0);
    float3 earthDye=firstLightDye(dirtUV,1);
    float2 grass=firstLightBrush(turfUV,0);
    float2 dirt=firstLightBrush(dirtUV,1);
    float river=smoothstep(.031,.63,mask.b);
    float dry=saturate(.58*fieldTint+.25*moss+.16*stain+.29*mask.r-.24*mask.g-.18*river);
    float forest=smoothstep(.41,.63,.48*fieldTint+.44*moss+.23*mask.g)*(1-mask.r);
    float3 turf=lerp(float3(.022,.12,.021),float3(.38,.445,.042),dry);
    turf=lerp(turf,meadow*lerp(float3(.63,.89,.724),float3(1.32,1.08,.793),dry),.51+.27*detailed);
    turf=lerp(turf,turf*float3(.23,.52,.52),forest*.93);
    float plateau=smoothstep(810,1250,p.z)*(1-smoothstep(-622,58,p.x));
    float golden=smoothstep(485,649,p.y)*(1-smoothstep(764,886,p.y));
    float3 hay=float3(.773,.408,.041)*(.64+1.2*meadow.g+.127*stain);
    turf=lerp(turf,hay,golden*(.093+.907*plateau));
    float bank=saturate(smoothstep(-.96,.14,SAMPLE_TEXTURE2D_LOD(_Bathymetry,sampler_Catchment,mapUV,0).r*65.535-16+stain*.42));
    float3 path=lerp(earthDye,float3(.471,.326,.151),.31)*(.92+.21*moss);
    float walked=trackWeight(q,up.y,roughEdge+.64*stain);
    turf=lerp(turf,path,walked);
    turf=lerp(turf,lerp(path,float3(.133,.163,.139),.59),bank);
    float alpine=smoothstep(578,901,p.y)*smoothstep(-539,363,p.x);
    float3 planes=p*.066667;
    planes.y+=.069*planes.x+.035*planes.z;
    float3 w=pow(abs(n),5);w/=max(.001,w.x+w.y+w.z);
    float3 granite=firstLightDye(planes.zy,2)*w.x+
        firstLightDye(planes.xz,2)*w.y+firstLightDye(planes.xy,2)*w.z;
    float2 cleavage=firstLightBrush(planes.zy,2)*w.x+
        firstLightBrush(planes.xz,2)*w.y+firstLightBrush(planes.xy,2)*w.z;
    float ridge=earth.b;
    float tilt=1-saturate(n.y*.72+face.y*.28);
    float cliff=smoothstep(.11-.052*alpine,.324-.134*alpine,tilt+.051*stain);
    float strength=lerp(.435,.205,alpine);
    float3 ledge=lerp(float3(.452,.345,.262),float3(.131,.149,.228),saturate(.52*alpine+.33*ridge+.36*fieldTint-.23*stain));
    ledge*=.607+2.24*granite;
    float coast=1-smoothstep(.02,.25,SAMPLE_TEXTURE2D_LOD(_Coast,sampler_Catchment,mapUV,0).r);
    float rock=saturate(max(cliff,coast)+alpine*.39+bank*.32);
    float3 base=lerp(turf,ledge,rock);
    float3 soilN=float3(grass.x,0,grass.y);
    float3 tyreN=float3(dirt.x,0,dirt.y);
    float3 wallN=float3(cleavage.x*(w.y+w.z),cleavage.y*(w.x+w.z),cleavage.x*w.x+cleavage.y*w.y);
    float3 tooth=lerp(lerp(soilN,tyreN,walked),wallN,rock);
    // Accumulation catches in the shaded hollow and slips off exposed ribs.
    float glide=smoothstep(1050,2130,p.x)*smoothstep(358,1020,p.z);
    float basin=smoothstep(338,838,p.x)*smoothstep(1070,1603,p.z);
    float windward=.55*n.z+.45*n.x;
    float firn=(.49+earth.a*.38-ridge*.44)*.135;
    float altitude=p.y+glide*129+basin*72+windward*52+firn*814;
    float cap=smoothstep(812,912,altitude-tilt*374+stain*58+(fieldTint-.5)*136);
    float slip=.172+firn+max(0,altitude-905)*.00026;
    float snow=cap*(1-smoothstep(slip-.045,slip+.055,tilt+.034*stain));
    float3 rime=firstLightDye(warp/11,3);
    float3 frost=lerp(float3(.335,.542,.845),rime,saturate(.74+ridge*.53+.21*stain));
    base=lerp(base,frost,snow);
    tooth=lerp(tooth,firstLightBrush(warp/11,3).xxy*float3(1,0,1),snow);
    n=normalize(n+tooth*strength*(.29+.71*detailed));
    float visibility=earth.g;
    if(_Inspection==1)return float4(saturate(base),1);
    if(_Inspection==2)return float4(SRGBToLinear(.5+n*.5),1);
    if(_Inspection==3)return float4(lerp(.78,.57,bank),0,visibility,1);
    float shade=MainLightRealtimeShadow(TransformWorldToShadowCoord(p+n*.009))*inSun(p,earth);
    float3 fill=lerp(float3(.216,.31,.551),float3(.66,.72,.852),_CloudCover);
    float3 key=lerp(float3(1.53,1.367,1.019),float3(2.29,1.085,.615),_Eventide);
    float sun=shade*saturate(dot(n,SunDir))*(1-.973*_CloudCover);
    Irradiance garden=incident(p,n,fill);
    float3 colour=base*(garden.indirect*(.57+.43*n.y)*(.19+.93*visibility)+sun*key);
    colour+=garden.lamps*base;
    float exposure=max(colour.r,max(colour.g,colour.b));
    float roll=.668+.332*(1-exp(-max(0,exposure-.668)/.332));
    colour*=min(1,roll/max(.001,exposure));
    return float4(air(colour,p),1);
}
#endif
