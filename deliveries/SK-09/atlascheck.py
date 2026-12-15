"""Fresh-import the shared-material set and numerically compare each master export."""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from validate import *
def import_atlas(fn):
 bpy.ops.import_scene.gltf(filepath=str(fn),import_pack_images=True)
 root=next(o for o in bpy.context.selected_objects if not o.parent)
 root.rotation_mode='XYZ';return root
def arrangement(root):
 bpy.context.view_layer.update()
 return {o.name:np.array([o.matrix_world@o.data.vertices[k].co for face in o.data.polygons for k in face.vertices]) for o in root.children_recursive if o.type=='MESH'}
def verify():
 report=[]
 for fn in sorted((ROOT/'out/atlas').glob('*-*_LOD*.glb')):
  clean();src=arrangement(import_atlas(ROOT/'out'/fn.name))
  clean();runtime=arrangement(import_atlas(fn))
  assert set(src)==set(runtime)
  j,n=raw(fn);assert j['mapCount']==2 and 1<=len(j['materialIDs'])<=3
  error=0.
  for k in src:
   assert len(runtime[k])==len(src[k])
   def ordered(verts):
    return verts[np.lexsort(verts.T)]
   error=max(error,float(np.max(np.abs(ordered(runtime[k])-ordered(src[k])))))
  assert error<1e-6
  assert len(j['materialIDs']) == (1 if fn.name.startswith('AGR') else 2 if 'LOD2' in fn.name else 3)
  if fn.name.startswith('LMP-'):
   lamp_fit(j,n)
  report.append(dict(file=fn.name,triangles=sum(len(v)//3 for v in src.values()),maxVertexError=error,materials=j['materialIDs'],sha256=j['sha256']))
 (ROOT/'review/atlas-import.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':verify()

