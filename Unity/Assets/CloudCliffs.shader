Shader "Skykeeper/CloudCliffs"
{
    Properties
    {
        _Rock("Stone",2D)="white"{}
        _RockN("Normal",2D)="gray"{}
    }
    SubShader
    {
        Tags { "Queue"="Transparent-50" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Valley.hlsl"
            TEXTURE2D(_Rock); SAMPLER(sampler_Rock);
            TEXTURE2D(_RockN);
            struct Input {float3 pos:POSITION; float3 n:NORMAL; float4 color:COLOR;};
            struct V {float4 clipPos:SV_POSITION;float3 p:TEXCOORD0;float3 n:TEXCOORD1;float4 color:TEXCOORD2;};
            V vert(Input v)
            {
                V o;o.p=TransformObjectToWorld(v.pos);o.clipPos=TransformWorldToHClip(o.p);
                o.n=TransformObjectToWorldNormal(v.n);o.color=v.color;return o;
            }
            float4 frag(V i):SV_Target
            {
                float3 n=normalize(i.n);
                float3 q=i.p/106;
                float shade=fbm(float2(.003*i.p.x-.005*i.p.z,.018*i.p.y));
                q.y+=.96*shade+fbm(i.p.xz*.016)*.72;
                q.xz+=shade*.47;
                q.y+=.12*q.x-.08*q.z+i.color.x*.48;
                float w=abs(n.x)/max(.001,abs(n.x)+abs(n.z));
                float3 stone=lerp(SAMPLE_TEXTURE2D(_Rock,sampler_Rock,q.xy).rgb,
                    SAMPLE_TEXTURE2D(_Rock,sampler_Rock,q.zy).rgb,w);
                float2 nx=SAMPLE_TEXTURE2D(_RockN,sampler_Rock,q.zy).xy*2-1;
                float2 nz=SAMPLE_TEXTURE2D(_RockN,sampler_Rock,q.xy).xy*2-1;
                float3 base=dot(stone,float3(.28,.6,.12))*float3(1.65,1.5,1.27);
                base*=.45+i.color.y*.47+i.color.z*.6;
                if(_SurveyMode>.5)base=float3(.53,.5,.46);
                else n=normalize(n+lerp(float3(nz,0),float3(0,nx.y,nx.x),w));
                float horizon=saturate(1-i.color.w*.76);
                float3 lit=base*(float3(.17,.23,.35)+float3(1.73,1.31,.97)*saturate(dot(n,SunDir))*horizon);
                float bank=fbm(i.p.xz*.004);
                float fog=smoothstep(.36,.98,i.color.a+.33*(bank-.48)+.23*(shade-.5));
                float alpha=1-smoothstep(.53+.16*bank,.985,i.color.a);
                clip(alpha-.01);
                return float4(air(lerp(lit,float3(.52,.66,.81)+bank*.26,fog),i.p),alpha);
            }
            ENDHLSL
        }
    }
}
