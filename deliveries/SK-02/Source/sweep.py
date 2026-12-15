"""Independent part-level acceptance probes on reloaded glTF. No Unity claims."""
import numpy as np
import math,sys,os,json
from pathlib import Path
from verify import read,check
from itertools import product
P=Path(__file__).resolve().parents[1]
def cube(nd):
    return np.array(nd['translation'])+np.array(list(product([-.5,.5],repeat=3)))*np.array(nd['extras']['size_xyz'])
def interval(points,axis):
    p=points@np.array(axis)
    return p.min(),p.max()
def separated(a,b,ang):
    for axis in [[1,0,0],[0,0,1],[math.cos(ang),0,math.sin(ang)],[-math.sin(ang),0,math.cos(ang)]]:
        p,q=interval(a,axis);u,v=interval(b,axis)
        if q<u or p>v:return True
    return False
def run(l):
    wal=P/'Models'/f'WAL-02_LOD{l}.glb';dr=P/'Models'/f'DOR-01_LOD{l}.glb'
    check(wal);check(dr);j,attr=read(dr);w,_=read(wal)
    D={i['name']:i for i in j['nodes']};W={i['name']:i for i in w['nodes']}
    assert np.allclose(W['SOCKET_Threshold']['translation'],[1.5,0,0])
    anchor=np.array(W['SOCKET_Hinge']['translation']);assert np.allclose(anchor,[.667,0,.248])
    slide=D['Latch_X']['extras']['slide_x'];assert abs(slide+.133)<1e-5
    assert D['Hinge_Y']['extras']['angle_deg_y']==[0,-100]
    assert 'TRG_Use' in D and D['TRG_Use']['extras']['role']=='trigger'
    def points(nd,x,move):
        offset=x+np.asarray(nd.get('translation',(0,0,0)))
        if nd['name']=='Latch_X' and move:offset[0]+=slide
        if 'mesh' in nd:
            for p in j['meshes'][nd['mesh']]['primitives']:
                yield attr(p['attributes']['POSITION'])+offset
        for i in nd.get('children',[]):yield from points(j['nodes'][i],offset,move)
    V=np.concatenate(list(points(D["Hinge_Y"],np.zeros(3),True)))
    staves=np.concatenate(list(points(D["Staves_05"],np.zeros(3),False)))
    assert np.allclose(np.ptp(staves,axis=0)[:2],[1.4866,2.376],atol=.0002)
    bolt=np.concatenate(list(points(D["Latch_X"],np.zeros(3),False)))
    assert bolt[:,0].max()>1.6 and bolt[:,0].max()+slide<1.58
    # Interior bolt guides: verify sliding bar and finger grip stay in their clear channels.
    bar=np.concatenate(list(points(D["SlidingBolt_08"],np.array(D['Latch_X']['translation']),False)))
    assert bar[:,1].min()>1.095 and bar[:,1].max()<1.131 and bar[:,2].max()<.016
    grip=np.concatenate(list(points(D["SlidingBolt_04"],np.array(D['Latch_X']['translation']),False)))
    assert grip[:,0].min()+slide>1.112+.023 and grip[:,0].max()<1.510-.023
    assert V[:,1].min()>.01 and V[:,1].max()<2.39
    proxy=cube(D['COL_Leaf']);fixtures=[cube(D[i]) for i in ['COL_Pintle','COL_Keeper']]
    # Complete rotation, checking every moving vertex, plus SAT on the moving hull.
    zmin=99.;zmax=-99.
    for deg in np.arange(0,100.0001,.25):
        a=math.radians(deg);c,s=math.cos(a),math.sin(a)
        R=np.array([[c,0,s],[0,1,0],[-s,0,c]])
        VP=V@R+anchor;CP=proxy@R+anchor
        assert CP[:,2].min()>.150 and all(separated(CP,f+anchor,a) for f in fixtures),(deg,CP.min(0))
        assert VP[:,2].min()>.150,(deg,VP.min(0))
        zmin=min(zmin,VP[:,2].min());zmax=max(zmax,VP[:,2].max())
    # At full travel the leaf and all its hardware lie left of the wall opening.
    assert VP[:,0].max()<.750 and CP[:,0].max()<.750,(VP.max(0),CP.max(0))
    # Probe manual walk both ways in plan. Axis-aligned 0.7m player prism encloses Ø.70 × 1.83 capsule.
    obstacles=[cube(W[i]) for i in ('COL_Left','COL_Right','COL_Head')]+[f+anchor for f in fixtures]+[CP]
    checks={}
    for name,width,height,depth,y in [('Player',.70,1.83,.70,.915),('AGR-02',.50,.4,.4,1.10)]:
        n=0
        for z in list(np.linspace(-2.5,2.5,201))+list(np.linspace(2.5,-2.5,201)):
            pts=np.array([1.5,y,z])+np.array(list(product([-.5,.5],repeat=3)))*[width,height,depth]
            for o in obstacles:
                assert np.any((pts.max(0)<o.min(0))|(pts.min(0)>o.max(0)))
            n+=1
        checks[name]={'positions':n,'clearance_per_side_m':round((1.5-width)*.5,3)}
    out={'lod':l,'aperture_m':[1.5,2.4],'swing_samples':401,'leaf_open_max_x':round(float(VP[:,0].max()),5),'leaf_proxy_open_max_x':round(float(CP[:,0].max()),5),'swept_z_m':[round(float(zmin),5),round(float(zmax),5)],'leaf_staves_xyz':np.round(np.ptp(staves,axis=0),5).tolist(),'proxies':checks}
    print(out);return out
if __name__=='__main__':
    result=[run(l) for l in range(3)]
    (P/'Tests'/'sweep.json').write_text(json.dumps(result,indent=2))
