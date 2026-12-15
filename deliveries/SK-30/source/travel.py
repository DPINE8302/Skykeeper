"""All group pairs, GLB reimports. Shared concentric Y axis makes a relative angle sweep sufficient."""
from pathlib import Path
import bpy,json,collections,math,itertools
from math import radians,sin,cos
from mathutils import Matrix as M,Vector as V
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1]
exec((D/'source'/'orbits.py').read_text())
def audit(path):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(path));bpy.context.view_layer.update()
 obs=bpy.data.objects;proxy='_COL'in path.name;roles=collections.Counter()
 data=collections.defaultdict(lambda:([],[]))
 for obj in obs:
  if obj.type!='MESH':continue
  if proxy:
   assert obj.parent.name==obj['sourceSocket'] and bool(obj.get('trigger'))==(obj['proxy']=='Trigger')
   roles[obj['proxy']]+=1
   if obj['trigger']:continue
  pts,tri=data[obj.parent.name];start=len(pts)
  pts.extend(obj.matrix_world@x.co for x in obj.data.vertices)
  tri.extend(tuple(k+start for k in q.vertices)for q in obj.data.polygons)
 keys=[path.stem]+[p[0] for p in paths]+[reader]
 assert set(keys)==set(data)
 if not proxy:
  assert (obs['Sight_Centre'].matrix_world.translation-V((0,0,star_h))).length<1e-6
  for name,r,h,y,R,a in paths:
   assert (obs['Centre_'+name[:-2]].matrix_world.translation-V((r*sin(radians(a)),-r*cos(radians(a)),y))).length<1e-6
 def tree(k,rot):
  q,t=data[k];return BVHTree.FromPolygons([rot@v for v in q],t,all_triangles=True)
 atzero={k:tree(k,M.Identity(4))for k in keys};hits=[]
 rays=[];cold=[];sight=[]
 def vis(cast,angle,observer,aim,exclude=()):
  eye=V((0,-observer,1.612));q=V((sin(radians(angle))*aim[0],-cos(radians(angle))*aim[0],aim[1]))
  v=q-eye
  return not any(t.ray_cast(eye,v.normalized(),v.length-.0004)[0] is not None for k,t in cast.items()if k not in exclude)
 # Movement phases independent; test every integer relative orientation between each pair.
 for a in range(360):
  rot=M.Rotation(radians(a),4,'Z')
  pose={k:tree(k,rot)if k!=keys[0]else atzero[k] for k in keys}
  for j,k in enumerate(keys[1:],1):
   for p in keys[:j]:
    if atzero[p].overlap(pose[k]):hits.append((a,p,k))
  if not proxy:
   # Fixed observation point, parked pointer. Cast to front index point and gilt 00 ring lip.
   rays.append(vis(pose,0,1.115,(.613,.861),[reader]))
   cold.append(all(vis(pose,v,1.115,(.64459,.821),[reader])for v in [-.895,.895]))
   # Distinct test: rotate the index past the parked orbits.
   sight.append(vis(atzero,a,1.115,(.613,.861),[reader]))
 def clear(samples):
  if not samples or not samples[0]:return None
  def end(s):return next((x-1 for x in range(1,181)if not samples[s*x]),180)
  return [-end(-1),end(1)]
 return dict(file=path.name,rotation_axes=keys[1:],pairs_per_step=10,group_pair_tests=3600,contacts=len(hits),first_contacts=hits[:4],proxy_roles=roles,front_index_ray_clear_of_individual_orbit_and_fixed_geometry=sum(rays)if rays else None,front_00_cap_pair_ray_clear=sum(cold)if cold else None,near_index_ray_range_parked_orbits=clear(sight),near_index_ray_count_parked_orbits=sum(sight)if sight else None)
rows=[]
for path in sorted((D/'glb').glob('*.glb'))+list((D/'collision').glob('*.glb')):
 rec=audit(path);rows.append(rec);print(rec,flush=True)
(D/'qa'/'travel.json').write_text(json.dumps(rows,indent=2))
assert len(rows)==4 and not any(r['contacts']for r in rows)
