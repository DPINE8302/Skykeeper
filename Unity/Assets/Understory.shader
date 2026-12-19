Shader "Skykeeper/Understory"
{
    Properties
    {
        _Bark("Bark",2D)="white"{}
        _Twig("Needles",2D)="white"{}
        _Cut("Opacity",2D)="white"{}
        _Land("Light",2D)="white"{}
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="AlphaTest" "RenderType"="TransparentCutout" }
        Pass
        {
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Valley.hlsl"
            TEXTURE2D(_Bark);SAMPLER(sampler_Bark);
            TEXTURE2D(_Twig);TEXTURE2D(_Cut);
            TEXTURE2D(_Land);SAMPLER(sampler_Land);
            TEXTURE2D(_CanopyLight);SAMPLER(sampler_CanopyLight);
            struct Input {float3 p:POSITION;float4 c:COLOR;float2 uv:TEXCOORD0;};
            struct V {float4 clipPos:SV_POSITION;float3 p:TEXCOORD0;float4 c:TEXCOORD1;float2 uv:TEXCOORD2;};
            V vert(Input i)
            {
                V o; o.p=TransformObjectToWorld(i.p);o.c=i.c;o.uv=i.uv;
                if(i.c.a<.5)
                {
                    float wave=sin(.57*o.p.x+.31*o.p.z+1.73*_Time.y);
                    o.p.x+=wave*i.uv.y*.026;
                    o.p.y-=i.uv.y*.6*smoothstep(34,79,length(o.p-_WorldSpaceCameraPos));
                }
                o.clipPos=TransformWorldToHClip(o.p);
                return o;
            }
            float4 frag(V i):SV_Target
            {
                float2 q=i.p.xz/float2(8192,4608)+.5;
                float shade=SAMPLE_TEXTURE2D(_Land,sampler_Land,q).a;
                float forest=SAMPLE_TEXTURE2D(_CanopyLight,sampler_CanopyLight,q).r;
                float3 n=normalize(cross(ddy(i.p),ddx(i.p)));
                n*=sign(n.y);
                float3 col=i.c.rgb;
                if(i.c.a>1.5)clip(93-length(i.p-_WorldSpaceCameraPos));
                if(i.c.a>2.5)
                {
                    clip(SAMPLE_TEXTURE2D(_Cut,sampler_Bark,i.uv).r-.19);
                    col*=SAMPLE_TEXTURE2D(_Twig,sampler_Bark,i.uv).rgb*1.67;
                }
                else if(i.c.a>1.5)col*=SAMPLE_TEXTURE2D(_Bark,sampler_Bark,i.uv).rgb*2;
                else if(i.c.a<.5)col*=.15+1.4*i.uv.y;
                float facing=i.c.a<.5?.32+.41*abs(dot(n,SunDir)):saturate(dot(n,SunDir));
                float light=shade*(i.c.a>1.5?1:forest);
                col*=float3(.15,.214,.31)+float3(1.6,1.31,.88)*light*facing;
                return float4(air(col,i.p),1);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="ShadowCaster" }
            ZWrite On
            ColorMask 0
            Cull Off
            HLSLPROGRAM
            #pragma vertex project
            #pragma fragment shade
            #include "Valley.hlsl"
            TEXTURE2D(_Cut); SAMPLER(sampler_Cut);
            struct Input {float3 p:POSITION;float4 c:COLOR;float2 uv:TEXCOORD0;};
            struct V {float4 clipPos:SV_POSITION;float2 uv:TEXCOORD0;float kind:TEXCOORD1;};
            V project(Input i)
            {
                V o;float3 p=TransformObjectToWorld(i.p);
                o.clipPos=TransformWorldToHClip(p-SunDir*.08);o.uv=i.uv;o.kind=i.c.a;
                return o;
            }
            half4 shade(V i):SV_Target
            {
                clip(i.kind-1.5);
                if(i.kind>2.5)clip(SAMPLE_TEXTURE2D(_Cut,sampler_Cut,i.uv).r-.22);
                return 0;
            }
            ENDHLSL
        }
    }
}
