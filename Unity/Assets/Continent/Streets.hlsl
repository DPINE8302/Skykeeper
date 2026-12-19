TEXTURE2D(_RoadWidths);SAMPLER(sampler_RoadWidths);
float3 paving(float3 base,float3 p,inout float3 n,float grade){
    float2 q=p.xz;
    float stencil=SAMPLE_TEXTURE2D(_RoadWidths,sampler_RoadWidths,q/float2(8192,4608)+.5).r;
    float nearRange=1-smoothstep(50,196,length(p-_WorldSpaceCameraPos));
    float dust=field(q*1.99)*.52+field(q*4.29)*.3+.18*field(q*9.2);
    float coverage=smoothstep(.21,.81,stencil+(dust-.56)*.46);
    coverage*=smoothstep(.71,.93,grade);
    float3 result=base;
    if(stencil>.06){
        float capital=smoothstep(489,560,p.y)*smoothstep(273,510,p.z)*smoothstep(374,651,p.x);
        float2 uv=lerp(float2(.79*q.x-.61*q.y,.61*q.x+.79*q.y),float2(.93*q.x+.36*q.y,.93*q.y-.36*q.x),capital);
        uv*=lerp(float2(1.36,2.33),float2(.78,1.26),capital);
        uv+=float2(field(uv*1.34),field(uv*1.06+5))*.135*(1-.83*capital);
        uv.x+=floor(uv.y)*.5;
        float2 local=frac(uv)-.5;
        float2 edge=.5-abs(local);
        float bevel=min(edge.x,edge.y)-.034*abs(local.x*local.y*4);
        float stone=hash21(floor(uv)), fleck=field(q*54);
        float3 blocks=lerp(float3(.43,.32,.196),float3(.81,.709,.524),stone*.82+.12);
        blocks=lerp(blocks,float3(.81,.741,.591),capital*.54);
        blocks*=.68+.28*dust+.18*fleck+.12*field(q*.41);
        float joint=smoothstep(.002,.041,bevel);
        float3 mortar=lerp(float3(.146,.122,.081),float3(.37,.33,.26),capital);
        blocks=lerp(blocks,lerp(mortar,blocks,joint),nearRange);
        float3 gravel=float3(.48,.342,.195)*(.53+.55*dust+.19*fleck);
        float pave=smoothstep(.46,.89,stencil+(.12*dust)-.06);
        result=lerp(result,lerp(gravel,blocks,pave),coverage);
        float2 b=sign(local)*step(edge,edge.yx);
        n=normalize(n+float3(b.x,0,b.y)*nearRange*.47*(1-smoothstep(.014,.064,bevel))*coverage*pave);
    }
    return result;
}
