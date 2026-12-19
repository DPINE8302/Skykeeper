#ifndef SKYKEEPER_FINISHES
#define SKYKEEPER_FINISHES

// Dressed stone, split tile, and cut timber all use metric dimensions.
// The material keys occupy the top end of a byte, above the array layers.
void dressed(float k, float3 p, float dist, inout float3 color, inout float3 normal, inout float rough, inout float reflectance){
    float3 a=abs(normal);
    float3 t=a.y>max(a.x,a.z)?float3(1,0,0):a.x>a.z?float3(0,0,1):float3(1,0,0);
    float3 b=a.y>max(a.x,a.z)?float3(0,0,1):float3(0,1,0);
    float2 q=float2(dot(p,t),dot(p,b));
    float crisp=1-smoothstep(8,77,dist);
    float stains=field(q*.46)+.43*field(q*1.79)-.704;
    float chips=field(q*8.7)*.62+.38*field(q*29.31)-.5;
    if(k==245){
        // Inclined beds are continuous across the buttress, steps and ledges.
        float strike=.821*p.x+.572*p.z;
        float bed=p.y*.251-.084*strike+.014*p.z+.32*stains+.073*chips;
        float crossBed=(.71*p.x-.39*p.z+.24*p.y)*.176+.18*stains+.047*chips;
        float join=min(abs(frac(crossBed)-.5),abs(frac(bed)-.5));
        float fissure=(1-smoothstep(.0,.049,join))*(.29+.71*crisp);
        float face=field(floor(float2(bed+.5,crossBed+.5))*.94);
        float stain=fbm(q*float2(.27,.042)+stains*.24);
        float mottled=fbm(q*.121+.236*stains);
        float drips=smoothstep(.39,.74,stain)*(.41+.59*mottled);
        float mineral=smoothstep(.423,.489,abs(frac(bed*.74+.43*mottled)-.5));
        color*=lerp(float3(.46,.517,.581),float3(1.18,1.094,.938),
                    saturate(.74*face+.31*mottled+.25*stains+.21*chips));
        color*=1-.43*fissure+.116*mineral-.245*drips;
        float moss=smoothstep(.15,.69,normal.y+.72*stains+.2*drips);
        color=lerp(color,color*float3(.367,.611,.294),moss*.91);
        normal=normalize(normal+t*(.22*chips+.125*stains)+b*(.229*fissure+.09*chips-.096*stain));
        rough=.78-.27*drips;
    }
    if(k==253 || k==252 || k==249){
        bool flagstone=a.y>.625;
        bool worked=k==252;
        float2 st=q*(worked?float2(1.82,3.2):flagstone?float2(1.23,1.87):float2(.91,1.99));
        if(k==249)st*=float2(.81,.624);
        st+=float2(.034,.029)*chips+.031*stains;
        st.x+=floor(st.y)*.5;
        float2 edge=frac(st)-.5;
        float seed=hash21(floor(st));
        float2 block=.5-abs(edge);
        float width=min(block.x,block.y)-.035*pow(abs(4*edge.x*edge.y),3);
        float mortar=smoothstep(.003,.029,width);
        float3 wear=lerp(float3(.75,.67,.63),float3(1.07,1.05,1.04),.18+.79*seed);
        float lime=field(q*4.1+stains);
        color*=wear*(.97+.21*stains+.26*chips+.091*(lime-.5));
        color*=lerp(1,.49+.51*mortar,crisp);
        float2 bevel=step(block,block.yx)*sign(edge)*(.61+.36*seed);
        normal=normalize(normal+crisp*(t*bevel.x+b*bevel.y)*(.42*(1-smoothstep(.004,.05,width))+.09*chips));
        rough=saturate(rough+.25*chips);
        if(k==249){
            float seam=abs(sin(q.x*3.29+.21*q.y+5.4*field(q*2.9)+.98*chips));
            color*=1-.12*crisp*(1-smoothstep(.02,.14,seam));
            rough=.4+.21*chips;reflectance=.074;
        }
    }
    if(k==251){
        float2 st=q*14.3;
        st+=.175*float2(field(q*3),field(q.yx*3));
        st.x+=floor(st.y)*.34;
        float2 v=frac(st)-.5;
        float shine=hash21(floor(st));
        float grout=1-smoothstep(.38,.506,max(abs(v.x),abs(v.y)));
        color*=.69+.57*shine+stains*.14;
        color=lerp(color*.328,color,lerp(1,grout,crisp));
        normal=normalize(normal+(t*(shine-.5)+b*(hash21(floor(st)+11)-.5))*.24*crisp);
        rough=.25+.14*shine;
    }
    if(k==250){
        float2 st=q;
        st.y+=.026*field(st*2.2)+.061*field(st*.76);
        float fiber=field(st*float2(3.13,199.5))*.3+field(st*float2(2.51,73.6))*.47+field(st*float2(1.4,24.8))*.23;
        float grain=sin(310*st.y+4.43*fiber+17.26*field(st*2.6));
        color*=.74+.42*fiber+.14*stains+crisp*(.089*grain+.13*chips);
        normal=normalize(normal+crisp*b*(grain*.064+.127*(fiber-.5)));
        rough=.58+.3*(.5-fiber);
    }
    if(k==248){
        float2 rows=q*float2(5.19,3.44);
        rows.x+=.13*floor(rows.y);
        float corrugate=sin(rows.x*6.283);
        float end=1-smoothstep(.016,.075,frac(rows.y));
        color*=.86+.21*hash21(floor(rows))+.22*stains-.37*end*crisp;
        normal=normalize(normal+.38*t*corrugate+.46*end*b);
    }
}
#endif
