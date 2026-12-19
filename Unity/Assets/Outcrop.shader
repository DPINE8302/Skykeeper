Shader "Skykeeper/Outcrop"
{
    Properties
    {
        _Rock("Stone",2D)="white"{}
        _Detail("Tangent normal",2D)="gray"{}
        _Catchment("Terrain",2D)="white"{}
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "Valley.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURE2D(_Rock); SAMPLER(sampler_Rock);
            TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
            TEXTURE2D(_Catchment); SAMPLER(sampler_Catchment);
            struct Input {float3 pos:POSITION; float3 n:NORMAL; float4 t:TANGENT; float2 uv:TEXCOORD0;};
            struct V {float4 clipPos:SV_POSITION;float3 p:TEXCOORD0;float3 n:TEXCOORD1;float4 t:TEXCOORD2;float2 uv:TEXCOORD3;};
            V vert(Input v)
            {
                V o;
                o.p=TransformObjectToWorld(v.pos);o.clipPos=TransformWorldToHClip(o.p);
                o.n=TransformObjectToWorldNormal(v.n);o.t=float4(TransformObjectToWorldDir(v.t.xyz),v.t.w);
                o.uv=v.uv;return o;
            }
            float4 frag(V i):SV_Target
            {
                float3 n=normalize(i.n),t=normalize(i.t.xyz);
                float3 detail=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,i.uv).xyz*2-1;
                float3 c=SAMPLE_TEXTURE2D(_Rock,sampler_Rock,i.uv).rgb;
                float luma=dot(c,float3(.25,.65,.10));
                c=lerp(c,luma*float3(1.16,1,.81),.53)*1.24;
                if(_SurveyMode>.5)c=float3(.53,.50,.46);
                else n=normalize(n*detail.z+t*detail.x+cross(n,t)*i.t.w*detail.y);
                float light=SAMPLE_TEXTURE2D(_Catchment,sampler_Catchment,i.p.xz/float2(8192,4608)+.5).a;
                float shadow=MainLightRealtimeShadow(TransformWorldToShadowCoord(i.p));
                float sun=saturate(dot(n,SunDir))*light*shadow;
                float3 lit=c*(float3(.185,.275,.453)*(.56+.44*n.y)+float3(1.67,1.306,.885)*sun);
                return float4(air(lit,i.p),1);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
    }
}
