Shader "Skykeeper/Horizon"
{
    Properties { _CloudNoise("Volume",3D)="white"{} }
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma target 4.0
            #pragma vertex vert
            #pragma fragment frag
            #include "Valley.hlsl"
            TEXTURE3D(_CloudNoise); SAMPLER(sampler_CloudNoise);
            struct V {float4 clipPos:SV_POSITION; float3 dir:TEXCOORD0;};
            V vert(float4 pos:POSITION)
            {
                V o; o.clipPos=TransformObjectToHClip(pos.xyz);o.dir=pos.xyz;return o;
            }
            float noise3(float3 q)
            {
                return SAMPLE_TEXTURE3D_LOD(_CloudNoise,sampler_CloudNoise,q/64,0).r;
            }
            #include "Continent/HighCloud.hlsl"
            float bank(float3 p)
            {
                float3 q=p/545;
                q.zx+=.29*q.xy;
                float body=.51*noise3(q)+.28*noise3(q.zxy*2.43)+.14*noise3(q.yzx*5.82)+.07*noise3(q*12.3);
                return .482-p.y/990-body;
            }
            float3 sea(float3 d)
            {
                // March from the upper wisps down to the opaque cloud deck.
                // Re-sample toward the afternoon sun for shaded valleys.
                float3 eye=_WorldSpaceCameraPos;
                float drop=max(.055,-d.y);
                float start=max(0,(eye.y-372)/drop);
                float stride=22/drop;
                float3 p=eye+d*(start+stride*.43);
                float3 result=0;
                float transmission=1;
                [loop]for(int k=0;k<34;k++)
                {
                    float depth=bank(p);
                    if(depth>0)
                    {
                        float facing=saturate(.17+4.5*(depth-bank(p+SunDir*129)));
                        float light=facing*.69+.31*saturate(.5+p.y/379);
                        float3 col=lerp(float3(.057,.128,.289),float3(1.14,.858,.689),smoothstep(.08,.91,light));
                        col+=float3(.058,.089,.155)*saturate(1-3*depth);
                        float a=1-exp(-depth*stride*.058);
                        float deck=.68+.32*smoothstep(-.25,.04,p.y/800);
                        result+=transmission*col*a*deck;
                        transmission*=1-a;
                        if(transmission<.018)break;
                    }
                    p+=d*stride;
                }
                float altitude=smoothstep(1600,5000,eye.y);
                float cool=smoothstep(.44,.79,fbm((eye.xz+d.xz*eye.y/drop)/2540));
                float3 lower=result+transmission*float3(.147,.253,.47);
                return lerp(lower,lower*float3(.34,.60,.97),altitude*(.41+.47*cool));
            }
            float4 frag(V i):SV_Target
            {
                float3 d=normalize(i.dir);
                float3 sky=skyColor(d)*lerp(1,float3(.15,.185,.292),_Squall);
                if(d.y<-.012)
                    return float4(lerp(sky,sea(d)*lerp(1,float3(.11,.16,.35),max(_Moonlight,_Squall)),smoothstep(.015,.153,-d.y)),1);
                if(_Voyage>.5)return float4(cumulus(d,sky,i.clipPos.xy),1);
                float2 uv=(_WorldSpaceCameraPos.xz+d.xz*2900/max(.035,d.y))/2450;
                uv+=_Time.y*float2(.0021,-.0012);uv+=fbm(uv*.66+51)*.67;
                float mass=fbm(uv);
                float swirls=fbm(uv*5.35+mass*2.8);
                float density=mass*.64+swirls*.36;
                float light=saturate(.5+3*(density-fbm(uv+SunDir.xz*.21)));
                float3 cloud=lerp(float3(.315,.448,.69),float3(1.14,.978,.902),light);
                cloud*=lerp(1,float3(.081,.124,.245),max(_Moonlight,_Squall));
                float opacity=smoothstep(.496,.627,density)* (1-.66*_Moonlight);
                return float4(lerp(sky,cloud,opacity*smoothstep(.015,.19,d.y)),1);
            }
            ENDHLSL
        }
    }
}
