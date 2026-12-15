"""Extract geometry and animation directly from a new factory glTF import."""
import bpy,numpy as np,sys
from pathlib import Path
base=Path(__file__).resolve().parent.parent
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=str(base/'models/AGR-12.glb'))
ms=[o for o in sc.objects if o.type=='MESH']
vs=[];uv=[];rgb=[];ids=[]
for i,o in enumerate(ms):
    m=o.data
    for f in m.polygons:
        assert len(f.vertices)==3
        ids.append(i)
        vs.append([tuple(m.vertices[j].co)+(1.,) for j in f.vertices])
        uv.append([list(m.uv_layers.active.data[k].uv)for k in f.loop_indices])
        rgb.append([list(m.color_attributes.active_color.data[k].color)[:3] for k in f.loop_indices])
motion=[]
for f in range(1,242):
    sc.frame_set(f)
    motion.append([np.array(o.matrix_world) for o in ms])
dst=Path(sys.argv[sys.argv.index('--')+1])
np.savez(dst,geometry=vs,uv=uv,rgb=rgb,ids=ids,motion=motion)
print('MOTION',len(ids),len(motion),dst)
