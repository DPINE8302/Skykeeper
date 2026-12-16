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
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURE2D(_Walk);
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
            float _ForestActive;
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
                float trail=SAMPLE_TEXTURE2D(_Walk,sampler_Catchment,uv).r*8;
                float3 n=normalize(i.normal);
                float3 face=normalize(cross(ddy(p),ddx(p)));
                face*=sign(dot(face,n));
                float footprint=max(length(ddx(p)),length(ddy(p)));
                float nearDetail=1-smoothstep(.35,5,footprint);
                float relief=1-saturate(n.y);
                float rock=smoothstep(.089,.27,relief);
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
                float3 grass=lerp(float3(.26,.239,.053),float3(.038,.115,.028),green);
                float wood=smoothstep(.42,.65,broad*.5+patch*.58+info.g*.12)*(1-info.r);
                grass=lerp(grass,float3(.014,.078,.048),wood*.88);
                // Cultivated flats use the river terrace and the gentle side of the valley.
                float farm=smoothstep(1400,2250,-p.x)*smoothstep(140,560,-p.z)*(1-smoothstep(.009,.038,relief));
                farm*=(1-smoothstep(.005,.16,info.b))*(1-smoothstep(.09,.62,info.r));
                float2 fieldUV=float2(.945*p.x+.328*p.z,-.328*p.x+.945*p.z)/float2(124,62);
                fieldUV+=float2(.76*broad,.24*broad+.29*sin(fieldUV.x*.83));
                fieldUV.x+=hash21(float2(floor(fieldUV.y),23))*1.65;
                float harvest=hash21(floor(fieldUV));
                float3 crop=lerp(float3(.18,.25,.038),float3(.76,.465,.083),harvest);
                float2 boundary=abs(frac(fieldUV)-.5);
                crop*=1-.33*smoothstep(.453,.497,max(boundary.x,boundary.y));
                grass=lerp(grass,crop,farm*.92);
                grass=lerp(grass,float3(.62,.399,.097),smoothstep(495,690,p.y)*(1-smoothstep(715,900,p.y))*.54);
                grass=lerp(grass,float3(.265,.185,.105),info.r*.32);
                float3 base=lerp(grass,stone,rock);
                base=lerp(base,float3(.315,.269,.13),info.b*(1-rock)*.42);
                float snow=smoothstep(810,1060,p.y+(patch-.5)*175+(broad-.5)*154-relief*354);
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
                float exposure=smoothstep(.29,.68,relief+.61*(rib-.5)+.15*(grain-.5));
                snow*=1-alpine*exposure;
                float stoneWeight=rock*(1-snow*.89);
                float3 bare=lerp(base,stoneMap*float3(1.02,.96,.85),.73);
                float3 turfTint=lerp(clamp(.38+turf*4,.34,1.67),1,saturate(snow+footprint*.15));
                base=lerp(base*turfTint,bare,stoneWeight*.83);
                base=lerp(base,stoneMap*float3(.68,.73,.83)*(.45+rib),alpine*.9);
                base=lerp(base,float3(.74,.804,.92)*(.82+rib*.29),snow);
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
                base=lerp(base,ground*scatter.r,coverage*max(.91*nearGrass,.72*pathWeight));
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
                float3 bedColor=lerp(float3(1.22,1.01,.8),float3(.68,.78,.93),alpine);
                float3 bed=bedColor*tint*1.55*ra.x*(.45+patch);
                base=lerp(base,bed,stoneWeight*(.18+.47*(1-alpine)));
                float facets=fbm(float2(.032*p.x-.014*p.z,.009*p.y+.011*p.z)+2*scar);
                float flake=abs(frac(1.8*facets+bandWarp*.8)-.5);
                base*=1+alpine*(1-snow)*(.98*(scar-.54)+.67*(facets-.5)-.26*(1-smoothstep(.012,.064,flake)));
                float3 microN=lerp(float3(floorN.x,0,floorN.y),cleavage*.81+bump*.55,dry);
                float roughness=lerp(scatter.g,ra.y,rock);
                if(_SurveyMode>.5) base=float3(.53,.50,.46);
                else n=normalize(n+microN*(1-.88*snow));
                float shadow=MainLightRealtimeShadow(TransformWorldToShadowCoord(p));
                if(_SurveyMode<.5 && _ForestActive>.5)
                    shadow*=SAMPLE_TEXTURE2D(_CanopyLight,sampler_CanopyLight,uv).r;
                float sun=saturate(dot(n,SunDir))*info.a*shadow;
                float3 halfDir=normalize(SunDir+normalize(_WorldSpaceCameraPos-p));
                float glint=pow(saturate(dot(n,halfDir)),lerp(92,7,roughness))*sun;
                float3 ambient=float3(.157,.215,.308)*(.59+.41*n.y)*(.33+.77*op);
                float3 lit=base*(ambient+float3(1.91,1.56,1.17)*sun);
                if(_SurveyMode<.5)lit+=glint*(.014+.065*info.b);

                if(_SurveyMode>1.5)
                {
                    float contour=abs(frac(p.y/10+.5)-.5);
                    float interval=max(.006,fwidth(p.y)/10);
                    float isoline=(1-smoothstep(.0,interval,contour))*(1-smoothstep(.12,.5,interval));
                    lit=lerp(lit,float3(.14,.095,.055),isoline*.7);
                    lit=lerp(lit,float3(.04,.48,.48),smoothstep(.95,.99,info.r)*.69);
                }
                return float4(air(lit,p),1);
            }
            ENDHLSL
        }
    }
}
