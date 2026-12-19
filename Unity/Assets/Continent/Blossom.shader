Shader "Skykeeper/First Light flora" {
    SubShader {
        Tags {"RenderPipeline"="UniversalPipeline" "Queue"="Geometry" "RenderType"="Opaque"}
        Cull Off
        HLSLINCLUDE
        #include "../Valley.hlsl"
        #include "Daylight.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        TEXTURE2D_ARRAY(_Herbarium);SAMPLER(sampler_Herbarium);
        struct Bud {
            float4 p:POSITION;
            float4 n:NORMAL;
            half4 pigment:COLOR;
            float2 uv:TEXCOORD0;
            float4 wind:TEXCOORD1;
            UNITY_VERTEX_INPUT_INSTANCE_ID
        };
        struct Leaf {
            float4 clip:SV_POSITION;
            float3 p:TEXCOORD0;
            half3 n:TEXCOORD1;
            float2 uv:TEXCOORD2;
            half4 leaf:TEXCOORD3;
            nointerpolation uint slice:TEXCOORD4;
        };
        Leaf openLeaf(Bud v){
            UNITY_SETUP_INSTANCE_ID(v);
            Leaf a;
            a.p=TransformObjectToWorld(v.p.xyz);
            float3 root=GetObjectToWorldMatrix()._m03_m13_m23;
            float h=max(0,a.p.y-root.y);
            // Wind passes across neighbouring plants. The three vertex weights
            // from the original FBX pin roots and delay the outermost petals.
            float clock=dot(a.p.xz,float2(.453,.303))-_Time.y*1.91;
            float sway=.69*sin(clock)+.31*sin(clock*.718+v.wind.z*2.3);
            float tips=sin(clock*2.417+v.wind.z*6.28318);
            float bend=(.033+.009*min(h,9))*v.wind.x*sway+.013*v.wind.y*tips;
            a.p+=float3(bend,-abs(bend)*.154,bend*.427);
            a.n=normalize(TransformObjectToWorldNormal(v.n.xyz)-float3(bend,.0,bend*.48));
            a.uv=v.uv;
            a.slice=uint(round(v.wind.w*255));
            float radial=frac(dot(root.xz,float2(.023781,.06117)));
            a.leaf=half4(v.wind.x,v.wind.y,radial,saturate(h*.86));
            a.clip=TransformWorldToHClip(a.p);
            return a;
        }
        ENDHLSL
        Pass {
            Tags {"LightMode"="UniversalForward"}
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex openLeaf
            #pragma fragment petal
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            half4 petal(Leaf i,FRONT_FACE_TYPE side:FRONT_FACE_SEMANTIC):SV_Target{
                float3 n=normalize(i.n);
                float3 view=normalize(_WorldSpaceCameraPos-i.p);
                if(dot(view,n)<0)n=-n;
                float3 dye=SAMPLE_TEXTURE2D_ARRAY(_Herbarium,sampler_Herbarium,i.uv,i.slice).rgb;
                float green=smoothstep(.04,.29,dye.g-max(dye.r,dye.b)+.084);
                float openness=saturate(i.leaf.x*.58+i.leaf.y*.36+i.leaf.w*.66);
                // Keep cool open shadows under the petals and turn young, high
                // leaves slightly into the sun. Atlas colour remains dominant.
                dye*=lerp(float3(.908,.937,.992),float3(1.095,1.055,.942),i.leaf.z);
                dye*=lerp(.72,1.03,openness);
                float3 normal=normalize(n+float3(.0,.245*green,.0));
                float sun=dot(normal,SunDir);
                float3 airlight=lerp(float3(.29,.407,.628),float3(.731,.809,.91),_CloudCover);
                Irradiance field=incident(i.p,normal,airlight);
                float shadow=MainLightRealtimeShadow(TransformWorldToShadowCoord(i.p+normal*.006));
                shadow*=inSun(i.p,SAMPLE_TEXTURE2D_LOD(_DivideLight,sampler_DivideLight,divideUV(i.p),0));
                float3 sky=field.indirect*(.82+.18*normal.y)*(.742+.258*openness);
                float3 rim=pow(saturate(dot(-view,SunDir)),4)*float3(.84,.757,.294)*saturate(-sun+.184);
                float3 key=lerp(float3(1.43,1.24,.981),float3(2.075,1.033,.457),_Eventide);
                float3 diffuse=key*(.119+.77*saturate(sun)+.224*saturate(-sun))+rim;
                float3 lit=dye*(sky+field.lamps+diffuse*shadow*(1-.98*_CloudCover));
                float shine=pow(saturate(dot(normal,normalize(SunDir+view))),32);
                lit+=.042*key*shine*shadow*openness;
                float peak=max(lit.r,max(lit.g,lit.b));
                lit*=min(1.,(.73+.27*(1-exp(-max(0,peak-.73)/.27)))/max(.001,peak));
                if(_Inspection==1)return float4(dye,1);
                if(_Inspection==2)return float4(SRGBToLinear(.5+.5*n),1);
                if(_Inspection==3)return float4(.67,0,openness,1);
                return half4(air(lit,i.p),1);
            }
            ENDHLSL
        }
        Pass {
            Tags {"LightMode"="ShadowCaster"}
            ZWrite On ColorMask 0
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex silhouette
            #pragma fragment opaque
            #pragma multi_compile_instancing
            float3 _LightDirection;
            float4 silhouette(Bud v):SV_POSITION{
                Leaf a=openLeaf(v);
                return TransformWorldToHClip(ApplyShadowBias(a.p,a.n,_LightDirection));
            }
            half4 opaque():SV_Target{return 0;}
            ENDHLSL
        }
    }
}
