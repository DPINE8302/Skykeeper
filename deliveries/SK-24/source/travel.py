"""Fresh import inspection. Rigid movements only; no site or engine changes."""
from pathlib import Path
import bpy,json,math
from mathutils import Matrix as M,Vector as V
from mathutils.bvhtree import BVHTree
from math import radians,cos,sin,pi
D=Path(__file__).resolve().parents[1]
def travel(f,proxy=False):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(f));bpy.context.view_layer.update()
 obs=bpy.data.objects;C=obs['Altitude_X'].matrix_world.translation
 Q=obs['Vernier_X'].matrix_world.translation
 assert (C-V((0,0,1.86))).length<1e-6 and (Q-V((.638,.072,1.307))).length<1e-6
 def raw(parent):
  v=[];tri=[]
  for o in obs[parent].children:
   if o.type!='MESH' or o.get('trigger'):continue
   first=len(v);v.extend(o.matrix_local@p.co for p in o.data.vertices)
   tri.extend(tuple(first+i for i in face.vertices)for face in o.data.polygons)
  assert v;return v,tri
 def tree(data,xf):
  return BVHTree.FromPolygons([xf@p for p in data[0]],data[1],all_triangles=True)
 stone=raw(f.stem);yoke=raw('Azimuth_Y');tube=raw('Altitude_X');hand=raw('Vernier_X')
 base=tree(stone,M.Identity(4));fork=tree(yoke,M.Identity(4))
 bad=[];maximum=0;minimum=4;radius=0;near=10;hood=10;dev=0
 handpos=V((1.28,.072,1.307))
 gap=min(base.find_nearest(handpos)[3],fork.find_nearest(handpos)[3])
 if not proxy:
  assert (obs['Sight_Centre'].matrix_world.translation-C).length<1e-7
  fore=obs['Sight_Front'].matrix_local.translation;aft=obs['Sight_Ocular'].matrix_local.translation
  assert (fore+aft).length<1e-7 and abs((fore-aft).length-3)<1e-6
 for k in range(89):
  a=-8+k*.5
  transform=M.Translation(C)@M.Rotation(-radians(a),4,'X')
  a1=tree(tube,transform);b1=tree(hand,M.Translation(Q)@M.Rotation(radians(7*k),4,'X'))
  hits=[len(x.overlap(y))for x,y in [(a1,base),(a1,fork),(a1,b1),(b1,base),(b1,fork)]]
  if max(hits):bad.append(dict(angle=a,hits=hits))
  pts=[transform@p for p in tube[0]]
  maximum=max(maximum,max(p.z for p in pts));minimum=min(minimum,min(p.z for p in pts))
  radius=max(radius,max(math.hypot(p.x,p.y)for p in pts))
  gap=min(gap,a1.find_nearest(handpos)[3],b1.find_nearest(handpos)[3])
  if not proxy:
   # Sparse surface sample; geometric bounds are checked separately.
   hood=min(hood,min(fork.find_nearest(transform@p)[3]for p in tube[0][::5] if -p.y>1.225))
   near=min(near,min(fork.find_nearest(p)[3]for p in pts[::9]))
   dev=max(dev,((transform@fore+transform@aft)*.5-C).length)
 # Verify a full pan of the cradle against the stone, and one turn of the control against its hub.
 for k in range(360):
  wheel=tree(hand,M.Translation(Q)@M.Rotation(radians(k),4,'X'))
  if wheel.overlap(fork):bad.append(dict(wheel=k))
  turn=tree(yoke,M.Rotation(radians(k),4,'Z'))
  if turn.overlap(base):bad.append(dict(yaw=k))
 return dict(file=f.name,sky_elevation_deg=[-8,36],altitude_poses=89,angle_step_deg=.5,control_angles=360,azimuth_angles=360,group_pair_checks=89*5+720,failed_poses=len(bad),first=bad[:4],tube_y_sampled=[minimum,maximum],tube_pan_radius_sampled=radius,nearest_control_station_point_gap_m=gap,hood_sample_to_fork_m=hood if not proxy else None,tube_sample_to_fork_m=near if not proxy else None,sight_midpoint_residual_m=dev if not proxy else None)
if __name__=='__main__':
 rows=[]
 for f in sorted((D/'glb').glob('*.glb')):
  z=travel(f);print(z,flush=True);rows.append(z)
 (D/'qa'/'travel.json').write_text(json.dumps(rows,indent=2))
 assert len(rows)==3 and not any(r['failed_poses']for r in rows)
