"""Per-part functional and cross-kit geometry samples. No game-controller or optical software."""
from pathlib import Path
import numpy as np, os,sys,math,bpy,json,hashlib
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as BVH
base=Path(__file__).resolve().parents[1];os.chdir(base)
ref=Path(sys.argv[sys.argv.index('--')+1]).resolve()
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
for stem in ['LOD0','LOD1','LOD2','Collision']:
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
    boat=read(ref/('SK-01_'+stem+'.glb'));mesh=tree(meshset(boat))
    print('TRANSOM',stem)
    for y in [.15,.25,.29,.4,.65,.76,1.03,1.14,1.22,1.26,1.29,1.34,1.36,1.41]:
        hits=[mesh.ray_cast((x,y,-5.85),(0,0,1),.7)[0] for x in [0,.038,.055,.069,.081]]
        print('CONTACT',y,[round(h.z,5) if h else None for h in hits])

