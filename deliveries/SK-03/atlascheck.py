"""Fresh-import the one-material set and numerically compare each master export."""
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
 for fn in sorted((ROOT/'out/atlas').glob('AGR-0*.glb')):
  clean();src=arrangement(import_atlas(ROOT/'out'/fn.name))
  clean();runtime=arrangement(import_atlas(fn))
  assert set(src)==set(runtime)
  j,n=raw(fn);assert j['mapCount']==2 and len(j['materialIDs'])==1
  error=0.
  for k in src:
   assert len(runtime[k])==len(src[k])
   def ordered(verts):
    return verts[np.lexsort(verts.T)]
   error=max(error,float(np.max(np.abs(ordered(runtime[k])-ordered(src[k])))))
  assert error<1e-6
  report.append(dict(file=fn.name,triangles=sum(len(v)//3 for v in src.values()),maxVertexError=error,materials=j['materialIDs'],sha256=j['sha256']))
 (ROOT/'review/atlas-import.json').write_text(json.dumps(report,indent=2))
def shot():
 clean();sc=stage_lights()
 for i,p,deg in [(1,(-.32,.08,0),3),(2,(-1.253,-.981,0),15),(3,(1.25,.27,0),-14)]:
  model=import_atlas(ROOT/f'out/atlas/AGR-{i:02d}_LOD0.glb')
  model.location=p;model.rotation_euler.z=radians(deg)
 camera=bpy.data.cameras.new('Lens');o=bpy.data.objects.new('Lens',camera);bpy.context.collection.objects.link(o);sc.camera=o
 o.data.type='PERSP';o.data.lens=50;d=V((-.10,0,1.09));o.location=V((2.44,-5.96,2.85));o.rotation_euler=(d-o.location).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=str(ROOT/'review/Perspective.png');sc.render.resolution_x=1120;sc.render.resolution_y=874;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.cycles.samples=20
 bpy.ops.render.render(write_still=True)
if __name__=='__main__':verify();shot()
