"""Per-part functional and cross-kit geometry samples. No game-controller or optical software."""
from pathlib import Path
import numpy as np, os,sys,math,bpy,json,hashlib
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as BVH
base=Path(__file__).resolve().parents[1];os.chdir(base)
ref=Path(sys.argv[sys.argv.index('--')+1]).resolve()
lampbase=Path(sys.argv[sys.argv.index('--')+2]).resolve()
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
def fresh():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=30
def obj(name):return next(o for o in sc.objects if o.name==name)
def get(stem,level):return read(base/'exports'/f'{stem}_{level}.glb')
def source(asset,names):
    fresh();items=get(asset,'Motion')
    frames=[]
    for f in range(1,62):
        sc.frame_set(f);frames.append([obj(n).matrix_local.copy() for n in names])
    return frames
def getbearing(stem,motion=False):
    fresh();boat=read(ref/('SK-01_'+stem+'.glb'));lamp=read(lampbase/('SHP-12_'+stem+'.glb'))
    p=root(lamp);p.parent=root(boat);p.location=(.16,5.359,1.433)
    a=get('SHP-08','Motion' if motion else stem)
    q=root(a);p=next((o for o in boat if o.name=='SKT_Rudder'),None)
    if p:q.parent=p
    else:
        assert stem=='Collision'
        q.parent=root(boat);q.location=(0,5.45,.44)
    sc.frame_set(1);bpy.context.view_layer.update()
    assert len([o for o in sc.objects if o.parent==None])==1
    return meshset(boat),meshset(lamp),meshset(a)
report={}
for level in ['LOD0','LOD1','LOD2']:
    h,l,a=getbearing(level)
    fixed=[m for m in a if 'Carrier' in m[0].name]
    body=tree(h);lamp=tree(l)
    carrier=tree(fixed)
    q={'carrier_vs_light_pairs':len(carrier.overlap(lamp)),'carrier_vs_hull_touch_or_cross':len(carrier.overlap(body))}
    for p in fixed:
        p[0].location.y+=.0001
    bpy.context.view_layer.update()
    q['carrier_vs_hull_after_0_1mm_aft']=len(tree(fixed).overlap(body))
    for p in fixed:p[0].location.y-=.0002
    bpy.context.view_layer.update()
    q['carrier_vs_hull_after_0_1mm_forward']=len(tree(fixed).overlap(body))
    print('SEAT',level,q)
    report[level]=q
assert all(m['carrier_vs_light_pairs']==m['carrier_vs_hull_after_0_1mm_aft']==0 and m['carrier_vs_hull_after_0_1mm_forward']>0 for m in report.values())
Path('qa/seat.json').write_text(json.dumps({'note':'Touching faces may report triangle pairs. Move the carrier 0.1 mm aft and forwards in fresh source trials. Hull and lantern remain unchanged.','fit':report,'dependencies':out['dependencies']},indent=2))

