"""B5 • no scene or terrain writes. Feed Atlas docs/data as the first argument."""
from pathlib import Path
import sys,json,math,hashlib
import numpy as np
root=Path(__file__).resolve().parent.parent
source=Path(sys.argv[1])
sha={"Relief.raw":"6d2d457393e0dffa7fe9b906679873ba722051137b16093da85a0e3d006b7af1","Land.u8":"17aac68620c68098873dca7e77a536dcd505006d9fcb80ae69584634cf743b26","Water.raw":"a7b165fa4f4735fef344c347bcb7adbdfc9be541bf32abb58b8f0d5953bd0021"}
def grid(k):
    f=source/k
    assert hashlib.sha256(f.read_bytes()).hexdigest()==sha[k]
    if k=='Land.u8':return np.fromfile(f,'u1').reshape(1025,1025)
    return np.fromfile(f,'<u2').reshape(1025,1025)*(1600./65535)
H,W,L=(grid('Relief.raw'),grid('Water.raw'),grid('Land.u8'))
def point(x,z):
    # Atlas nearest-node, plus explicit bilinear interpolation as estimate only.
    i=(x+4096)/8.;j=(z+2304)/4.5;u=int(i);v=int(j);fi=i-u;fj=j-v
    h=(1-fi)*((1-fj)*H[v,u]+fj*H[v+1,u])+fi*((1-fj)*H[v,u+1]+fj*H[v+1,u+1])
    a,b=math.floor(i+.5),math.floor(j+.5)
    return {'xz':[round(x,3),round(z,3)],'H_bilinear':round(h,4),'H_nearest':round(H[b,a],4),'W_nearest':round(W[b,a],4),'landmask_nearest':int(L[b,a]),'nearest_XZ':[a*8-4096,b*4.5-2304]}
def along(bearing,across,d):
    p=math.radians(bearing)
    return point(-2864+math.sin(p)*d+math.cos(p)*across,568+math.cos(p)*d-math.sin(p)*across)
def crossing(bearing,height):
    # First rising crossing. No implication this segment is available to walk.
    for j in range(1,321):
        if along(bearing,0,j*.25)['H_bilinear']>=height:return j*.25
    return None
def line(name,bearing):
    posts=[]
    for x in [-3.75,-1.5,1.5,3.75]:
        for s in [-.75,.75]:
            for dx in [-.465,.465]:
                for ds in [-.465,.465]:
                    q=along(bearing,x+dx,s+ds);q.update(leg_local_x_land=[x+dx,s+ds],to_bottom_m=round(360.4-q['H_bilinear'],4));posts.append(q)
    assert len(posts)==32
    g=[p['to_bottom_m'] for p in posts]
    return dict(name=name,bearing_deg=round(bearing,4),bottom_gap_range_m=[min(g),max(g)],legs=posts,
        high_lip=[along(bearing,i,5.5)for i in (-1,0,1)],first_at_or_above_m={str(h):crossing(bearing,h) for h in (360.4,364,364.9,366)})
def az(x,z):return math.degrees(math.atan2(x+2864,z-568))%360
best=min((d,b) for b in range(360) if (d:=crossing(b,364.90))is not None)
out=dict(source_sha=sha,grid_metres=[8,4.5],method='Atlas nearest H,W + independently bilinear relief estimate only. Anchor held as hypothetical midspan centre. Bearings clockwise from north. Coarse grid: do not infer real contacts, access rights, navigation or true shore from a single crest crossing. Distances from B5 centre sampled every 0.25m to 80m inclusive, null means no hit in that range.',centre=point(-2864,568),bearing_search='Integer 0..359, shortest estimated crossing of relief Y364.90; first minimum bearing on ties.',lines=[line('B1 direct',az(-3056,288)),line('B3 direct',az(-2936,632)),line('Due north',0),line('Nearest nominal ramp height',best[1])])
(root/'qa/B5-survey.json').write_text(json.dumps(out,indent=2)+'\n')
print(out['centre'])
for a in out['lines']:print(a['name'],a['bearing_deg'],a['bottom_gap_range_m'],a['high_lip'][1]['H_bilinear'],a['first_at_or_above_m'])
