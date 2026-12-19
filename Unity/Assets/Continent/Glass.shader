Shader "Skykeeper/Cobalt glazing" {
    Properties {
        _Pigment("Glass",2DArray)=""{}
        _Minerals("Refraction",2DArray)=""{}
    }
    SubShader {
        Tags {"RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent"}
        Pass {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex shape
            #pragma fragment cover
            #define GLAZED
            #include "Mineral.hlsl"
            ENDHLSL
        }
    }
}
