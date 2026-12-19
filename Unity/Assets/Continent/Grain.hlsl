// Scan arrays are linear residuals around the artist's pigment. Separate
// tangent frames for every member keep grain attached when a shutter turns.
TEXTURE2D_ARRAY(_QuarryDye); SAMPLER(sampler_QuarryDye);
TEXTURE2D_ARRAY(_QuarryGrain); SAMPLER(sampler_QuarryGrain);
float3 surveyNormal(float3 g,float3 dx,float3 dy,float2 du,float2 dv,float2 slip){
    float determinant=du.x*dv.y-dv.x*du.y;
    float3 along=(dx*dv.y-dy*du.y)*sign(determinant);
    float3 across=(dy*du.x-dx*dv.x)*sign(determinant);
    along-=g*dot(g,along);
    along*=rsqrt(max(1e-20,dot(along,along)));
    float3 side=cross(g,along);
    side*=sign(dot(side,across));
    float z=sqrt(max(.09,1-dot(slip,slip)));
    return normalize(g*z+along*slip.x+side*slip.y);
}
int quarryLayer(int k){
    // wet, dressed, oak, broken, plaster, pine, iron, brass, clay, painted
    // wood, lime joints, gravel, soil, moss, bedrock, linen, bark, glaze.
    static const int layers[18]={0,1,2,3,4,5,6,7,8,2,9,10,11,12,13,14,15,8};
    return layers[clamp(244-k,0,17)];
}
void readQuarry(int k,float2 uv,float2 du,float2 dv,float range,
    inout float3 color,inout float2 bump,inout float metal,inout float rough,inout float ao){
    int i=quarryLayer(k);
    float4 paint=SAMPLE_TEXTURE2D_ARRAY_GRAD(_QuarryDye,sampler_QuarryDye,uv,i,du,dv);
    float4 relief=SAMPLE_TEXTURE2D_ARRAY_GRAD(_QuarryGrain,sampler_QuarryGrain,uv,i,du,dv);
    // The cut block and its edge silhouette carry the form. Quarry colour
    // never replaces the chosen stone pigment. The tool tooth in reflected
    // light is only perceptible right by the hand.
    float close=1-smoothstep(.18,2.45,range);
    bool timber=k==242||k==239||k==235||k==228;
    bool ground=k==232||k==233||k==231;
    bool metalwork=k==237||k==238;
    float gain=timber?.37:ground?.29:metalwork?.19:k==229?.32:0;
    color*=1+(paint.rgb-.5)*gain;
    if(metalwork)metal*=relief.b;
    else ao*=lerp(1,relief.b,.09*close);
    rough+=clamp(paint.a-.5,-.33,.33)*(timber?.53:.27);
    bump=(relief.xy*2-1)*((timber?.20:ground?.21:metalwork?.94:.074)*(.21+.79*close));
    if(k==244)rough*=.81;
    if(k==227)bump*=.32;
    rough=clamp(rough,.145,.975);
}
