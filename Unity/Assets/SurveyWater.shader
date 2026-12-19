Shader "Skykeeper/Survey Water"
{
    Properties
    {
        _Catchment("Light",2D)="white"{}
        _SurfaceHeight("Bank height",2D)="black"{}
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Valley.hlsl"
            #include "Continent/Lake.hlsl"
            TEXTURE2D(_Catchment); SAMPLER(sampler_Catchment);
            TEXTURE2D(_SurfaceHeight); SAMPLER(sampler_SurfaceHeight);
            // Estimate the reflected bank from this reach of the river.
            // Concentrate taps at the shore, where grazing views are sensitive.
            float bankHit(float3 p,float3 r)
            {
                float cover=0;
                float stepSize=4;
                [unroll] for(int k=0;k<12;k++)
                {
                    float3 q=p+r*stepSize;
                    float2 st=(q.xz/float2(4,2.25)+1024.5)/2049;
                    float y=SAMPLE_TEXTURE2D_LOD(_SurfaceHeight,sampler_SurfaceHeight,st,0).r*1600;
                    cover=max(cover,smoothstep(.04,.46+stepSize*.019,y-q.y));
                    stepSize*=1.426;
                }
                return cover;
            }
            struct Input { float3 pos:POSITION;float3 n:NORMAL;float2 depth:TEXCOORD0; };
            struct V { float4 clipPos:SV_POSITION;float3 p:TEXCOORD0;float3 n:TEXCOORD1;float depth:TEXCOORD2; };
            V vert(Input v)
            {
                V o; o.p=TransformObjectToWorld(v.pos);o.depth=v.depth.x;
                if(_Voyage>.5 && (abs(o.p.y-364)<.04 || abs(o.p.y-402)<.04))o.p.y+=swell(o.p.xz)*smoothstep(.04,1.5,o.depth);
                o.clipPos=TransformWorldToHClip(o.p);o.n=TransformObjectToWorldNormal(v.n);
                return o;
            }
            half4 frag(V i):SV_Target
            {
                float3 p=i.p;
                float2 uv=p.xz;
                float light=SAMPLE_TEXTURE2D(_Catchment,sampler_Catchment,uv/float2(8192,4608)+.5).a;
                float3 view=normalize(_WorldSpaceCameraPos-p);
                float t=_Time.y;
                float2 wave=float2(fbm(uv*float2(.19,.44)+t*.46),fbm(uv.yx*float2(.53,.18)-t*.34))-.51;
                wave*=1-smoothstep(320,1800,length(_WorldSpaceCameraPos-p));
                float3 n=normalize(i.n+float3(wave.x,0,wave.y)*.36);
                float3 r=reflect(-view,n);
                float fresnel=.027+.82*pow(1-saturate(dot(view,n)),5);
                float3 reflection=skyColor(r)*(.1+.73*light);
                if(view.y<.41 && _SurveyMode<.5)
                {
                    float reflected=bankHit(p,r)*(1-smoothstep(.25,.41,view.y));
                    float3 bank=lerp(float3(.016,.062,.053),float3(.11,.145,.075),
                        saturate(.19+wave.y*1.6+fbm(p.xz*.049)));
                    reflection=lerp(reflection,bank*(.59+.74*light),reflected*.89);
                }
                float current=fbm(uv*.037+t*.027);
                float clarity=smoothstep(.25,5.4,i.depth+.77*(current-.5));
                float3 bed=lerp(float3(.105,.334,.224),float3(.007,.085,.148),clarity);
                float2 downstream=i.n.xz/max(.04,length(i.n.xz));
                float2 flowUV=uv-downstream*sin(t*1.8)*min(.35,length(i.n.xz));
                float gravel=fbm(flowUV*.28+.49*wave);
                bed=lerp(bed,float3(.426,.31,.148)*(.47+.86*gravel),
                    (1-smoothstep(.04,1.58,i.depth+.5*(gravel-.5)))*.66);
                bed*=.9+.29*fbm(uv*.86+.32*wave);
                bed=lerp(float3(.21,.24,.125),bed,smoothstep(0,.74,i.depth+wave.x*.47));
                float3 lake=lerp(bed*(.44+.6*light)*(.67+current*.61),reflection,fresnel);
                lake+=float3(1,.92,.75)*light*pow(saturate(dot(SunDir,r)),230)*2;
                // Break the fast upper reach into shallow riffles and chutes.
                float fall=1-saturate(normalize(i.n).y);
                float drop=smoothstep(.015,.22,fall);
                float fast=drop*smoothstep(510,752,p.y);
                float turbulence=fbm(float2(.22*p.x,.094*p.z+.43*t)+wave*1.75);
                float white=fast*smoothstep(.32,.78,turbulence+current*.27+.13*wave.x);
                lake=lerp(lake,float3(.26,.46,.49)*(.49+.63*light),fast*.72);
                float2 streak=float2(p.x*.7,sqrt(max(0,438-p.y)/4.905)-t);
                if(p.x>1404 && p.x<1455 && p.z< -163 && p.z> -190 && p.y>166)discard;
                float3 veil=lerp(float3(.042,.086,.106),float3(.37,.48,.50),fbm(streak*2));
                float splash=1-smoothstep(10,44,length(uv-float2(1429,-216))+wave.x*24);
                float riffle=smoothstep(.0006,.009,fall)*(1-smoothstep(.92,2.4,i.depth));
                riffle*=smoothstep(.18,.58,i.depth)*smoothstep(.6,.82,turbulence+wave.x*.22);
                float broken=smoothstep(.01,.065,fall)*(1-smoothstep(1.7,5.8,i.depth));
                float crest=smoothstep(.54,.76,.53*turbulence+.47*gravel+.1*current);
                float foam=max(saturate(.66*riffle+white*(1-.66*riffle)+.62*broken*crest),smoothstep(.42,.88,current+wave.y+.19)*splash);
                float3 color=lerp(lerp(lake,veil,drop*(1-fast)),float3(.65,.8,.87),foam);
                // The shallow shelf of the tarn freezes first. Keep the
                // outlet open, with a ragged broken margin over the shoals.
                if(p.y>675)
                {
                    float tint=smoothstep(675,942,p.y);
                    float3 melt=lerp(float3(.143,.57,.655),float3(.012,.16,.35),smoothstep(.3,5.4,i.depth));
                    melt*=.63+.38*light+.24*(gravel-.45);
                    melt=lerp(melt,skyColor(r)*float3(.42,.64,.86),fresnel*.86);
                    color=lerp(color,melt,tint*.96*(1-.75*foam));
                    float2 oriented=float2(.86*uv.x-.51*uv.y,.51*uv.x+.86*uv.y);
                    float pack=fbm(oriented*float2(.089,.151));
                    float fissure=abs(frac(.137*oriented.y+pack*.63+.09*field(uv*.91))-.5);
                    float veins=1-smoothstep(.002,.029,fissure);
                    float rim=smoothstep(1006,1008,p.y)*smoothstep(1589,1621,p.z);
                    float cover=1-smoothstep(.61,.82,i.depth+2.73*(pack-.5)+veins*.35);
                    float3 ice=lerp(float3(.167,.399,.592),float3(.793,.87,.979),
                        saturate(.39+pack*.66-i.depth*.31-veins*.26));
                    color=lerp(color,ice*(.75+.23*light),cover*rim);
                }
                float plan=smoothstep(1200,3400,_WorldSpaceCameraPos.y);
                float glacial=smoothstep(567,865,p.y);
                float rapids=smoothstep(.001,.04,fall);
                float shoal=1-smoothstep(0,7.5,i.depth+2.1*(current-.5));
                float3 deep=lerp(float3(.005,.067,.208),float3(.022,.353,.384),shoal);
                float wind=fbm(uv*float2(.009,.048)+.68*current);
                deep*=.73+.57*wind;
                float glints=smoothstep(.68,.84,wind+.2*(current-.51));
                deep+=float3(.31,.39,.36)*glints;
                deep+=.12*(1-smoothstep(.2,1.6,i.depth))*float3(.63,1,.86);
                deep=lerp(deep,float3(.21,.665,.87),glacial*.77+rapids*.19);
                color=lerp(color,deep*(.51+.65*light)+foam*.56,plan*.82);
                color=air(color,p);
                if(_Voyage>.5 && _MirrorLevel>0 && abs(p.y-_MirrorLevel)<.19)
                    color=lakeImage(color,p,view,wave,i.clipPos.xy);
                return half4(color,1);
            }
            ENDHLSL
        }
    }
}
