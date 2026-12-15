"""Cloud mesh and proxy import, separate full relative turns on Z; daylight line proof."""
from pathlib import Path
from mathutils import Matrix as M,Vector as V
from mathutils.bvhtree import BVHTree
import bpy,math,json,collections
from math import radians,cos,sin,pi
D=Path(__file__).resolve().parents[1]
def audit(f):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(f));bpy.context.view_layer.update()
 obs=bpy.data.objects;slit='07_'in f.stem;proxy='_COL'in f.stem
 A,B=('Halo_Z','Witness_Z')if slit else ('Sector_Z','Fine_Z')
 data=collections.defaultdict(lambda:([],[]));roles=collections.Counter()
 for o in obs:
  if o.type!='MESH':continue
  if proxy:
   assert o.parent.name==o['sourceSocket']and bool(o['trigger'])==(o['proxy']=='Trigger')
   roles[o['proxy']]+=1
   if o['trigger']:continue
  v,q=data[o.parent.name];st=len(v);v.extend(o.matrix_world@p.co for p in o.data.vertices);q.extend(tuple(st+i for i in face.vertices)for face in o.data.polygons)
 def tree(name,deg):
  pts,tri=data[name];mat=M.Rotation(radians(deg),4,'Y')
  return BVHTree.FromPolygons([mat@p for p in pts],tri,all_triangles=True)
 assert set(data)=={f.stem,A,B}
 for key in [A,B]+([]if proxy else ['Sight_Centre']):
  q=obs[key].matrix_world.translation;assert math.hypot(q.x,q.z)<1e-6
 fixed=tree(f.stem,0);zero=tree(A,0);hits=[];blocked=[];checks=0
 points=[(0,0)]+[(.011*cos(i*pi/8),.011*sin(i*pi/8))for i in range(16)]
 if slit:points+=[(x,s*y)for x in [-.012,0,.012]for s in [-1,1]for y in [.16,.24,.47,.69,.92,1.125]]
 for k in range(360):
  a=tree(A,k);b=tree(B,k)
  q=[len(a.overlap(fixed)),len(b.overlap(fixed)),len(b.overlap(zero))]
  if max(q):hits.append([k,q])
  for x,y in points:
   ray=(V((x,-.33,y)),V((0,1,0)),.66)
   if any(group.ray_cast(*ray)[0]is not None for group in (fixed,a,b)):blocked.append([k,x,y])
   checks+=1
 result=dict(file=f.name,pair_tests=1080,contact_poses=len(hits),first_hits=hits[:2],axis_tolerance=1e-6,points_per_turn=len(points),chords=checks,blocked=len(blocked),first_blocks=blocked[:2],roles=roles)
 print(result,flush=True);return result
rows=[audit(f)for f in sorted((D/'glb').glob('*.glb'))+sorted((D/'collision').glob('*.glb'))]
(D/'qa'/'travel.json').write_text(json.dumps(rows,indent=1))
assert len(rows)==8 and not any(x['blocked']or x['contact_poses']for x in rows)
