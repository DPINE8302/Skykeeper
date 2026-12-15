"""Reimport all 8 GLBs; check independent motion and alignment of the two ceremonial sight windows."""
from pathlib import Path
import bpy,math,json,collections
from mathutils import Matrix as M,Vector as V
from mathutils.bvhtree import BVHTree
from math import radians,sin,cos
D=Path(__file__).resolve().parents[1]
def audit(f):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(f));bpy.context.view_layer.update()
 obs=bpy.data.objects;disc='04_'in f.stem;proxy='_COL'in f.stem
 A,B=('Sky_Z','Cursor_Z')if disc else ('Scale_Y','Bridge_Y')
 data=collections.defaultdict(lambda:([],[]));roles=collections.Counter()
 for o in obs:
  if o.type!='MESH':continue
  if proxy:
   assert o.parent.name==o['sourceSocket']and bool(o['trigger'])==(o['proxy']=='Trigger')
   roles[o['proxy']]+=1
   if o['trigger']:continue
  v,q=data[o.parent.name];st=len(v);v.extend(o.matrix_world@p.co for p in o.data.vertices);q.extend(tuple(st+i for i in face.vertices)for face in o.data.polygons)
 def tree(name,mat):
  pts,tri=data[name];return BVHTree.FromPolygons([mat@p for p in pts],tri,all_triangles=True)
 def R(a):return M.Rotation((-1 if disc else 1)*radians(a),4,'Y'if disc else'Z')
 def onaxis(q):return math.hypot(q.x,q.z if disc else q.y)
 assert set(data)=={f.stem,A,B}
 for key in [A,B]+([]if proxy else ['Sight_Centre']):assert onaxis(obs[key].matrix_world.translation)<1e-6
 fixed=tree(f.stem,R(0));zero=tree(A,R(0));hits=[];blocked=[];maxerr=0
 if not proxy and not disc:
  near,far,C=[obs[n].matrix_world.translation for n in ('Sight_Near','Sight_Far','Sight_Centre')]
  assert abs((near-far).length-.328)<1e-6
 for k in range(360):
  T=R(k);a=tree(A,T);b=tree(B,T)
  # Pairwise relative sweep, plus both individual rotations versus fixed shaft.
  q=[len(a.overlap(fixed)),len(b.overlap(fixed)),len(b.overlap(zero))]
  if max(q):hits.append([k,q])
  if not disc:
   if not proxy:maxerr=max(maxerr,((T@near+T@far)*.5-C).length)
   # Check the centre and eight points on an 18 mm radius circle along the open chord.
   for j in range(9):
    x=0 if not j else .018*cos(j*math.pi/4);z=.257 if not j else .257+.018*sin(j*math.pi/4)
    start=T@V((x,-.56,z));direction=T@V((0,1,0))
    if any(obj.ray_cast(start,direction,1.12)[0] is not None for obj in [b,zero,fixed]):blocked.append([k,j])
 return dict(file=f.name,pair_tests=1080,contact_poses=len(hits),first_hits=hits[:2],axis_tolerance=1e-6,window_chords=0 if disc else 3240,blocked_chords=len(blocked),first_blocks=blocked[:2],max_sight_midpoint_error=maxerr if not disc and not proxy else None,roles=roles)
rows=[]
for f in sorted((D/'glb').glob('*.glb'))+sorted((D/'collision').glob('*.glb')):
 r=audit(f);rows.append(r);print(r,flush=True)
(D/'qa'/'travel.json').write_text(json.dumps(rows,indent=1))
assert len(rows)==8 and not any(x['blocked_chords']or x['contact_poses']for x in rows)
