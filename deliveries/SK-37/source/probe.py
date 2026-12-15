"""Recast known camera pixels against the original staged meshes. Blender 4.3.2."""
import bpy,json,hashlib,sys,os
from pathlib import Path
from mathutils import Vector as V
here=Path(__file__).resolve().parents[1];os.chdir(here)
base,helm,rig=[Path(s).resolve() for s in sys.argv[sys.argv.index('--')+1:]]
spec=json.loads(Path('qa/Cobalt.json').read_bytes())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.fps=30
def load(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==spec['verified_sources'][path.name]
    prev=set(sc.objects);bpy.ops.import_scene.gltf(filepath=str(path))
    return [o for o in sc.objects if o not in prev]
root=lambda a:next(o for o in a if not o.parent)
mast=load(rig/'SHP-04_Motion.glb');sail=load(rig/'SHP-05_Motion.glb')
root(sail).parent=next(o for o in mast if o.name=='SKT_Sail')
boat=load(base/'SK-01_LOD0.glb');wheel=load(helm/'SHP-09_LOD0.glb')
root(wheel).parent=next(o for o in boat if o.name=='SKT_Helm')
root(mast).parent=next(o for o in boat if o.name=='SKT_MastFoot')
sc.frame_set(1);bpy.context.view_layer.update()
def vec(a):return V((a[0],-a[2],a[1]))
deps=bpy.context.evaluated_depsgraph_get()
results={}
for view,params in spec['camera'].items():
    eye=vec(params['camera']);facing=(vec(params['target'])-eye).to_track_quat('-Z','Y')
    width,height=params['canvas'];W,H=(int(n*params['pct']/100) for n in (width,height))
    spacing={'Whole':3,'Crown':11,'Deck':9}[view]
    found={'crown_pane':[],'aged_frame':[],'lower_cabin':[]}
    lens=params['lens']
    # Blender AUTO landscape uses the default 36 mm physical sensor width.
    for y in range(spacing//2,H,spacing):
        for x in range(spacing//2,W,spacing):
            direction=facing @ V(((x+.5-W*.5)*36/W,(H*.5-y-.5)*36/W,-lens))
            ok,p,normal,face,obj,transform=sc.ray_cast(deps,eye,direction.normalized())
            if not ok or obj.name!='SHP-02_LOD0':continue
            ix=obj.data.polygons[face].material_index
            X,t,Y=p.x,.78-p.y,p.z
            if Y<2.745:found['lower_cabin'].append([x,y])
            elif Y>2.756 and ix==3 and abs(t)<1.987:found['crown_pane'].append([x,y])
            elif Y>2.756 and ix in (0,2) and abs(t)<1.919 and abs(X)<1.421 and X*X+(t+1.075)**2>.244**2:found['aged_frame'].append([x,y])
    print(view,W,H,{k:len(v) for k,v in found.items()})
    results[view]={'resolution':[W,H],'spacing_px':spacing,**found}
assert results['Whole']['crown_pane'] and results['Crown']['crown_pane'] and results['Deck']['lower_cabin']
Path('qa/probes.json').write_text(json.dumps(results,separators=(',',':')))

