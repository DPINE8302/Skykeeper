Shader "Skykeeper/Cloud cutter"
{
    Properties {
        [PerRendererData] _SheetPressure("Sail pressure",Range(0,1)) = 0
    }
    SubShader {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Cull Off
        HLSLINCLUDE
        #include "../Valley.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        float _SheetPressure;
        struct Timber {
            float4 p : POSITION;
            float3 n : NORMAL;
            float4 tint : COLOR;
            float2 uv : TEXCOORD0;
            float4 coat : TEXCOORD1;
            UNITY_VERTEX_INPUT_INSTANCE_ID
        };
        struct Surface {
            float4 clip : SV_POSITION;
            float3 wp : TEXCOORD0;
            float3 n : TEXCOORD1;
            float3 local : TEXCOORD2;
            float2 uv : TEXCOORD3;
            half4 coat : TEXCOORD4;
            half4 tint : TEXCOORD5;
        };

        // The hems, blocks and battens have zero slack. Shadow and colour
        // passes share the deformation so moving shadows stay on their seams.
        float3 setSail(Timber i) {
            float3 p=i.p.xyz;
            float kind=round(i.coat.x*255);
            if(kind==248 || kind==249){
                float t=_Time.y;
                float wind=lerp(.4,1.15,_SheetPressure)+.48*_Squall;
                float wave=.036*sin(3.22*p.x-1.73*p.y+t*4.39)
                          +.013*sin(6.17*p.z+5.46*p.y-t*6.3);
                if(kind==249)p.z+=i.coat.y*(wind*wave-.158*(1-_SheetPressure));
                else p.y+=i.coat.y*(wind*wave-.071*(1-_SheetPressure));
            }
            return p;
        }
        Surface enter(Timber i) {
            UNITY_SETUP_INSTANCE_ID(i);
            Surface o;
            o.wp=TransformObjectToWorld(setSail(i));
            o.n=TransformObjectToWorldNormal(i.n);
            o.clip=TransformWorldToHClip(o.wp);
            o.local=i.p.xyz;
            o.uv=i.uv;
            o.coat=i.coat;
            o.tint=i.tint;
            return o;
        }
        ENDHLSL

        Pass {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex enter
            #pragma fragment finish
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT

            float lineAA(float distanceToLine,float radius,float pixel) {
                return 1-smoothstep(radius-pixel,radius+pixel,distanceToLine);
            }

            // Bump heights are in local metres. Limit steep gradients at a join
            // or a silhouette so a glint cannot turn a surface inside out.
            float3 relieved(float3 normal,float3 dx,float3 dy,float height) {
                float3 a=cross(dy,normal), b=cross(normal,dx);
                float det=dot(dx,a);
                float3 gradient=sign(det)*(ddx(height)*a+ddy(height)*b);
                return normalize(normal-gradient/max(1e-9,max(abs(det),length(gradient)*3.25)));
            }

            float4 finish(Surface i) : SV_Target {
                float3 p=i.local;
                float3 n=normalize(i.n);
                float3 V=normalize(_WorldSpaceCameraPos-i.wp);
                float3 dx=ddx(i.wp), dy=ddy(i.wp);
                if(dot(n,V)<0)n=-n;
                float3 c=SRGBToLinear(i.tint.rgb);
                float ao=i.tint.a;
                float k=round(i.coat.x*255);
                float metal=i.coat.y, rough=i.coat.z, lamp=i.coat.w;
                float2 uv=i.uv;
                float2 uvStep=max(fwidth(uv),.00001);
                float3 localStep=fwidth(p);
                float pixel=max(.00006,max(localStep.x,max(localStep.y,localStep.z)));
                float nearDetail=1-smoothstep(.005,.029,pixel);
                float height=0;
                float transmission=0;
                float2 xy=p.xz+p.y*float2(.283,.761);
                float salt=field(xy*1.91)+field(xy*7.3)*.47-.735;

                if(k==249 || k==248) {
                    metal=0;
                    float mainSail=k==249 ? 1 : 0;
                    float2 cloth=lerp(p.xz,p.xy,mainSail);
                    float2 stepSize=lerp(localStep.xz,localStep.xy,mainSail);
                    float edge=lerp(min(uv.y,1-uv.y),min(1-abs(uv.x),min(uv.y,1-uv.y)*2.15),mainSail);
                    float border=lerp(.026,.046,mainSail);
                    float footprint=max(.0002,max(uvStep.x,uvStep.y));
                    float hem=lineAA(edge,border,footprint);
                    float braid=lineAA(abs(edge-border*1.56),.004,footprint);
                    float2 q=p.xy-float2(-.185,7.242);
                    q.x+=.046*q.y;
                    // Negative space divides the stamp. It remains smooth under
                    // magnification and the colour wears through at creases.
                    float sealDistance=max(length(q)-1.153,.104-abs(q.x));
                    float seal=mainSail*lineAA(sealDistance,0,pixel);
                    float stamp=saturate(.84*hem+.82*braid+seal);
                    float2 grain=cloth*float2(38,56);
                    float speck=field(grain)-.5;
                    float faded=saturate(stamp*(.93+.127*salt+.16*speck*nearDetail));
                    float weather=field(cloth*float2(1.31,3.91))-.5;
                    float rib=1-smoothstep(.012,.148,abs(frac(uv.x+.5)-.5));
                    c*=float3(.827,.786,.771)*(1+.134*weather-.153*rib*(1-mainSail));
                    c=lerp(c,float3(.574,.246,.024),faded);
                    // Cross-sewn gores, doubled cloth at the leech, a fine
                    // thread along each fold. Weave is faded by pixel footprint.
                    float course=lerp(uv.y*3,uv.x*5.5,mainSail);
                    float seam=lineAA(abs(frac(course+.5)-.5),.019,footprint*4);
                    float thread=lerp(cloth.x,cloth.y,mainSail)*37;
                    float stitch=seam*(.5+.5*cos(thread*6.283185))*(1-smoothstep(.006,.021,pixel));
                    float2 warp=cloth*615;
                    float2 crest=.5+.5*cos(warp*6.283185);
                    float parity=frac(dot(floor(warp+.5),float2(.5,.5)))*2;
                    float resolved=1-smoothstep(.23,.91,max(stepSize.x,stepSize.y)*615);
                    float weave=(lerp(crest.x,crest.y,parity)-.5)*resolved;
                    c*=1+.183*salt+.126*speck*nearDetail+.129*weave-.276*seam-.164*stitch;
                    rough=lerp(.769,.584,faded)+.078*weave;
                    height=.0019*seam+.00051*stitch+.00014*weave+.0006*nearDetail*speck;
                    transmission=.77*(1-.63*hem-.67*seal)*(1-.28*seam);
                }
                if(k==247 || k==250 || k==253) {
                    // The shipwright supplied grain along every individual
                    // board, mast and spindle. UVs do not swim as the ship turns.
                    float seed=dot(i.tint.rgb,float3(3.5,7.1,17.39));
                    float2 w=uv+float2(seed,seed*.117);
                    float endCut=k==247?1:0;
                    float warp=field(w*float2(1.17,5.46))-.5;
                    float bent=w.y+.009*warp+.004*sin(w.x*5.77+seed);
                    float growth=lerp(bent*93.4,length(uv+float2(.14,.084))*122,endCut);
                    float rings=sin(growth*6.283185+2.86*warp);
                    float resolved=1-smoothstep(.096,.7,uvStep.y*93);
                    float vessels=field(float2(w.x*8.71,bent*227))-.5;
                    float fibres=field(float2(w.x*2.56,bent*62.4))-.5;
                    float detail=resolved*(.32*rings+.86*vessels);
                    float weather=field(float2(w.x*.83,bent*18.4))-.5;
                    float grain=(.195*detail+.55*fibres*nearDetail+.353*weather+.204*warp);
                    float coat=k==253 ? 1 : 0;
                    c*=1+grain*(1-.36*coat)+.106*salt;
                    float worn=smoothstep(.398,.72,weather+.54*salt)*coat;
                    c=lerp(c,float3(.263,.124,.055),worn*.52);
                    rough+=.16*endCut+.076*weather+.091*grain-.137*_Squall;
                    height=(detail*.00029+.00119*fibres*nearDetail+.00113*weather)*(1-.23*coat);
                }
                if(k==252){
                    float twist=uv.x*24+uv.y*21;
                    float ridge=cos(twist*6.283185)*(1-smoothstep(.18,.74,dot(uvStep,float2(24,21))));
                    c*=.923+.228*ridge+.129*salt;
                    height=ridge*.0022;
                }
                if(k==251){
                    float grooves=field(uv*float2(13.1,257.3))-.5;
                    float tarnish=smoothstep(.08,.83,.681*salt+.72*(1-ao)+grooves*.34*nearDetail);
                    c=lerp(c,float3(.113,.118,.082),tarnish);
                    c*=1+.1*salt+.19*grooves*nearDetail;
                    rough+=.279*tarnish+.099*grooves*nearDetail;
                    height=grooves*.0001*nearDetail;
                }

                n=relieved(n,dx,dy,height);
                rough=clamp(rough,.194,.926);
                float shadow=MainLightRealtimeShadow(TransformWorldToShadowCoord(i.wp+n*.018));
                float nL=dot(n,SunDir);
                float nV=saturate(dot(n,V));
                float grazing=pow(1-nV,5);
                float3 direct=float3(1.72,1.43,1.08)*saturate(nL)*shadow;
                float3 ambient=lerp(float3(.421,.276,.181),float3(.367,.525,.761),saturate(.58+n.y*.59));
                float3 diffuse=c*(ambient*lerp(.214,1.05,ao)+direct)*(1-.943*metal);
                float3 H=normalize(SunDir+V);
                float nH=saturate(dot(n,H));
                float alpha=rough*rough, a2=alpha*alpha;
                float d=1+nH*nH*(a2-1);
                float lobe=a2/(3.14159265*d*d+.00017);
                float3 F=lerp(.038.xxx,c,metal);
                float3 r=reflect(-V,n);
                // Reflection above the coaming is blue and broad. Below it,
                // warm planks and a thin horizon appear on polished fittings.
                float3 sky=lerp(float3(.243,.117,.053),float3(.521,.726,1.01),smoothstep(-.14,.47,r.y));
                sky+=float3(1,.794,.513)*.59*exp(-abs(r.y)*13);
                sky+=float3(1,.759,.454)*pow(saturate(dot(r,SunDir)),35)*1.24;
                float3 specular=direct*F*lobe/(.62+2.76*nV);
                specular+=lerp(F,1,grazing)*sky*ao*(1-.65*rough);
                float3 lit=diffuse+specular;
                lit+=c*transmission*float3(1.21,.853,.517)*pow(saturate(-nL),1.17)*(.41+.59*shadow);
                lit+=transmission*.083*pow(1-nV,3)*float3(1,.86,.63);
                lit/=1+max(0,lit-.773)*.67;
                // Amber light is independent of the day/night colour grade.
                float lampFalloff=exp(-length(i.wp-_WorldSpaceCameraPos)*.0021);
                float2 pane=p.xy+float2(p.z*.79,0);
                float heat=.82+field(pane*4.38)*.21+.024*sin(_Time.y*2.5+p.z);
                // Blown glass darkens near the sill and at the first muntin.
                if(lamp>.49 && lamp<.73) {
                    float pool=1-smoothstep(.12,.747,abs(p.y-2.79));
                    heat*=.41+.45*pool+.164*field(pane*11);
                }
                float3 flame=lamp*heat*lerp(float3(1.131,.404,.064),float3(1.98,.783,.186),lamp);
                return float4(air(lit,i.wp)+flame*lampFalloff,1);
            }
            ENDHLSL
        }

        Pass {
            Tags { "LightMode"="ShadowCaster" }
            ZWrite On ColorMask 0
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex caster
            #pragma fragment shadowOnly
            #pragma multi_compile_instancing
            float3 _LightDirection;
            float4 caster(Timber i) : SV_POSITION {
                UNITY_SETUP_INSTANCE_ID(i);
                float3 p=TransformObjectToWorld(setSail(i));
                float3 n=TransformObjectToWorldNormal(i.n);
                return TransformWorldToHClip(ApplyShadowBias(p,n,_LightDirection));
            }
            half4 shadowOnly() : SV_Target { return 0; }
            ENDHLSL
        }
    }
}
