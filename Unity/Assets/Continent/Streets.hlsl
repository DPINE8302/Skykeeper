#ifndef SKYKEEPER_STREETS
#define SKYKEEPER_STREETS
// A compacted earth underbed, including beneath the modelled stones and
// wheel tracks. The routes share exposure with the slope at either edge.
TEXTURE2D(_RoadWidths);SAMPLER(sampler_RoadWidths);
TEXTURE2D_ARRAY(_FirstColour); SAMPLER(sampler_FirstColour);
TEXTURE2D_ARRAY(_FirstNormal); SAMPLER(sampler_FirstNormal);

float3 firstLightDye(float2 uv,int k){
    return SAMPLE_TEXTURE2D_ARRAY(_FirstColour,sampler_FirstColour,uv,k).rgb;
}
float2 firstLightBrush(float2 uv,int k){
    return SAMPLE_TEXTURE2D_ARRAY(_FirstNormal,sampler_FirstNormal,uv,k).xy*2-1;
}
float trackWeight(float2 q,float tilt,float variation){
    float trail=SAMPLE_TEXTURE2D(_RoadWidths,sampler_RoadWidths,q/float2(8192,4608)+.5).r;
    return smoothstep(.15,.67,trail+.23*(variation-.5))*smoothstep(.67,.927,tilt);
}
#endif
