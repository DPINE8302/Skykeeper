Shader "Skykeeper/Plume"
{
    Properties { _Catchment("Light",2D)="white"{} }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Valley.hlsl"
            TEXTURE2D(_Catchment); SAMPLER(sampler_Catchment);
            struct In { float3 p:POSITION;float2 uv:TEXCOORD0; };
            struct V {float4 clipPos:SV_POSITION;float3 p:TEXCOORD0;float2 uv:TEXCOORD1;float2 mist:TEXCOORD2;};
            V vert(In i)
            {
                V o; o.p=i.p; o.uv=i.uv;o.mist=0;
                float t=i.uv.y;
                o.p.x+=.21*t*sin(t*3-_Time.y*2.6+i.p.z*.1);
                if(i.uv.x>2)
                {
                    float seed=hash21(i.p.xz);
                    float age=frac(seed+_Time.y*.14);
                    float2 plane=i.uv-float2(4,0);
                    o.p=i.p+mul((float3x3)UNITY_MATRIX_I_V,float3(plane*(15+18*age),0));
                    o.p+=float3(-9,22,4)*age;
                    o.mist=float2(1,age);o.uv=plane;
                }
                o.clipPos=TransformWorldToHClip(o.p);return o;
            }
            half4 frag(V i):SV_Target
            {
                if(i.mist.x>.5)
                {
                    float envelope=pow(saturate(1-dot(i.uv,i.uv)),2);
                    float grain=fbm(i.p.xy*.084-i.mist.y*1.23);
                    float opacity=.22*envelope*sin(i.mist.y*3.14159)*grain;
                    return half4(.69,.81,.88,opacity*smoothstep(154,161,i.p.y));
                }
                float t=i.uv.y;
                float2 uv=float2(i.p.x*1.4+i.p.z*.34,(t-_Time.y)*3.6);
                float spray=fbm(uv);
                float a=(1-i.uv.x*i.uv.x)*smoothstep(.11,.74,spray)*(.97-.054*t);
                float light=SAMPLE_TEXTURE2D(_Catchment,sampler_Catchment,i.p.xz/float2(8192,4608)+.5).a;
                float3 color=lerp(float3(.41,.56,.65),float3(.95,.99,1),light*.54+spray*.52);
                return half4(air(color,i.p),a);
            }
            ENDHLSL
        }
    }
}
