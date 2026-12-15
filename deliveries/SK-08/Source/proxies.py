"""Orthogonal and moving boxes in glTF space; all distances in metres."""
from verify import read
from pathlib import Path
from itertools import product
import math,numpy as np,json
P=Path(__file__).resolve().parents[1]
def nd(k,l):
    j,_=read(P/'Models'/(k+'_LOD%d.glb'%l))
    return {n['name']:n for n in j['nodes']}
def prism(n):
    return np.array(n.get('translation',[0,0,0]))+np.array(list(product([-.5,.5],repeat=3)))*n['extras']['size_xyz']
def rot(t):
    a=math.radians(t);c=math.cos(a);s=math.sin(a)
    return np.array([[c,0,-s],[0,1,0],[s,0,c]])
def sat(a,b,va,vb):
    axes=np.vstack([va,vb]).T
    x=a@axes;y=b@axes
    return max(np.max(x.min(0)-y.max(0)),np.max(y.min(0)-x.max(0)))
result=[]
for l in range(3):
    w=nd('WAL-03',l);s=nd('WIN-01',l)
    zero=np.asarray(w['SOCKET_Window']['translation'])
    stationary=[prism(i) for n,i in w.items() if n.startswith('COL_')]+[prism(s['COL_Window_Stop'])+zero]
    moving=[(prism(s['COL_'+i]),np.array(s['Pivot_'+i]['translation'])+zero,s['Pivot_'+i]['extras']['opening_deg_y']) for i in 'LR']
    static=rot(0);sample_gap=1;proj=0
    for angle in range(569):
        pair=[]
        for pts,pivot,total in moving:
            r=rot(angle*total/568)
            box=pts@r+pivot
            pair.append((box,r))
            for g in stationary:sample_gap=min(sample_gap,sat(g,box,static,r))
            proj=max(proj,-box[:,2].min()-.15)
        (a,ra),(b,rb)=pair
        sample_gap=min(sample_gap,sat(a,b,ra,rb))
        assert sample_gap>0,(l,angle,sample_gap)
    row=dict(lod=l,angle_step_deg=.25,paired_poses=569,proxy_sat_contacts=0,min_sample_axis_gap_m=round(float(sample_gap),6),max_projection_beyond_wall_m=round(float(proj),6))
    print(row);result.append(row)
(P/'Tests'/'proxies.json').write_text(json.dumps(result,indent=2))

