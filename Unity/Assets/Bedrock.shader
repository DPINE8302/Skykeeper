Shader "Skykeeper/Bedrock"
{
    Properties
    {
        [HideInInspector] _TerrainHolesTexture("Holes",2D)="white"{}
        [HideInInspector] _Control("Control",2D)="red"{}
        [HideInInspector] _Splat0("Layer",2D)="white"{}
        _Bed("Rock",2D)="white"{}
        _BedN("Fractures",2D)="gray"{}
        _Turf("Grass",2D)="white"{}
        _TurfN("Turf normal",2D)="gray"{}
        _Walk("_Walk",2D)="white"{}
        _Bathymetry("Signed water depth",2D)="black"{}
        _Coast("Rim distance",2D)="white"{}
        _SkyView("_SkyView",2D)="white"{}
        _Meadow("_Meadow",2D)="white"{}
        _MeadowN("_MeadowN",2D)="white"{}
        _MeadowARM("_MeadowARM",2D)="white"{}
        _Shale("_Shale",2D)="white"{}
        _ShaleN("_ShaleN",2D)="white"{}
        _ShaleARM("_ShaleARM",2D)="white"{}
        _Track("_Track",2D)="white"{}
        _TrackN("_TrackN",2D)="white"{}
        _TrackARM("_TrackARM",2D)="white"{}
        _Silt("_Silt",2D)="white"{}
        _SiltN("_SiltN",2D)="white"{}
        _SiltARM("_SiltARM",2D)="white"{}
        _Catchment("Land use and relief shadow",2D)="white"{}
    }
    SubShader
    {
        Tags { "Queue"="Geometry-100" "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "TerrainCompatible"="True" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma target 4.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "Valley.hlsl"
            #include "Continent/Streets.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURE2D(_Walk);
            TEXTURE2D(_Bathymetry);
            float _ExposeBed;
            TEXTURE2D(_Coast);
            TEXTURE2D(_SkyView);
            TEXTURE2D(_Meadow);
            TEXTURE2D(_MeadowN);
            TEXTURE2D(_MeadowARM);
            TEXTURE2D(_Shale);
            TEXTURE2D(_ShaleN);
            TEXTURE2D(_ShaleARM);
            TEXTURE2D(_Track);
            TEXTURE2D(_TrackN);
            TEXTURE2D(_TrackARM);
            TEXTURE2D(_Silt);
            TEXTURE2D(_SiltN);
            TEXTURE2D(_SiltARM);
            float _ForestActive, _SurveyGrid;
            TEXTURE2D(_CanopyLight); SAMPLER(sampler_CanopyLight);
            TEXTURE2D(_Bed); SAMPLER(sampler_Bed);
            TEXTURE2D(_BedN); TEXTURE2D(_Turf); TEXTURE2D(_TurfN);
            TEXTURE2D(_TerrainHolesTexture); SAMPLER(sampler_TerrainHolesTexture);
            TEXTURE2D(_Catchment); SAMPLER(sampler_Catchment);
            struct Input { float3 pos:POSITION; float3 normal:NORMAL; };
            struct V {float4 clipPos:SV_POSITION; float3 p:TEXCOORD0;float3 normal:TEXCOORD1;};
            V vert(Input v)
            {
                V o; o.p=TransformObjectToWorld(v.pos);o.clipPos=TransformWorldToHClip(o.p);
                o.normal=TransformObjectToWorldNormal(v.normal);return o;
            }
            float4 frag(V i):SV_Target
            {
                float3 p=i.p;
                float2 uv=p.xz/float2(8192,4608)+.5;
                clip(SAMPLE_TEXTURE2D(_TerrainHolesTexture,sampler_TerrainHolesTexture,uv).r-.5);
                float4 info=SAMPLE_TEXTURE2D(_Catchment,sampler_Catchment,(uv*2048+.5)/2049);
                float op=SAMPLE_TEXTURE2D(_SkyView,sampler_Catchment,uv).r;
                float4 earth=SAMPLE_TEXTURE2D_LOD(_DivideLight,sampler_DivideLight,divideUV(p),0);
                if(_Voyage>.5){op=earth.g;info.a=inSun(p,earth);}
                float trail=SAMPLE_TEXTURE2D(_Walk,sampler_Catchment,uv).r*8;
                float3 n=normalize(i.normal);
                float3 face=normalize(cross(ddy(p),ddx(p)));
                face*=sign(dot(face,n));
                float footprint=max(length(ddx(p)),length(ddy(p)));
                float nearDetail=1-smoothstep(.35,5,footprint);
                float relief=1-saturate(n.y);
                float crag=smoothstep(640,920,p.y);
                float rock=smoothstep(.089-.039*crag,.27-.079*crag,relief);
                n=normalize(lerp(n,face,.24*rock+.06));
                float2 q=p.xz;
                float broad=fbm(q*.005);
                float patch=fbm(q*.028+3*broad);
                float3 w=pow(abs(n),4);w/=max(.001,w.x+w.y+w.z);
                // Rock in world space with a dipping bedding plane and intersecting joints.
                float strata=p.y+.043*p.x-.031*p.z+3*sin(p.x*.021+p.z*.01);
                float grain=dot(w,float3(field(p.zy*.21),field(q*.21),field(p.xy*.21)));
                grain=lerp(.5,grain,nearDetail);
                float sediment=1-smoothstep(495,700,p.y);
                float band=strata/17+patch*1.9+grain*.44+sin(strata/26)*.21;
                float split=smoothstep(.32,.5,abs(frac(band)-.5))*(1-smoothstep(2,11,footprint));
                float fissure=abs(frac((p.x*.8+p.z*.6+p.y*.067)/11+patch*.88+grain*.09)-.5);
                float joint=(1-smoothstep(.01,.07,fissure))*nearDetail;
                float3 stone=lerp(float3(.089,.088,.113),float3(.53,.385,.227),saturate(.25+patch*.68+.12*sediment*sin(band*3.14)));
                stone=lerp(stone,lerp(float3(.093,.113,.161),float3(.396,.39,.38),patch),1-sediment);
                stone*=1-.22*split*sediment-.28*joint;
                float green=saturate(.25+1.32*broad-.85*patch+info.g*.34);
                float3 grass=lerp(float3(.374,.401,.057),float3(.029,.158,.022),green);
                float wood=smoothstep(.42,.65,broad*.5+patch*.58+info.g*.12)*(1-info.r);
                grass=lerp(grass,float3(.009,.058,.027),wood*.97);
                // Cultivated flats use the river terrace and the gentle side of the valley.
                float farm=smoothstep(1210,2030,-p.x)*smoothstep(135,538,-p.z)*(1-smoothstep(.018,.052,relief));
                farm*=(1-smoothstep(.005,.16,info.b))*(1-smoothstep(.09,.62,info.r));
                float2 fieldUV=float2(.945*p.x+.328*p.z,-.328*p.x+.945*p.z)/float2(124,62);
                fieldUV+=float2(.76*broad,.24*broad+.29*sin(fieldUV.x*.83));
                fieldUV.x+=hash21(float2(floor(fieldUV.y),23))*1.65;
                float harvest=hash21(floor(fieldUV));
                float3 crop=lerp(float3(.13,.249,.027),float3(.98,.599,.071),harvest);
                float2 boundary=abs(frac(fieldUV)-.5);
                float furrow=sin(6.28318*(fieldUV.y*13+fieldUV.x*2));
                crop*=1-.43*smoothstep(.434,.487,max(boundary.x,boundary.y));
                crop*=1+.136*furrow*(1-smoothstep(2,7,footprint));
                float row=1-smoothstep(.11,.26,abs(frac(fieldUV.y*8)-.5));
                float groves=row*(1-smoothstep(.31,.48,harvest))*(1-smoothstep(6,13,footprint));
                crop=lerp(crop,float3(.022,.084,.014),groves*.81);
                grass=lerp(grass,crop,farm*.92);
                float gold=smoothstep(527,668,p.y)*(1-smoothstep(740,838,p.y));
                float plateau=smoothstep(803,1276,p.z)*(1-smoothstep(-622,58,p.x));
                grass=lerp(grass,float3(.78,.45,.048)*(.83+.43*patch),gold*(.17+.8*plateau));
                grass=lerp(grass,float3(.265,.185,.105),info.r*.32);
                float3 base=lerp(grass,stone,rock);
                base=lerp(base,float3(.315,.269,.13),info.b*(1-rock)*.42);
                // Accumulation follows the cold lee side and the hollows of the
                // actual height field. Scoured ribs break up the snow line.
                float lee=.55*n.z+.45*n.x;
                float drift=(.79-op)*124+lee*58+(patch-.5)*116+(broad-.5)*107;
                float glacier=smoothstep(1050,2130,p.x)*smoothstep(358,1020,p.z);
                float frost=smoothstep(338,838,p.x)*smoothstep(1070,1603,p.z);
                float iceRun=glacier*(1-smoothstep(55,345,abs(p.x-1960-.51*(p.z-634)+89*(patch-.5))));
                float snow=smoothstep(806,1006,p.y+drift-relief*297+glacier*131+frost*64+iceRun*142);
                snow=max(snow,glacier*info.b*smoothstep(685,825,p.y));
                snow*=1-.33*info.b*(1-smoothstep(1000,1026,p.y));
                base=lerp(base,float3(.855,.909,.99),snow);
                base*=(.53+.83*patch)*(.67+.66*grain);
                float close=1-smoothstep(15,130,distance(p,_WorldSpaceCameraPos));
                float micro=field(p.xz*3.4)*.46+field(p.xz*10.2)*.32+field(p.xz*28)*.22;
                base*=1+close*(micro-.5)*.84;
                // Two metric scales keep bedding legible across a cliff and at the foot.
                float3 coord=p/33;
                float scar=fbm(p.xz*.022+float2(.003,.007)*p.y);
                coord+=float3(.52*scar,.43*broad,.37*scar);
                coord.y+=.11*coord.x+.035*coord.z;
                coord+=float3(broad,patch,broad)*.58;
                float3 stoneMap=SAMPLE_TEXTURE2D(_Bed,sampler_Bed,coord.zy).rgb*w.x+
                    SAMPLE_TEXTURE2D(_Bed,sampler_Bed,coord.xz).rgb*w.y+
                    SAMPLE_TEXTURE2D(_Bed,sampler_Bed,coord.xy).rgb*w.z;
                float2 nx=SAMPLE_TEXTURE2D(_BedN,sampler_Bed,coord.zy).xy*2-1;
                float2 ny=SAMPLE_TEXTURE2D(_BedN,sampler_Bed,coord.xz).xy*2-1;
                float2 nz=SAMPLE_TEXTURE2D(_BedN,sampler_Bed,coord.xy).xy*2-1;
                float3 bump=w.x*float3(0,nx.y,nx.x)+w.y*float3(ny.x,0,ny.y)+w.z*float3(nz,0);
                float3 turf=SAMPLE_TEXTURE2D(_Turf,sampler_Bed,q/9).rgb;
                float2 turfN=SAMPLE_TEXTURE2D(_TurfN,sampler_Bed,q/9).xy*2-1;
                // Expose rock ribs where winter cover breaks across the steep headwall.
                float rib=fbm(float2(.014*p.x-.022*p.z,.004*strata)+patch*.71);
                float alpine=smoothstep(690,970,p.y)*rock;
                float cut=fbm(float2(.067*p.x+.041*p.z,.017*p.y)+float2(1.86*scar,.62*patch));
                float exposure=smoothstep(.159,.419,relief+.42*(rib-.5)+.22*(cut-.5)+.14*(grain-.5)+.18*(op-.78));
                // Fractured rock teeth on the headwall above the tarn.
                float crags=glacier*smoothstep(1026,1142,p.y)*smoothstep(.058,.198,relief);
                exposure=max(exposure,crags*smoothstep(.30,.67,cut+.46*(rib-.5)+.47*(scar-.5)));
                snow*=1-alpine*exposure;
                float stoneWeight=rock*(1-snow*.89);
                float3 bare=lerp(base,stoneMap*float3(1.02,.96,.85),.73);
                float3 turfTint=lerp(clamp(.38+turf*4,.34,1.67),1,saturate(snow+footprint*.15));
                base=lerp(base*turfTint,bare,stoneWeight*.83);
                base=lerp(base,stoneMap*float3(.47,.55,.76)*(.34+rib),alpine*.94);
                base=lerp(base,float3(.677,.775,.995)*(.72+rib*.31+.13*grain+.13*(op-.6)),snow);
                base=lerp(base,base*float3(.59,.89,1.14),glacier*info.b*snow);
                base*=1+alpine*(rib-.51)*.65;
                // Surface texture density follows physical metres on each plane.
                // Use the same path-distance field for the tread and grass clearance.
                float2 tread=q/3.65+.034*broad;
                float pathWeight=1-smoothstep(.71,2.25,trail+(.5-micro)*.71+(patch-.5)*.44);
                float3 gr=SAMPLE_TEXTURE2D(_Meadow,sampler_Bed,tread*.94).rgb;
                float3 tr=SAMPLE_TEXTURE2D(_Track,sampler_Bed,tread).rgb;
                float3 mud=SAMPLE_TEXTURE2D(_Silt,sampler_Bed,q/2.71).rgb;
                float3 turfArm=SAMPLE_TEXTURE2D(_MeadowARM,sampler_Bed,tread*.94).rgb;
                float3 pathArm=SAMPLE_TEXTURE2D(_TrackARM,sampler_Bed,tread).rgb;
                float3 mudArm=SAMPLE_TEXTURE2D(_SiltARM,sampler_Bed,q/2.71).rgb;
                float2 grassNormal=SAMPLE_TEXTURE2D(_MeadowN,sampler_Bed,tread*.94).xy*2-1;
                float2 trackNormal=SAMPLE_TEXTURE2D(_TrackN,sampler_Bed,tread).xy*2-1;
                float2 mudNormal=SAMPLE_TEXTURE2D(_SiltN,sampler_Bed,q/2.71).xy*2-1;
                float soil=saturate(info.b*.74+.44*info.g+.53*smoothstep(.44,.72,patch));
                soil=saturate(soil+.4*pathWeight);
                float3 ground=lerp(gr*float3(.76,.82,.6),tr*1.11,pathWeight);
                ground=lerp(ground,mud*1.89,soil*.84);
                float3 scatter=lerp(lerp(turfArm,pathArm,pathWeight),mudArm,soil);
                float2 floorN=lerp(lerp(grassNormal,trackNormal,pathWeight),mudNormal,soil);
                float3 wash=lerp(float3(.86,.64,.43),float3(.47,.68,.37),green);
                ground*=lerp(wash*1.52,1,pathWeight);
                float dry=smoothstep(.06,.28,relief);
                float coverage=(1-dry)*(1-snow);
                float nearGrass=1-smoothstep(25,178,length(p-_WorldSpaceCameraPos));
                base=lerp(base,ground*scatter.r*float3(1.12,1.21,1.03),coverage*max(.83*nearGrass,.72*pathWeight));
                // Resolve crossings and parallel plots in a flight view without
                // painting tracks through trees or across the river.
                float highView=smoothstep(410,1709,length(p-_WorldSpaceCameraPos));
                float avenue=1-smoothstep(2.1,7.4,trail);
                base=lerp(base,float3(.72,.49,.219),highView*avenue*coverage*.76);
                // Dipping beds at cliff scale and fractured stone at hand scale.
                float3 planes=(p+float3(0,.125*p.x-.075*p.z,0))/float3(51,33,51);
                float bandWarp=fbm(float2(.003*p.x+.006*p.z,.007*p.y)+broad*.7);
                planes+=float3(.46*broad,.34*patch+.69*bandWarp,.39*broad);
                planes.y+=.004*p.y*(broad-.41);
                float3 slab=SAMPLE_TEXTURE2D(_Shale,sampler_Bed,planes.zy).rgb*w.x+
                    SAMPLE_TEXTURE2D(_Shale,sampler_Bed,planes.xy).rgb*w.z+stoneMap*w.y;
                float2 r1=SAMPLE_TEXTURE2D(_ShaleN,sampler_Bed,planes.zy).xy*2-1;
                float2 r2=SAMPLE_TEXTURE2D(_ShaleN,sampler_Bed,planes.xy).xy*2-1;
                float2 a1=SAMPLE_TEXTURE2D(_ShaleARM,sampler_Bed,planes.zy).rg;
                float2 a2=SAMPLE_TEXTURE2D(_ShaleARM,sampler_Bed,planes.xy).rg;
                float2 ra=w.x*a1+w.z*a2+w.y*float2(1,.8);
                float3 cleavage=w.x*float3(0,r1.y,r1.x)+w.z*float3(r2,0);
                float tint=dot(slab,float3(.23,.61,.16));
                float3 bedColor=lerp(float3(1.22,1.01,.8),float3(.52,.64,.76),alpine);
                float3 bed=bedColor*tint*1.55*ra.x*(.45+patch);
                base=lerp(base,bed,stoneWeight*(.18+.47*(1-alpine)));
                float facets=fbm(float2(.032*p.x-.014*p.z,.009*p.y+.011*p.z)+2*scar);
                float flake=abs(frac(1.8*facets+bandWarp*.8)-.5);
                base*=max(.29,1+alpine*(1-snow)*(1.06*(scar-.54)+.82*(facets-.5)-.31*(1-smoothstep(.012,.064,flake))));
                // Dampen the gutter below each drainage divide. The catchment
                // map stores contributing area, not a decorative noise mask.
                float drainage=smoothstep(.12,.65,info.g)*smoothstep(510,820,p.y);
                base*=1-.36*drainage*(1-.62*snow);
                float snowGrain=field(q*.86+3*patch)*.41+field(q*3.5)*.27+micro*.32;
                base*=1+snow*close*(snowGrain-.5)*.36;
                float fracture=abs(frac(band*.34+.76*scar+.52*cut)-.5);
                float cracks=1-smoothstep(.012,.078,fracture);
                float ledges=1-smoothstep(.06,.18,abs(frac(band*.48)-.5));
                base*=1-alpine*(1-snow)*(.29*cracks+.16*ledges+.09);
                float iceJoint=abs(frac(.086*p.y+.037*p.x-.021*p.z+1.27*facets+.64*cut)-.5);
                base*=1-crags*(1-snow)*(.25+.41*(1-smoothstep(.024,.127,iceJoint)));
                float3 microN=lerp(float3(floorN.x,0,floorN.y),cleavage*.81+bump*.55,dry);
                float roughness=lerp(scatter.g,ra.y,rock);
                float2 texel=(p.xz/float2(4,2.25)+1024.5)/2049;
                float rim=SAMPLE_TEXTURE2D_LOD(_Coast,sampler_Catchment,texel,0).r;
                float retreat=.18+.32*scar+.22*(grain-.5)+.12*(patch-.5);
                float outcrop=(1-smoothstep(.02,retreat,rim))*(1-snow*.87);
                float3 limestone=lerp(stoneMap*.91,bed,.54)*float3(.94,.99,1.16);
                base=lerp(base,limestone,outcrop);
                n=normalize(n+bump*outcrop*.52);
                float depth=SAMPLE_TEXTURE2D_LOD(_Bathymetry,sampler_Catchment,texel,0).r*65.535-16;
                float cobble=fbm(q*.76+patch*3);
                float bank=smoothstep(-.62,.095,depth+.19*(grain-.5));
                float3 gravel=lerp(float3(.108,.099,.084),float3(.445,.36,.19),.37*patch+.63*cobble);
                gravel*=.58+.76*grain+.23*micro;
                base=lerp(base,gravel,bank*(1-.7*snow));
                if(_SurveyMode>.5) base=float3(.53,.50,.46);
                else n=normalize(n+microN*(1-.88*snow));
                if(_Voyage>.5){
                    float alpineBand=smoothstep(633,894,p.y)*smoothstep(-539,363,p.x);
                    // Snow stays in chutes, avalanches away from the lees of steep ribs,
                    // and leaves hard cold edges along ribs exposed to the wind.
                    float spine=earth.b;
                    float firn=(.49+earth.a*.38-spine*.44)*.135;
                    float altitude=p.y+glacier*129+frost*72+iceRun*102+lee*40;
                    float crust=altitude-relief*414+firn*814+(scar-.5)*94+(cut-.51)*106;
                    float cap=smoothstep(823,883,crust);
                    float slip=.166+firn+max(0,altitude-905)*.00021;
                    float pitch=1-saturate(lerp(i.normal.y,n.y,.11));
                    cap*=1-smoothstep(slip-.043,slip+.042,pitch+.058*(grain-.5)+.09*(facets-.48));
                    cap=max(cap,smoothstep(930,1082,p.y)*(1-spine)*.56);
                    float frame=saturate(.17+.52*scar+.26*cut+.16*facets+.26*(spine-.46));
                    float3 shale=lerp(float3(.024,.048,.091),float3(.267,.232,.214),frame);
                    shale*=.25+.58*stoneMap.g+.438*grain+.26*spine;
                    float fault=1-smoothstep(.018,.093,abs(facets-.34*cut-.167));
                    shale*=1-fault*.37;
                    float3 mantle=lerp(float3(.187,.382,.731),float3(.918,.96,.989),saturate(.23+spine+.18*grain+.196*(cut-.6)));
                    float snowline=smoothstep(718,842,altitude);
                    float lithic=saturate(rock+.66*snowline);
                    float3 color=lerp(lerp(base,shale,lithic),mantle*(.841+.218*patch+.11*grain),cap);
                    base=lerp(base,color,alpineBand);
                    n=normalize(lerp(n,face,alpineBand*.31));
                    snow=lerp(snow,cap,alpineBand);
                    base=paving(base,p,n,i.normal.y);
                }
                float shadow=MainLightRealtimeShadow(TransformWorldToShadowCoord(p));
                if(_SurveyMode<.5 && _ForestActive>.5)
                    shadow*=SAMPLE_TEXTURE2D(_CanopyLight,sampler_CanopyLight,uv).r;
                float sun=saturate(dot(n,SunDir))*info.a*shadow;
                float3 halfDir=normalize(SunDir+normalize(_WorldSpaceCameraPos-p));
                float glint=pow(saturate(dot(n,halfDir)),lerp(92,7,roughness))*sun;
                float3 ambient=float3(.159,.252,.482)*(.58+.42*n.y)*(.18+.99*op);
                float3 lit=base*(ambient+float3(2.29,1.94,1.36)*sun);
                if(_Voyage>.5){
                    float ice=smoothstep(695,930,p.y)*smoothstep(-469,378,p.x);
                    float3 sky=lerp(float3(.243,.342,.508),float3(.073,.183,.413),ice);
                    float3 bounce=sky*(.574+.46*n.y)*(.149+.98*op);
                    float3 sunlight=lerp(float3(2.34,1.99,1.39),float3(2.08,1.47,1.029),ice);
                    lit=base*(sunlight*sun+bounce);
                    lit+=float3(.039,.083,.142)*ice*saturate(.98-sun)*(.14+.76*op);
                }
                if(_SurveyMode<.5)
                {
                    // Light catches south-facing limestone ledges at altitude.
                    lit+=rock*(1-snow)*saturate(.68+op*.42)*pow(saturate(dot(n,SunDir)),2)
                        *float3(.121,.073,.041)*info.a;
                    float flight=smoothstep(364,1960,length(p-_WorldSpaceCameraPos));
                    lit*=1+flight*(.33*(op-.7)+.18*(patch-.48));
                    lit=lerp(lit,lit*float3(1.13,1.064,1.02),flight);
                    lit+=glint*(.014+.065*info.b);
                    // Compress the sunlit snow shoulder before the framebuffer clips.
                    float peak=max(lit.r,max(lit.g,lit.b));
                    float roll=.69+.31*(1-exp(-max(0,peak-.69)/.31));
                    lit*=min(1,roll/max(.001,peak));
                }

                if(_SurveyMode>1.5)
                {
                    float contour=abs(frac(p.y/10+.5)-.5);
                    float interval=max(.006,fwidth(p.y)/10);
                    float isoline=(1-smoothstep(.0,interval,contour))*(1-smoothstep(.12,.5,interval));
                    lit=lerp(lit,float3(.14,.095,.055),isoline*.7);
                    lit=lerp(lit,float3(.04,.48,.48),smoothstep(.95,.99,info.r)*.69);
                }
                if(_ExposeBed>.5)
                {
                    // One metre contours follow local water depth even on a slope.
                    float delta=max(.025,fwidth(depth));
                    float stripe=1-smoothstep(.0,delta,abs(frac(depth+.5)-.5));
                    float3 palette=lerp(float3(.56,.391,.174),float3(.067,.322,.297),smoothstep(.12,2.6,depth));
                    palette=lerp(palette,float3(.018,.056,.155),smoothstep(2.3,8.5,depth));
                    float3 survey=palette*(.58+.6*sun+.27*grain);
                    survey+=float3(.2,.33,.34)*stripe*.62*(1-smoothstep(.15,.55,delta));
                    lit=lerp(lit,survey,smoothstep(-.04,.04,depth)*.92);
                }
                if(_SurveyGrid>.5)
                {
                    float2 tile=(p.xz+float2(4096,2304))/512;
                    float2 edge=abs(frac(tile+.5)-.5)/max(fwidth(tile),.00001);
                    float d=min(edge.x,edge.y);
                    lit=lerp(lit,float3(.009,.021,.029),.68*(1-smoothstep(.68,1.48,d)));
                    lit=lerp(lit,float3(1,.91,.58),.92*(1-smoothstep(.17,.87,d)));
                }
                return float4(air(lit,p),1);
            }
            ENDHLSL
        }
    }
}
