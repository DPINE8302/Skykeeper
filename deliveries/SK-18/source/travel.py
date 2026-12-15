"""Index independent turning components directly on clean GLB local poses, Blender space."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
from math import radians,cos,sin,pi
D=Path(__file__).resolve().parents[1]
def go(file):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(file));bpy.context.view_layer.update()
 objects=bpy.data.objects
 moon=file.name.startswith('AST-05')
 tag=file.name[0:6];idx=file.stem[-1]
 P=objects['Sight_Centre'].matrix_world.translation
 axis=objects['Moon_Z' if moon else 'Index_Z']
 reading=objects['Reader_Z' if moon else 'Adjust_Z']
 assert (axis.matrix_world.translation-P).length<1.e-6
 centres=[P,reading.matrix_local.translation]
 if moon:assert centres[1].length<1e-6
 def rot(angle):return M.Rotation(-radians(angle),4,'Y')
 def geom(group):
  o=next(k for k in group.children if k.type=='MESH')
  return [o.matrix_local@q.co for q in o.data.vertices],[tuple(t.vertices)for t in o.data.polygons]
 def tree(data,xf):
  points,faces=data
  return BVHTree.FromPolygons([xf@q for q in points],faces,all_triangles=True)
 fixed=geom(objects[file.stem]);body=tree(fixed,M.Identity(4));plate=geom(axis);hand=geom(reading)
 F=M.Translation(P);wheel=M.Translation(centres[1])
 rows=[];pairs=0;fail=[]
 for k in range(360):
  # 1-degree samples, triangular wave on the limited index; separate wheel full revolution.
  a=k if moon else (40-abs(k%160-80))
  b=7*k if moon else k
  X=F@rot(a);Y=F@rot(b) if moon else X@wheel@rot(b)
  m=tree(plate,X);t=tree(hand,Y)
  hits=[len(m.overlap(body)),len(t.overlap(body)),len(m.overlap(t))]
  if max(hits):fail.append([k,a,b,hits])
  rows.append((a,b%360));pairs+=3
 # Min distance on alignment markers. Rest angle is the active first frame, not a required answer.
 if moon:
  angles=[i*45 for i in range(8)]
  residual=max((rot(a)@V((.183*sin(radians(a)),0,.183*cos(radians(a))))-V((0,0,.183))).length for a in angles)
  zero=objects['Phase_Full'].matrix_local.translation
  assert (rot(180)@zero-V((0,-.013,.183))).length<1.e-5
 else:
  angles=list(range(-40,41,2))
  mark=objects['Needle_Tip'].matrix_local.translation
  residual=max((rot(a)@mark-V((.226*sin(radians(a)),-.014,-.226*cos(radians(a))))).length for a in angles)
  z=objects['Reading_Zero'].matrix_world.translation-P
  q=rot(-40)@mark;assert abs(z.x*q.z-z.z*q.x)<1e-6
 assert residual<1.e-6
 return dict(name=file.name,main_axis_values=len(set(x[0]for x in rows)),secondary_axis_values=len(set(x[1]for x in rows)),poses=len(rows),pairs=pairs,contacts=len(fail),first_failures=fail[:3],readout_checks=len(angles),readout_residual_m=round(residual,9))
r=[]
for f in sorted((D/'glb').glob('*.glb')):
 q=go(f);print(q,flush=True);r.append(q)
(D/'qa'/'travel.json').write_text(json.dumps(r,indent=2))
assert len(r)==6 and all(not x['contacts'] for x in r)
