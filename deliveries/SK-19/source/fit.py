"""Per-part functional and cross-kit geometry samples. No game-controller or optical software."""
from pathlib import Path
import numpy as np, os,sys,math,bpy,json,hashlib
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as BVH
base=Path(__file__).resolve().parents[1];os.chdir(base)
ref=Path(sys.argv[sys.argv.index('--')+1]).resolve()
fitting=Path(sys.argv[sys.argv.index('--')+2]).resolve()
out={'dependencies':{},'pose':{},'static':{}}
def read(path):
    out['dependencies'][path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    old=set(sc.objects);bpy.ops.import_scene.gltf(filepath=str(path));return [o for o in sc.objects if o not in old]
def meshset(objs):
    mesh=[]
    for o in objs:
        if o.type!='MESH':continue
        mesh.append((o,np.array([(*v.co[:],1) for v in o.data.vertices]),np.array([list(f.vertices) for f in o.data.polygons],int)))
    return mesh
def points(obj):
    pos=(obj[1]@np.array(obj[0].matrix_world).T)[:,[0,2,1]];pos[:,2]*=-1
    return pos
def tree(meshes,mode='all',cut=.728):
    vs=[];fs=[]
    for m in meshes:
        p=points(m);t=m[2]
        if mode!='all':
            floor=p[t,1].max(axis=1)<cut
            t=t[floor if mode=='floor' else ~floor]
        fs.extend((t+len(vs)).tolist());vs.extend(p.tolist())
    return BVH.FromPolygons(vs,fs,all_triangles=True)
def box(meshes):
    p=np.vstack([points(m) for m in meshes])
    return dict(min=p.min(0).round(6).tolist(),max=p.max(0).round(6).tolist(),size=np.ptp(p,axis=0).round(6).tolist())
def root(objs):return next(o for o in objs if o.parent==None)
def update(obj):
    # Use evaluated vertices: the pressure face is driven by morph weights.
    dg=bpy.context.evaluated_depsgraph_get()
    o=obj[0].evaluated_get(dg)
    p=np.empty(len(o.data.vertices)*3,dtype='f')
    o.data.vertices.foreach_get("co",p);obj[1][:,:3]=p.reshape((-1,3))
def stage(stem):
    global sc,boat,wheel,mast,sail,mount
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=30
    mode='LOD0' if stem=='Motion' else stem
    boat=read(ref/('SK-01_'+mode+'.glb'))
    wheel=read(fitting/('SHP-09_'+mode+'.glb'))
    mast=read(base/'exports'/('SHP-04_'+stem+'.glb'))
    sail=read(base/'exports'/('SHP-05_'+stem+'.glb'))
    for group,socket,p in [(wheel,'SKT_Helm',(.41,-1.61,.70)),(mast,'SKT_MastFoot',(0,-2.61,.70))]:
        m=next((o for o in boat if o.name==socket),None)
        parent=root(group)
        if m:parent.parent=m
        else:parent.parent=root(boat);parent.location=p
    anchor=next((o for o in mast if o.name=='SKT_Sail'),None)
    assert anchor is not None,stem
    root(sail).parent=anchor
    sc.frame_set(1);bpy.context.view_layer.update()
    assert len([o for o in sc.objects if o.parent==None])==1
    return meshset(boat),meshset(wheel),meshset(mast),meshset(sail)
def sample(route):
    return [tuple(a+(b-a)*t for a,b in zip(A,B)) for A,B in zip(route,route[1:]) for t in np.linspace(0,1,math.ceil(math.dist(A,B)*40)+1)]
route=[(1.99,.9),(1.392,.9),(1.392,-2.36),(1.21,-2.826),(-1.21,-2.826),(-1.392,-2.36),(-1.392,1.324),(0,1.324),(0,-1.6),(0,1.324),(1.392,1.324),(1.392,.9),(1.99,.9)]
fore=[(.41,1.324),(1.305,1.324),(1.295,2.255),(.74,2.515),(.586,3.012),(0,3.455),(-.588,3.012),(-.760,2.501),(-.790,1.324),(.41,1.324)]
out['proxy']={'height':1.80,'diameter':.60,'axis_samples':61,'soleY':.70,'existing':route,'foredeck':fore}
def check(poly,deck,runner):
    gaps=[];unsupported=0;samples=sample(poly)
    for x,z in samples:
        h=deck.ray_cast((x,.732,z),(0,-1,0),.10)[0]
        unsupported+=int(h is None or not .666<h.y<.725)
        gaps.append(min(runner.find_nearest((x,1+i*.02,z))[3] for i in range(61))-.3)
    return {'positions':len(samples),'route_min_m':min(gaps),'obstructions':sum(g<0 for g in gaps),'unsupported':unsupported,'worst_xz':samples[gaps.index(min(gaps))]}
for stem in ['LOD0','LOD1','LOD2','Collision']:
    B,W,M,S=stage(stem)
    deck=tree(B,'floor');runner=tree(B+W+M+S,'above')
    data=out['static'][stem]={'SHP-04':box(M),'SHP-05':box(S),'existing':check(route,deck,runner),'foredeck':check(fore,deck,runner)}
    print('ROUTE',stem,data)
    data['foot_surface_y_m']=[deck.ray_cast((.104*math.cos(i*math.pi/8),.752,2.61+.104*math.sin(i*math.pi/8)),(0,-1,0),.2)[0].y for i in range(16)]
    hand=tree(W)
    data['min_sail_vertex_cabin_m']=min(tree_c.find_nearest(x)[3] for tree_c in [tree(B)] for x in np.vstack([points(k) for k in S]) if x[1]<4.2)
    data['mast_vs_wheel']=len(hand.overlap(tree(M)))
    data['min_mast_vertex_wheel_m']=min(hand.find_nearest(x)[3] for x in np.vstack([points(k) for k in M if 'Sleeve' not in k[0].name]) if x[1]<1.616)
    data['sail_vs_ship']=len(tree(S).overlap(tree(B+W)))
B,W,M,S=stage('Motion')
out['scope']='reimported GLB geometry only; proxy camera, roll and body tests. Not in-engine clearance.'
out['pose']['single_root']=root(boat).name
out['pose']['rig_sockets']={o.name:[o.matrix_world.translation.x,o.matrix_world.translation.z,-o.matrix_world.translation.y] for o in mast+boat if o.name in ['SKT_MastFoot','SKT_Helm','SKT_Sail']}
ms=next(m for m in M if 'Sleeve' in m[0].name)
pole=tree([m for m in M if m!=ms])
cloth=next(m for m in S if 'Silk' in m[0].name)
yard=next(m for m in S if 'Head' in m[0].name)
boom=next(m for m in S if 'Foot' in m[0].name)
fixed=tree(B+W)
bridge=next(o for o in mast if o.name=='SKT_TravellingRing')
hinge=next(o for o in sail if o.name=='SHP-05_Yard')
foot=tree([boom])
out['pose']['states']=[]
def clear(bvh,a,b):
    d=V(b)-V(a);return bvh.ray_cast(a,d.normalized(),d.length)[0] is None
helm=V((.41,2.34,1.324));fore_view=V((.41,2.23,5.5))
right=V((2.365,2.430,.53))
out['lens']={'helm':list(helm),'front':list(fore_view),'shoulder':list(right),'yaw_range_deg':[-45,45],'test_radius':.10}
pattern=[p.index for p in cloth[0].data.polygons if 'Solar print' in cloth[0].data.materials[p.material_index].name]
assert len(pattern)==36*48*4
grid=cloth[2][pattern]
checked=[];roll=[]
for frame in range(1,62):
    sc.frame_set(frame);bpy.context.view_layer.update()
    update(cloth)
    uv=tree([ms]);g=tree(S);head=tree([yard])
    x=bridge.matrix_world.translation;y=hinge.matrix_world.translation
    delta=(y-x)-V((.214,0,0))
    qa=dict(frame=frame,traveller_error_m=round(delta.length,7),sleeve_vs_mast=len(uv.overlap(pole)),yard_vs_boom=len(head.overlap(foot)),sail_vs_ship=len(g.overlap(fixed)),yard_vs_pine=len(head.overlap(pole)))
    # The elevated flexible fabric is outside the operator capsule by height alone; lower fixed boom probed above.
    P=points(cloth)[grid][:,:,[2,1]]
    u=P[:,1]-P[:,0];v=P[:,2]-P[:,0];det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    if frame==1:original=det.copy()
    qa['canvas_projection_inversions']=int((original*det<=0).sum())
    qa['smallest_canvas_xy_ratio']=round(float(np.min(det/original)),6)
    qa['fabric_min_y_m']=round(float(points(cloth)[:,1].min()),5)
    if frame in [1,16,31,46,61]:
        data={'frame':frame,'sail':box(S),'fabric':box([cloth]),'traveller_height':float(x.z),'weights':[round(k.value,5) for k in cloth[0].data.shape_keys.key_blocks[1:]]}
        out['pose']['states'].append(data)
        print('POSE',data)
    # Main channels and ±45 degree sample fan. Report lateral mast occlusion; never count it as a clear 90° fan.
    rig=tree(M+S)
    qa['forward_clear']=clear(rig,helm,fore_view) and clear(fixed,helm,fore_view)
    qa['shoulder_clear']=clear(rig,right,helm) and clear(fixed,right,helm)
    qa['camera_min_m']=round(min(Q.find_nearest(v)[3] for Q in [rig,fixed] for v in [helm,right]),6)
    if frame==1:
        out['lens']['horizontal_hits_deg']=[i for i in range(-45,46) if not clear(rig,helm,helm+10*V((math.sin(math.radians(i)),0,math.cos(math.radians(i)))))]
    checked.append(qa)
    p=np.vstack([points(m) for m in M+S]);x,y,z=p.T
    for deg in range(-15,16):
        c=math.cos(math.radians(deg));s=math.sin(math.radians(deg))
        X=x*c-y*s;Y=x*s+y*c
        roll.append([deg,frame,X.min(),X.max(),Y.min(),Y.max(),z.min(),z.max()])
r=np.array(roll)
out['roll_envelope']={'frames':61,'degrees':[-15,15],'tested_pairs':len(roll),'rig_vertices_bounds_min':[r[:,i].min() for i in (2,4,6)],'rig_vertices_bounds_max':[r[:,i].max() for i in (3,5,7)],'cue':'roll about local Z at waterline. Free sailing only. Moor at neutral; do not roll at pier.'}
out['pose']['samples']=checked
print('SUMMARY',[(k,min(q[k] for q in checked),max(q[k] for q in checked)) for k in checked[0]])
print('LENS',out['lens']);print('HEEL',out['roll_envelope'])
Path('qa/fit.json').write_text(json.dumps(out,indent=2))

