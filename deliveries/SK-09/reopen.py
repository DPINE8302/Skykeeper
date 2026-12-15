"""Open all project sources from disk and confirm packed maps, floor contacts, per-LOD motion clearance."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from validate import *
reports=[]
for path in sorted((ROOT/'out').glob('*.blend')):
 bpy.ops.wm.open_mainfile(filepath=str(path))
 meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
 used=[im for im in bpy.data.images if im.users and im.source=='FILE']
 assert used and all(i.packed_file for i in used)
 reports.append(dict(file=path.name,meshes=len(meshes),packedMapCount=len(used)))
stats=[]
for i in range(3):
 clean();o=import_model('AGR-04',i);bpy.context.view_layer.update()
 support,_=extract(bpy.data.objects['PineTrestles'])
 slots=[]
 for s in (-1,1):
  for d in (-1,1):
   sec=support[(support[:,0]*s>.4)&(support[:,1]*d>.15)]
   h=float(min(sec[:,2]));assert abs(h)<1e-5;slots.append(round(h,5))
 desk=bvh(*extract(bpy.data.objects['WorkSurface']))
 seat=bpy.data.objects['SOCKET_Lamp'].matrix_world.translation.copy()
 v=desk.ray_cast((seat.x,seat.y,1.3),(0,0,-1.))[0]
 assert v is not None and abs(v.z-seat.z)<1e-5
 slide=drawer_fit()
 stats.append(dict(lod=i,feet=slots,lampSurface=round(v.z,5),slide=slide))
(ROOT/'review/reopen.json').write_text(json.dumps(dict(sources=reports,bench=stats),indent=2))

