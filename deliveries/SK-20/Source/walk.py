"""Mixed candidate validation: all actual fitted triangles and box metadata. No Unity runtime."""
import sys,math,json,bpy
from pathlib import Path
from itertools import product
from mathutils.bvhtree import BVHTree
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
# (X, depth) metres in a local dry-fit scene. No negative transforms or source changes.
waypoints=[(4.5,-1.),(4.5,4.5),(7.5,4.5),(7.5,11.25),(7.5,4.5),
 (14.2,4.5),(14.2,1.73),(13.13,1.73),(14.2,1.73),(14.2,4.5),(14.55,4.5),(14.55,7.25),(13.5,7.25),(13.5,9.),
 (13.5,11.04),(16.32,11.04),(17.44,11.04),(17.44,13.5),(17.44,11.04),
 (13.5,11.04),(13.5,7.25),(14.55,7.25),(14.55,4.5),(4.5,4.5),(4.5,-1.)]
paths=[Path(s).resolve() for s in sys.argv[sys.argv.index('--')+1:]]
def coords(o):
    m=o.data
    v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v)
    mat=np.array(o.matrix_world,dtype=np.float64)
    globalV=v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
    return globalV[:,[0,2,1]]*np.array([1.,1.,-1.])
def faces(o):
    m=o.data;m.calc_loop_triangles()
    v=np.empty(len(m.loop_triangles)*3,dtype=np.int32)
    m.loop_triangles.foreach_get('vertices',v)
    return v.reshape(-1,3)
def bvh(objects):
    v=[];t=[];n=0
    for o in objects:
        q=coords(o);v.append(q);t.append(faces(o)+n);n+=len(q)
    return BVHTree.FromPolygons(np.vstack(v).tolist(),np.vstack(t).tolist(),all_triangles=True)
def gap(a,b,c,d):
    return np.maximum(c-b,np.maximum(a-d,0.))
def hull(objs):
    a=np.vstack([coords(o) for o in objs]);return np.array([a.min(0),a.max(0)])
def box_node(o):
    d=o.get('size_xyz',o.get('size_xyz_gltf'))
    assert d is not None,o.name
    points=np.asarray(list(product([-.5,.5],repeat=3)))*np.asarray(d)
    q=np.asarray([Y(o.matrix_world@B(p)) for p in points])
    return np.array([q.min(0),q.max(0)])
def sweep(paths,lod):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups,man,moves,lid=make(lod,paths)
    floors=bvh([o for name,oo in groups.items() if name.startswith('flags.') for o in oo])
    notes={}
    for a,b in [('edge.0.0','edge.3.4'),('edge.0.5','edge.1.0'),('edge.1.4','edge.2.0'),('edge.2.5','edge.3.0'),('sleep','QA.partition.06')]:
        if b not in groups:continue
        notes[a+' x '+b]=len(bvh(groups[a]).overlap(bvh(groups[b])))
    bounds=[];owners=[]
    def extend(tag,l,h):
        bounds.append(np.column_stack((l,h)));owners.extend([tag]*len(l))
    for name,obs in groups.items():
        if name.startswith('flags.'):continue
        for o in obs:
            T=coords(o)[faces(o)]
            extend(name,T.min(1),T.max(1))
    count=len(owners)
    c=0;soles=[]
    for o in bpy.context.scene.objects:
        if not o.name.startswith('COL_'):continue
        bb=box_node(o)
        if o.name.startswith('COL_Courtyard'):
            soles.append(bb);continue
        extend(o.name,*bb[:,None,:]);c+=1
    assert len(soles)==30
    soles=np.asarray(soles)
    assert np.all(np.abs(soles[:,1,1])<1.e-6)
    digest={}
    for id in ['bed','chest','rack','pitcher','bench','lamp']:
        digest[id]=hull(groups[id]).round(6).tolist()
    props=bvh([o for k in digest for o in groups[k]])
    window=bvh([o for k in groups if k.startswith('edge') and not k.endswith('leaf') for o in groups[k]])
    for q in ('bed','chest','bench','rack'):
        hit=len(window.overlap(bvh(groups[q])));assert hit==0,(q,hit)
    radial={}
    for name,hinge in moves:
        gaps=[];n=0
        moving=[o for o in hinge.children_recursive if o.type=='MESH']
        rest=bvh(groups[name])
        for angle in range(0,101,5):
            hinge.rotation_euler.z=math.radians(-angle)
            bpy.context.view_layer.update()
            leaf=bvh(moving)
            assert not leaf.overlap(props),(name,angle,'fixture')
            assert not leaf.overlap(rest),(name,angle,'jamb')
            assert not leaf.overlap(floors),(name,angle,'flags')
            n+=1
        radial[name]=dict(degrees=[0,-100],poses=n,fixture_hits=0,bay_hits=0,floor_hits=0)
    bed=bvh(groups['bed']);lid_gaps=[]
    for phase in range(0,105,4):
        lid.rotation_euler.x=math.radians(-phase);bpy.context.view_layer.update()
        lid_gaps.append(float(hull(groups['bed'])[0,2]-hull(groups['chest'])[1,2]))
        assert not bvh(groups['chest']).overlap(bed)
    assert min(lid_gaps)>.29
    # Project every primitive intersecting player height. Per-triangle AABBs conservatively overestimate
    # the obstacle. A straight, axis-aligned swept prism is itself an AABB: no skipped motion between samples.
    allB=np.vstack(bounds);who=np.asarray(owners)
    relevant=(allB[:,1]<1.831)&(allB[:,4]>.00001)
    L=allB[relevant][:,[0,2]];H=allB[relevant][:,[3,5]];who=who[relevant]
    near=[];total=0;path=[]
    for a,b in zip(waypoints,waypoints[1:]):
        assert a[0]==b[0] or a[1]==b[1]
        u=np.minimum(a,b)-.35;v=np.maximum(a,b)+.35
        distances=np.linalg.norm(gap(u,v,L,H),axis=1)
        k=int(np.argmin(distances))
        row=dict(a=a,b=b,closest=str(who[k]),margin_m=round(float(distances[k]),6))
        if distances[k]<=0:raise AssertionError((row,L[k],H[k]))
        near.append(row)
        length=math.dist(a,b);total+=length
        path.extend(np.linspace(a,b,math.ceil(length/.025)+1)[1:].tolist())
    heights=[];miss=[];outside=0;plane_hits=0
    for a,b in [[*waypoints[0]]]+path:
        for dx,dz in [(0,0),(-.34,-.34),(-.34,.34),(.34,-.34),(.34,.34)]:
            x=a+dx;z=b+dz
            if z<-.000001:outside+=1;continue
            assert np.any(np.all((soles[:,0,[0,2]]<=[x+1e-5,z+1e-5])&(soles[:,1,[0,2]]>=[x-1e-5,z-1e-5]),axis=1)),(x,z)
            plane_hits+=1
            hit=floors.ray_cast((x,.25,z),(0,-1,0),.6)[0]
            if not hit:miss.append((x,z))
            else:heights.append(float(hit[1]))
    result=dict(lod=lod,actual_triangles=count,obstacle_boxes=c,walk_m=round(total,6),
       route_prism_xyz=[.70,1.83,.70],prism_sweeps=len(near),min_extra_margin_m=min(r['margin_m'] for r in near),
       nearest=sorted(near,key=lambda r:r['margin_m'])[0],samples=len(path)+1,
       floor=dict(plane_hits=plane_hits,courtyard_boxes=len(soles),render_mesh_hits=len(heights),mesh_seam_misses=len(miss),mesh_miss_examples=miss[:6],mesh_y_minmax_m=[round(min(heights),6),round(max(heights),6)],excluded_exterior_rays=outside),
       furnishing_bounds=digest,doors=radial,trunk_lid_poses=len(lid_gaps),trunk_to_bed_min_m=round(min(lid_gaps),6),
       latch_retracted_m=.133,door_open_deg=100,corner_triangle_pair_counts=notes,segments=near)
    print('VERIFY',lod,man['anchor'],result['floor'],result['nearest'],result['corner_triangle_pair_counts'],flush=True)
    return man,result
if __name__=='__main__':
    reports=[];sources={}
    for l in range(3):
        man,row=sweep(paths,l)
        reports.append(row);sources.update(man.pop('sources'))
        if not l:first=man
    (P/'Tests'/'fit.json').write_text(json.dumps(dict(model_sha256=sources,geometry=first,waypoints=waypoints,
        method='Continuous box sweeps using imported triangle bounds plus collider boxes, excluding flush supports. Floor rays every <=25 mm at centre and 4 corners. Swing sampled every 5 deg against own bay, fixtures and floor; moving meshes only. Chest tested at 4 deg against bed. Not gameplay. QA partition masses and extra trial door assemblies not production counts.',levels=reports),indent=2))

