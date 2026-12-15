import bpy,math,json,sys,bmesh
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parents[1]
def scene(path):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(path))
 bpy.context.view_layer.update()
def native(p):return [round(float(v),6) for v in (p.x,p.z,-p.y)]
def verify(path):
 scene(path)
 objs=list(bpy.context.scene.objects)
 mesh=[o for o in objs if o.type=='MESH']; P=[native(o.matrix_world @ v.co) for o in mesh for v in o.data.vertices]
 extents=[[min(q),max(q)] for q in zip(*P)]
 uv_missing=sum(not len(o.data.uv_layers) for o in mesh)
 ng=0;deg=0;uvdeg=0
 for o in mesh:
  m=o.data
  ng+=sum(v.normal.length<.95 for v in m.vertices)
  deg+=sum(f.area<1e-10 for f in m.polygons)
  if m.uv_layers:
   for f in m.polygons:
    a,b,c=[m.uv_layers[0].data[i].uv for i in f.loop_indices]
    if abs((b-a).cross(c-a))<1e-11:uvdeg+=1
 return dict(file=path.name,bounds=extents,dimensions=[round(h-l,5) for l,h in extents],triangles=sum(len(o.data.polygons) for o in mesh),meshes=[o.name for o in mesh],nodes={o.name:native(o.matrix_world.translation) for o in objs if o.type=='EMPTY'},missingUV=uv_missing,degenerateFaces=deg,zeroAreaUV=uvdeg,badNormals=ng,images=len(bpy.data.images),missingImages=[i.name for i in bpy.data.images if not all(i.size) or not i.has_data or not i.packed_file])
reports=[verify(p) for p in sorted((D/'glb').glob('OPT-*_LOD*.glb'))]
(D/'qa'/'reimport.json').write_text(json.dumps(reports,indent=2))
print(json.dumps(reports))
