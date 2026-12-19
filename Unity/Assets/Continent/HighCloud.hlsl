#ifndef SKYKEEPER_HIGH_CLOUD
#define SKYKEEPER_HIGH_CLOUD

// Billows grow above a common lifting level. The stratum is anchored in
// world space. At grazing angles stop in haze before reaching the far side.
float stack(float3 p)
{
    float3 q=p*float3(.00131,.000978,.00134);
    q.x+=_Time.y*.0027;
    q.z+=q.y*.19;
    float w=.57*noise3(q)+.28*noise3(q.yzx*2.23+19)+.15*noise3(q.zxy*4.92);
    float core=.11+smoothstep(.41,.68,noise3(q*.43+21.8))*.22;
    float h=saturate((p.y-1575)/1490);
    float shaping=smoothstep(.003,.24,h)*(1-smoothstep(.35,1,h));
    float f=shaping*(.279+core)-w;
    return f+.12*_Squall;
}
float3 cumulus(float3 d,float3 sky,float2 pixel)
{
    if(d.y<.012 || _WorldSpaceCameraPos.y>3060)return sky;
    float3 eye=_WorldSpaceCameraPos;
    float start=max(10,(1575-eye.y)/d.y);
    float stop=min(17900,(3065-eye.y)/d.y);
    if(stop<=start)return sky;
    float stepLength=(stop-start)/38;
    float dist=start+stepLength*(.405+.19*hash21(pixel));
    float T=1;
    float3 result=0;
    float sun=saturate(dot(SunDir,d));
    float glow=.53*pow(sun,7)+.84*pow(sun,36);
    float3 snow=lerp(float3(1.025,.981,.938),float3(1.32,.612,.27),_Eventide);
    float3 shade=lerp(float3(.268,.385,.611),float3(.293,.174,.306),_Eventide);
    float3 skyLight=lerp(float3(.225,.313,.544),float3(.296,.114,.179),_Eventide);
    [loop]for(int k=0;k<38;k++){
        float3 p=eye+d*dist;
        float coarse=stack(p);
        if(coarse>-.057){
            float3 q=p/96;
            q.x+=.023*_Time.y;
            float detail=.085*(noise3(q)-.5)+.045*(noise3(q.zxy*2.4)-.5)+.026*(noise3(q*5.4)-.5);
            float a=saturate((coarse+detail)*7.4);
            if(a>.001){
                float h=saturate((p.y-1640)/1150);
                float g=stack(p+SunDir*97);
                float blocked=saturate(3.4*g+.91*stack(p+SunDir*334));
                float lit=saturate(.54+2.9*(coarse-g)+.56*h-.69*blocked);
                float edge=pow(saturate(1-a),2)*(1-blocked);
                float3 c=lerp(shade,snow,lit);
                c+=skyLight*(h*.23+.37*edge)+snow*((1-blocked)*glow+.129*edge);
                c=lerp(c,sky,.67*smoothstep(5700,17400,dist));
                c*=lerp(1,float3(.074,.104,.189),max(_Moonlight,_Squall));
                float opacity=1-exp(-a*stepLength*.014);
                result+=T*c*opacity;
                T*=1-opacity;
                if(T<.014)break;
            }
        }
        dist+=stepLength;
    }
    float show=smoothstep(.04,.14,d.y)*(1-.83*_Moonlight);
    return lerp(sky,sky*T+result,show);
}
#endif
