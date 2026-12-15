"""Transient asymmetrical metre reference, deliberately excluded from delivery."""
import bpy,struct,tempfile,json,os
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as where:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 fn=os.path.join(where,'tmp.glb')
 marks={'+X':(1,0,0),'+Y':(0,2,0),'+Z':(0,0,3)}
 for n,(x,y,z) in marks.items():
  bpy.ops.mesh.primitive_cube_add(size=.05,location=(x,-z,y));bpy.context.object.name=n
 bpy.ops.export_scene.gltf(filepath=fn,export_yup=True)
 with open(fn,'rb') as f:
  f.seek(12);l,t=struct.unpack('<II',f.read(8));j=json.loads(f.read(l))
 nodes={node['name']:node['translation'] for node in j['nodes']}
 assert all(tuple(nodes[k])==v for k,v in marks.items())
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=fn)
 returned={k:[o.location.x,o.location.z,-o.location.y] for k in marks for o in [bpy.data.objects[k]]}
 assert nodes==returned
 (D/'qa'/'axis.json').write_text(json.dumps({'glTF_Y_up':nodes,'Blender_to_glTF_readback':returned,'note':'No Unity import. Markers exist only in a temporary fixture.'},indent=2))
