"""Dry-channel geometry checks. Relative geometry, no live site / Unity tests."""
from pathlib import Path
import bpy,math,json,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parents[1]
def xyz(p):return np.array([p.x,p.z,-p.y])
def native(p):return V((p[0],-p[2],p[1]))
def model(id,suffix=''):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(base/'models'/(id+suffix+'.glb')))
    objects=bpy.context.scene.objects
    Q=next(o for o in objects if o.type=='MESH')
    positions=[Q.matrix_world@v.co for v in Q.data.vertices]
    faces=[list(p.vertices)for p in Q.data.polygons]
    tree=BVHTree.FromPolygons(positions,faces,all_triangles=True)
    sockets={o.name:xyz(o.matrix_world.translation)for o in objects if o.name.startswith('SOCKET_')}
    return tree,sockets
def ray(b,p,v,d):
    q=b.ray_cast(native(p),native(v),d)
    return xyz(q[0]) if q[0] is not None else None
ft,FS=model('BRG-04');st,SS=model('BRG-07')
centres=[np.array([0.,0.,0.]),FS['SOCKET_INVERT_DOWN']-FS['SOCKET_INVERT_UP']]
centres.append(centres[-1]+FS['SOCKET_INVERT_DOWN']-SS['SOCKET_INVERT_UP'])
book={'coords':'Right-handed glTF, metres +Y up. Channel along +Z. Constant foot level. Dry local fixture only.',
      'centres':[list(w)for w in centres],'joints':[]}
for i in (0,1):
    nextset=FS if not i else SS;entry=[]
    for kind in ('INVERT','RAIL_W','RAIL_E'):
        p=FS['SOCKET_'+kind+'_DOWN']+centres[i];q=nextset['SOCKET_'+kind+'_UP']+centres[i+1]
        delta=float(np.linalg.norm(p-q));assert delta<1e-6
        entry.append(dict(socket=kind,position=np.round(p,6).tolist(),error=round(delta,7)))
    book['joints'].append(entry)
levels={}
for label,suffix in [('LOD0',''),('LOD1','_LOD1'),('LOD2','_LOD2'),('Collision','_Collision')]:
    A=ft if not suffix else model('BRG-04',suffix)[0]
    B=st if not suffix else model('BRG-07',suffix)[0]
    def check_surface(geo,x,z):
        p=ray(geo,(x,1.23,z),(0,-1,0),1.24)
        assert p is not None and p[1]>.3975 and p[1]<.40001,(label,x,z,p)
        return float(p[1])
    pairwise=[]
    for i in [0,1]:
        errors=[]
        for x in np.linspace(-.89,.89,179):
            a=check_surface(A,x,.9999)
            b=check_surface(B if i else A,x,-.2499 if i else -.9999)
            errors.append(abs(a-b))
        assert max(errors)<.00201,(label,i,max(errors))
        pairwise.append(dict(pair=i,comparisons=len(errors),max_m=round(max(errors),7)))
    # Dry channel gauge: rays run from just before −Z entrance through +Z exit on both parts.
    rays=0
    for x in np.linspace(-.884,.884,79):
        for h in np.linspace(.402,.85,25):
            for i,(g,d) in enumerate([(A,1.),(A,1.),(B,.25)]):
                assert ray(g,(x,h,-d-.09),(0,0,1),d*2+.18) is None,(label,i,x,h)
            rays+=1
    for side in (-1,1):
        for z in np.linspace(-.985,.985,61):
            stop=ray(A,(0,.60,z),(side,0,0),1.27)
            assert stop is not None and 1.07<=abs(stop[0])<1.085
    level=[]
    for x in [-.861,-.5,-.04,.012,.392,.854]:
        trace=[]
        for i,(g,d) in enumerate([(A,1.),(A,1.),(B,.25)]):
            trace.extend([check_surface(g,x,z)for z in np.linspace(-d+.0001,d-.0001,121)])
        level.extend(trace)
    assert max(level)-min(level)<.00201,(label,min(level),max(level))
    levels[label]=dict(joints=pairwise,open_gauge_lines=rays,side_returns=122,bed_probes=len(level),minimum=round(min(level),6),maximum=round(max(level),6))
book['levels']=levels
# 0.6 m upright movement envelopes entirely out of X ±1.5 m assembly bounds.
start=-1.4;end=4.10;reader=[2.035,.0,.0];outer=3.73;inner=1.53
paths=[]
for x in (reader[0],3.06):
    tests=[]
    for z in np.linspace(start,end,551):
        assembly_gap=math.hypot(x-1.5,max(-1-z,0,z-3.5))-.30
        reader_gap=math.hypot(x-reader[0],z-reader[2])-.6 if x!=reader[0] else 100
        assert min(x-inner-.30,outer-x-.30,assembly_gap,reader_gap)>.18
        tests.append((assembly_gap,x-inner-.30,outer-x-.30,reader_gap))
    a=np.array(tests)
    paths.append(dict(x=x,z=[start,end],samples=len(tests),min_body_gap=round(float(a[:,0].min()),5),min_path_edge_gap=round(float(a[:,1:3].min()),5),to_reader_min_m=round(float(a[:,3].min()),5)if x!=reader[0]else None))
book['movement']=dict(height=1.8,width=.60,aisle_x_limits=[inner,outer],paths=paths,role='Inner path to datum strip; outer path passes a stationary reader on first. Ground plane independent, not exported.')
# Check direct eye and waist level rays to a real surface, not reach or native input.
eye=V((reader[0],1.60,0));marker=V(FS['SOCKET_READING_E']);sight=marker-eye
first=ray(ft,eye,sight,sight.length+.03);assert first is not None and first[0]>1.482,first
book['sight']=dict(eye=np.round(eye,6).tolist(),target=np.round(marker,6).tolist(),first_hit=np.round(first,6).tolist())
(base/'qa/Fit.json').write_text(json.dumps(book,indent=2)+'\n')
print('AUDIT',book['levels']['LOD0'],book['movement'],book['sight'])
