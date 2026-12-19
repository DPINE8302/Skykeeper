#ifndef SKYKEEPER_BARROW
#define SKYKEEPER_BARROW
#include "Streets.hlsl"

// Foot pressure and tree-well moisture follow the actual sculpted traversals.
// The organic edge is an overlap of the original orchard and clay materials.
// Fine gravel and leaves large enough to change the silhouette are separate
// solids sitting on the same surface that is used for player contact.
void barrow(float3 p,float2 wear,float range,inout float3 base,inout float3 n,
            inout float rough,inout float shade){
    float2 q=p.xz;
    float2 along=float2(.864*q.x+.503*q.y,.864*q.y-.503*q.x);
    float twist=field(along*.741);
    float scatter=field(q*2.44+.27*twist);
    float fibre=field(along*6.61+float2(twist,scatter));
    float seed=field(q*17.8+float2(fibre,scatter));
    float close=1-smoothstep(7,28,range);
    float brush=.166*(twist-.5)+.283*(scatter-.5)+.212*(fibre-.5)+close*.125*(seed-.5);
    float clay=smoothstep(.088,.903,wear.x+brush);
    float well=smoothstep(.05,.913,wear.y+.92*brush);
    float drifts=saturate(wear.x*(1-wear.x)*4);
    float2 st=(q+.142*float2(twist,scatter))/3.8;
    float2 land=(q+.27*float2(twist,fibre*.29))/5.25;
    float3 earth=firstLightDye(st,1);
    float3 loam=lerp(earth,float3(.409,.272,.134),.26)*(.877+.173*scatter);
    float3 pasture=firstLightDye(land,0);
    pasture*=lerp(float3(.336,.536,.426),float3(1.19,1.123,.927),smoothstep(.19,.82,twist*.75+scatter*.25));
    float3 humus=lerp(float3(.115,.064,.029),earth*.49,.723)*(.873+.217*seed);
    float3 mulch=lerp(lerp(pasture,loam,clay),humus,well);
    float3 verdure=lerp(mulch,humus,saturate(drifts*.736+well*.37));
    base=lerp(mulch,verdure,.69);
    float shower=smoothstep(.632,.771,.73*seed+.27*fibre);
    base*=1+(.168*(fibre-.5)+.263*(seed-.5)+.109*shower)*close;
    float2 press=firstLightBrush(st,1);
    float2 leaf=firstLightBrush(land,0);
    float2 bump=lerp(leaf*.47,press*.36,max(clay,well));
    n=normalize(n+float3(bump.x,0,bump.y));
    rough=.81-.094*well+.14*(fibre-.5);
    shade*=1-.083*drifts-.136*well;
}
#endif
