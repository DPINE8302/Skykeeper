"""Conservative motion-independent walk envelope, concentric rotations with fixed origins.
For every point on a triangle, each convex bound (norm, height, depth) is no larger
than its max on the three vertices. A centered moving part is bounded by its sphere.
"""
from pathlib import Path
import bpy, json, math
from mathutils import Vector as V
D=Path(__file__).resolve().parents[1]
def run(file):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(file))
 bpy.context.view_layer.update();controls=[];fixed=[];movers=[];floor=[];triggers=[]
 centre=V((0,0,3.4));control=V((0,-2.17,1.164))
 for ob in bpy.context.scene.objects:
  if ob.type!='MESH':continue
  pts=[ob.matrix_world@v.co for v in ob.data.vertices]
  if ob.get('trigger'):triggers.append(ob.name);continue
  if ob.parent.name in ('Equator_X','Ecliptic_Y','Alidade_X'):
   assert (ob.parent.matrix_world.translation-centre).length<1e-5
   movers.extend(pts)
  elif ob.parent.name=='Control_Y':
   assert (ob.parent.matrix_world.translation-control).length<1e-5
   controls.extend(pts)
  else:
   for f in ob.data.polygons:
    fp=[pts[i] for i in f.vertices]
    if max(p.z for p in fp)<.034:floor.extend(fp)
    else:fixed.extend(fp)
 radial=lambda p:math.hypot(p[0],p[1])
 R=max((p-centre).length for p in movers)
 dial=max(radial(p-control) for p in controls)+2.17
 outer_radius=max(max(map(radial,fixed)),R,dial)
 depth=max(max(-p.y for p in fixed),R,dial)
 reach=2.80-depth-.32
 circle=3.45-outer_radius-.32
 clearance=.035-max(p.z for p in floor) if floor else None
 assert min(reach,circle)>.039 and (clearance is None or clearance>.001)
 return dict(file=file.name,excluded_nonblocking_triggers=triggers,rotating_max_sphere_m=R,control_max_horizontal_radius_m=dial,other_obstacle_max_radius_m=max(map(radial,fixed)),other_obstacle_max_depth_m=max(-p.y for p in fixed),max_combined_approach_depth_m=depth,radial_margin_m=circle,approach_margin_m=reach,floor_margin_m=clearance)
result=[run(f) for f in sorted((D/'glb').glob('*.glb'))]+[run(D/'collision'/'AST-01_COL.glb')]
(D/'qa'/'envelope.json').write_text(json.dumps(result,indent=2))
