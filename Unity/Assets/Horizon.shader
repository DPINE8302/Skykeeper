Shader "Skykeeper/Horizon"
{
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Valley.hlsl"
            struct V {float4 clipPos:SV_POSITION; float3 dir:TEXCOORD0;};
            V vert(float4 pos:POSITION)
            {
                V o; o.clipPos=TransformObjectToHClip(pos.xyz);o.dir=pos.xyz;return o;
            }
            float4 frag(V i):SV_Target
            {
                float3 d=normalize(i.dir);
                float3 sky=skyColor(d);
                // Project an upper cirrus sheet and cloud sea on opposite hemispheres.
                float under=step(d.y,0);
                float h=under>0 ? max(100,_WorldSpaceCameraPos.y+150) : 2900;
                float2 uv=(_WorldSpaceCameraPos.xz+d.xz*h/max(.035,abs(d.y)))/1300;
                float mass=fbm(uv);
                float swirls=fbm(uv*4.8+mass*2.8);
                float density=mass*.7+swirls*.3;
                float light=saturate(.5+3*(density-fbm(uv+SunDir.xz*.21)));
                float3 cloud=lerp(float3(.38,.51,.71),float3(1.05,.975,.87),light);
                float opacity=lerp(smoothstep(.52,.68,density),smoothstep(.22,.55,density),under);
                if(under>0) sky=lerp(sky,float3(.24,.49,.78),smoothstep(0,.45,-d.y));
                return float4(lerp(sky,cloud,opacity*smoothstep(.015,.19,abs(d.y))),1);
            }
            ENDHLSL
        }
    }
}
