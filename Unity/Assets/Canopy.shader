Shader "Skykeeper/Canopy"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        Pass
        {
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Valley.hlsl"
            struct Input {float3 pos:POSITION;float4 c:COLOR;float2 uv:TEXCOORD0;};
            struct V {float4 clipPos:SV_POSITION;float3 pos:TEXCOORD0;float3 tint:TEXCOORD1;float2 uv:TEXCOORD2;};
            V vert(Input i)
            {
                V o; o.pos=TransformObjectToWorld(i.pos);
                o.clipPos=TransformWorldToHClip(o.pos);
                o.uv=i.uv; o.tint=i.c.rgb;
                return o;
            }
            float4 frag(V i):SV_Target
            {
                clip(length(i.pos-_WorldSpaceCameraPos)-85);
                float u=abs(i.uv.x),v=i.uv.y;
                float seed=i.tint.z;
                float edge=field(i.uv*float2(14,46)+41*seed);
                float fleck=field(i.uv*float2(42,93)+27*seed);
                float branch=frac((v+.19*u*u)*(10+6*seed)+edge*.4);
                float w=pow(saturate(1-v),.72)*(.84+.17*seed)*smoothstep(.12,.29,v);
                // Off-axis boughs break up the crowns on the distant bank.
                float clump=field(i.uv*float2(3.5,7.2)+19*seed);
                float top=(v-.61-.08*seed-.12*(clump-.5))*(2.51+.53*seed);
                float crown=(.66+.23*seed+.47*(clump-.5))*sqrt(saturate(1-top*top));
                w=lerp(w,crown,i.tint.y);
                float width=w*(.65+.37*branch+.34*(edge-.5)+.29*(fleck-.5));
                float trunk=.054*(1-v);
                clip(max(width,trunk)-u);
                float light=(.49+.51*v)*(.61+.6*edge+.4*branch+.46*fleck);
                float3 pine=lerp(float3(.014,.049,.019),lerp(float3(.023,.076,.027),float3(.12,.166,.027),clump*clump+.21*seed),i.tint.y);
                float3 c=lerp(float3(.066,.036,.021),pine,step(trunk,width))*light*i.tint.x;
                return float4(air(c,i.pos),1);
            }
            ENDHLSL
        }
    }
}
