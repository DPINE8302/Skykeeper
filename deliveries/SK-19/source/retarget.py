"""Copy sampled GLB animation controls into each static GLB and test its own mesh. No GLB mutations."""
import sys, os, bpy, json, hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree as BVH
from mathutils import Vector as V
import numpy as np
base=Path(__file__).resolve().parents[1];os.chdir(base)
fit=json.loads(Path("qa/fit.json").read_text())
def load(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==fit['dependencies'][path.name]
    old=set(sc.objects);bpy.ops.import_scene.gltf(filepath=str(path));return [o for o in sc.objects if o not in old]
def get(tag):return next(o for o in sc.objects if tag in o.name)
def prepare(stem,body):
    global sc,M,G,Y,C
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=30
    if body:
        a=load(Path(sys.argv[-2]).resolve()/('SK-01_'+stem+'.glb'))
        b=load(Path(sys.argv[-1]).resolve()/('SHP-09_'+stem+'.glb'))
        next(o for o in b if not o.parent).parent=get('SKT_Helm')
    m=load(base/'exports'/('SHP-04_'+stem+'.glb'));s=load(base/'exports'/('SHP-05_'+stem+'.glb'))
    if body:next(o for o in m if not o.parent).parent=get('SKT_MastFoot')
    next(o for o in s if not o.parent).parent=get('SKT_Sail')
    sc.frame_set(1);bpy.context.view_layer.update()
    M=get('SKT_TravellingRing');Y=get('SHP-05_Yard');C=get('SHP-05_Silk');G=get('SHP-05_Head')
    if body:return a+b
def arrays(obj):
    me=obj.data
    v=np.empty(3*len(me.vertices),dtype='f');me.vertices.foreach_get('co',v)
    transform=np.asarray(obj.matrix_world);p=v.reshape(-1,3)@transform[:3,:3].T+transform[:3,3];p=p[:,[0,2,1]];p[:,2]*=-1
    return p
def geom(objs):
    vs=[];fs=[]
    for o in objs:
        if o.type!='MESH':continue
        a=len(vs);vs.extend(arrays(o).tolist())
        fs.extend([[i+a for i in face.vertices] for face in o.data.polygons])
    return BVH.FromPolygons(vs,fs,all_triangles=True)
prepare('Motion',False)
frames=[]
for f in range(1,62):
    sc.frame_set(f)
    frames.append((M.matrix_local.copy(),Y.matrix_local.copy(),[k.value for k in C.data.shape_keys.key_blocks[1:]]))
audit={}
for k in range(3):
    stem='LOD'+str(k);body=prepare(stem,True)
    static=geom(body);foot=geom([get('SHP-05_Foot')])
    pole=geom([get('SHP-04_Pine')])
    sel=[list(p.vertices) for p in C.data.polygons if 'Solar print' in C.data.materials[p.material_index].name]
    assert len(sel)>500
    bounds=[];issues=[];min_ratio=1;max_error=0
    for i,(m,y,weights) in enumerate(frames):
        M.matrix_local=m;Y.matrix_local=y
        for key,q in zip(C.data.shape_keys.key_blocks[1:],weights):key.value=q
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        canvas=C.evaluated_get(dg);sleeve=get('SHP-04_Sleeve')
        cloth=arrays(canvas)[sel];P=cloth[:,:,[2,1]]
        u=P[:,1]-P[:,0];v=P[:,2]-P[:,0];det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
        if not i:initial=det.copy()
        min_ratio=min(min_ratio,float(np.min(det/initial)))
        gap=(Y.matrix_world.translation-M.matrix_world.translation)-V((.214,0,0))
        max_error=max(max_error,gap.length)
        if i in [0,15,30,45,60]:
            p=cloth.reshape((-1,3))
            bounds.append({'frame':i+1,'printMin':p.min(0).round(5).tolist(),'printMax':p.max(0).round(5).tolist()})
        if geom([canvas,G]).overlap(static) or geom([sleeve]).overlap(pole) or geom([G]).overlap(foot):issues.append(i+1)
    report={'states':bounds,'poses':61,'print_triangles':len(sel),'lowest_projected_area_fraction':round(min_ratio,6),'traveller_error_m':max_error,'blocked_frames':issues}
    print('LOD',stem,len(sel),min_ratio,max_error,issues);audit[stem]=report
    assert min_ratio>0 and max_error<1e-5 and not issues
Path('qa/retarget.json').write_text(json.dumps(audit,indent=2))

