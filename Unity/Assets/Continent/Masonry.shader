Shader "Skykeeper/Worn masonry" {
    Properties {
        _Pigment("Glazes",2DArray)=""{}
        _Minerals("Normal and response",2DArray)=""{}
    }
    SubShader {
        Tags {"RenderPipeline"="UniversalPipeline" "Queue"="Geometry"}
        Pass {
            Tags {"LightMode"="UniversalForward"}
            Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex shape
            #pragma fragment cover
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "Mineral.hlsl"
            ENDHLSL
        }
        Pass {
            Tags {"LightMode"="ShadowCaster"}
            Cull Off ZWrite On ColorMask 0
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex caster
            #pragma fragment depth
            #pragma multi_compile_instancing
            #include "Mineral.hlsl"
            float3 _LightDirection;
            float4 caster(Corner i):SV_POSITION {
                SurfacePoint p=shape(i);
                return TransformWorldToHClip(ApplyShadowBias(p.p,p.n,_LightDirection));
            }
            half4 depth():SV_Target {return 0;}
            ENDHLSL
        }
    }
}
