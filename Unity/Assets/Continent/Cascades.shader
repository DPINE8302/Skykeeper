Shader "Skykeeper/Falling spring"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+5" }
        Pass
        {
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "../Valley.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct V { float4 clip:SV_POSITION;float3 p:TEXCOORD0;float3 n:TEXCOORD1;float4 uv:TEXCOORD2; };
            V vert(float4 p:POSITION,float3 n:NORMAL,float4 uv:TEXCOORD0)
            {
                V o;o.p=TransformObjectToWorld(p.xyz);
                float t=uv.y-_Time.y*1.8;
                o.p+=n*(.048*sin(1.84*uv.x+.49*t)+.028*sin(3.28*t-1.45*uv.x))*(1+uv.w);
                o.clip=TransformWorldToHClip(o.p);
                o.n=TransformObjectToWorldNormal(n);o.uv=uv;return o;
            }
            half4 frag(V i):SV_Target
            {
                float t=_Time.y;
                float3 V=normalize(_WorldSpaceCameraPos-i.p);
                float fall=smoothstep(.04,.39,1-i.n.y);
                float2 cell=i.uv.xy;
                float2 st=float2(cell.x,(cell.y-2.13*t)*.39);
                float a=field(st*1.8+t*.27),b=field(st*float2(3,4)+a*2);
                float2 v=float2(a-.5,b-.5);
                float3 n=normalize(i.n+float3(v.x,0,v.y)*.3);
                float3 r=reflect(-V,n);
                float fresnel=.085+.91*pow(1-abs(dot(n,V)),4);
                float shadow=MainLightRealtimeShadow(TransformWorldToShadowCoord(i.p));
                float curl=fbm(st+v*.96);
                float filaments=field(float2(4.4*cell.x+.5*curl,(cell.y-8*t)*.36));
                float warmth=smoothstep(.33,.89,i.uv.z+.1*curl);
                float3 body=lerp(float3(.008,.153,.206),float3(.036,.51,.477),warmth);
                body*=.45+.78*shadow+.25*curl;
                float3 color=lerp(body,skyColor(r),fresnel*.81);
                float lip=smoothstep(.56,.88,i.uv.z+.1*curl);
                float white=smoothstep(.56,.81,curl*.62+.28*filaments+.17*b+.19*lip);
                white=max(white,i.uv.w*smoothstep(.21,.77,curl*.49+.68*filaments+.19*fall));
                color=lerp(color,float3(.09,.44,.57),fall*.64);
                color=lerp(color,float3(.8,.94,.99)*(.55+.61*shadow),saturate(white+.28*fall));
                color+=float3(1,.91,.71)*shadow*pow(saturate(dot(r,SunDir)),380)*3.0;
                return half4(air(color,i.p),1);
            }
            ENDHLSL
        }
    }
}
