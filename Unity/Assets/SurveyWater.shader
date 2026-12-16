Shader "Skykeeper/Survey Water"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            struct Input { float3 positionOS : POSITION; float3 normalOS : NORMAL; };
            struct Varyings { float4 positionCS : SV_POSITION; float3 world : TEXCOORD0; float3 normal : TEXCOORD1; };
            Varyings Vert(Input v)
            {
                Varyings o;
                o.world = TransformObjectToWorld(v.positionOS);
                o.positionCS = TransformWorldToHClip(o.world);
                o.normal = TransformObjectToWorldNormal(v.normalOS);
                return o;
            }
            float Hash(float2 p)
            {
                float3 q = frac(p.xyx * float3(.1031,.1030,.0973));
                q += dot(q, q.yzx + 33.33);
                return frac((q.x+q.y)*q.z);
            }
            float Noise(float2 p)
            {
                float2 i = floor(p), f = frac(p);
                f = f*f*(3-2*f);
                return lerp(lerp(Hash(i),Hash(i+float2(1,0)),f.x),
                            lerp(Hash(i+float2(0,1)),Hash(i+1),f.x),f.y);
            }
            half4 Frag(Varyings i) : SV_Target
            {
                float3 p = i.world;
                float slope = 1-saturate(normalize(i.normal).y);
                float drop = smoothstep(.14,.76,slope);
                float t = _Time.y;
                float2 uv = p.xz;
                float3 deep = float3(.009,.128,.175);
                float3 shallow = float3(.046,.385,.396);
                float current = .7*Noise(uv*.008 + t*.004)+.3*Noise(uv*.025 + t*.012);
                float detail = 1-smoothstep(250,1800,distance(p,_WorldSpaceCameraPos));
                float wave = lerp(.5,Noise(uv*float2(.32,.84)+float2(t*.16,t*.21)),detail);
                float3 lake = lerp(deep, shallow, current*.62 + wave*.17);
                float2 thread = float2(p.x*.75+p.z*.09,(p.y+22*t)*.043);
                float foam = .58*Noise(thread)+.42*Noise(thread*2.4);
                float3 cascade = lerp(float3(.16,.49,.59),float3(.95,1,1),smoothstep(.15,.8,foam));
                float splash = (1-smoothstep(6,36,length(uv-float2(1429,-209))))*smoothstep(.2,.82,wave);
                float3 color = lerp(lake,cascade,drop);
                color = lerp(color,float3(.79,.96,1),saturate(splash+.36*smoothstep(.83,1,wave)));
                return half4(color,1);
            }
            ENDHLSL
        }
    }
}
