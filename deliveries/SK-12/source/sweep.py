"""Moonreach calibration: direct GLB import. All angular comparisons are offline geometry tests."""
from pathlib import Path
import bpy,json,math,sys
from math import pi,sin,cos,radians
from mathutils import Vector as V,Matrix as M
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1]
def tre(data,xf):
 points,fc=data
 return BVHTree.FromPolygons([xf@p for p in points],fc,all_triangles=True)
def yes(o):
 return ([v.co.copy() for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
def run(l):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(D/'glb'/f'AST-01_LOD{l}.glb'));bpy.context.view_layer.update()
 objects=bpy.data.objects
 def obj(s):return next(o for o in objects if o.name.startswith(s))
 fixed=obj('Fixed | meridian');stand=obj('Fixed | mosaic');dial=obj('Dial');rings=[obj(f'Ring {i}') for i in range(1,4)]
 sight=objects['Sight_Centre'].matrix_world.translation
 assert (sight-V((0,0,3.40))).length<1e-5
 for k in ['Equator_X','Ecliptic_Y','Alidade_X']:assert (objects[k].matrix_world.translation-sight).length<1e-5
 assert ((objects['Sight_Front'].matrix_world.translation+objects['Sight_Back'].matrix_world.translation)/2-sight).length<1e-5
 rest=tre(yes(fixed),fixed.matrix_world);seat=tre(yes(stand),stand.matrix_world)
 verts,faces=yes(stand)
 wall=tre((verts,[face for face in faces if max(verts[i].z for i in face)>.04]),stand.matrix_world)
 wheel=yes(dial);data=[yes(o)for o in rings]
 # Horizontal route capsule proxy, 0.32 m radius, 1.8 m high; sample centreline to all meshes.
 upright=[V((3.45*sin(radians(a)),-3.45*cos(radians(a)),y)) for a in range(0,360,5) for y in (.355,.78,1.2,1.515)]
 access=[V((0,-z,y)) for z in [3.45-i*.05 for i in range(14)] for y in (.355,.78,1.2,1.515)]
 reach=objects['Socket_Use'].matrix_world.translation;hand=V((0,-2.8,1.1))
 routeclear=min(min(rest.find_nearest(p)[3],seat.find_nearest(p)[3]) for p in upright+access)-.32
 margin=min(min(rest.find_nearest(p)[3],wall.find_nearest(p)[3]) for p in upright+access)-.32
 measurements=[]
 for j in range(73):
  a=5*j
  q=M.Translation(sight)@M.Rotation(radians(a+63),4,'X')
  r=q@M.Rotation(radians(56-a*5),4,'Z')
  t=r@M.Rotation(radians(7*a-41),4,'X')
  drv=M.Translation(dial.matrix_world.translation)@M.Rotation(radians(a),4,'Z')
  ts=[tre(d,xf) for d,xf in zip(data,(q,r,t))]
  ctl=tre(wheel,drv)
  pairs={'baseDial':len(seat.overlap(ctl)),'outerDial':len(rest.overlap(ctl))}
  for k,geom in enumerate(ts):
   for i,ob in enumerate([rest,seat,ctl]+ts[:k]):
    name=['outer','stand','dial','ring1','ring2'][i]
    pairs['ring'+str(k+1)+'-'+name]=len(geom.overlap(ob))
  if j%12==0:
   gap=min(tree.find_nearest(p)[3] for p in upright+access for tree in ts+[ctl])-.32
   routeclear=min(routeclear,gap);margin=min(margin,gap)
  measurements.append(dict(step=a,crossings={k:v for k,v in pairs.items() if v}))
 return dict(lod=l,angular_samples=len(measurements),axis=[0,3.4,0],reach_m=round((hand-reach).length,5),route_samples_per_phase=len(upright+access),route_phases=7,min_sampled_margin_m=round(routeclear,5),above_floor_obstacle_margin=round(margin,5),pairs_per_pose=len(pairs),failures=[p for p in measurements if p['crossings']])
r=[]
for l in range(3):
 a=run(l);print('RESULT',str(a)[:370],flush=True);r.append(a)
(D/'qa'/'travel.json').write_text(json.dumps(r,indent=1))
