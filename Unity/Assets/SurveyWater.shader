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
                float3 bed=lerp(float3(.11,.31,.206),float3(.005,.166,.176),smoothstep(.0,5,i.depth+current*2.4));
                bed=lerp(float3(.21,.24,.125),bed,smoothstep(0,1.42,i.depth+wave.x*.47));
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
                float foam=max(white,smoothstep(.42,.88,current+wave.y+.19)*splash);
                float3 color=lerp(lerp(lake,veil,drop*(1-fast)),float3(.65,.8,.87),foam);
                float plan=smoothstep(1200,3400,_WorldSpaceCameraPos.y);
                float glacial=smoothstep(567,865,p.y);
                float rapids=smoothstep(.001,.04,fall);
                float shoal=1-smoothstep(0,10,i.depth+4*(current-.5));
                float3 deep=lerp(float3(.005,.067,.208),float3(.009,.384,.403),shoal);
                float wind=fbm(uv*float2(.009,.048)+.68*current);
                deep*=.73+.57*wind;
                float glints=smoothstep(.68,.84,wind+.2*(current-.51));
                deep+=float3(.31,.39,.36)*glints;
                deep+=.12*(1-smoothstep(.2,1.6,i.depth))*float3(.63,1,.86);
                deep=lerp(deep,float3(.21,.665,.87),glacial*.77+rapids*.19);
                color=lerp(color,deep*(.51+.65*light)+foam*.56,plan*.82);
                return half4(air(color,p),1);
            }
            ENDHLSL
        }
    }
}
