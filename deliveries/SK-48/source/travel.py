"""Reimport visual and collision sets and sweep nested instrument axes on the actual triangles."""
import bpy,math,collections,json
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
from math import radians,cos,sin,pi
D=Path(__file__).resolve().parents[1]
def audit(f):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(f));bpy.context.view_layer.update()
 obs=bpy.data.objects;bob='08_'in f.stem;proxy='_COL'in f.stem
 A,B=('Swing_X','Trim_Y')if bob else('Azimuth_Y','Altitude_X')
 centre=V((0,0,0 if bob else 1.122));data=collections.defaultdict(lambda:([],[]));roles=collections.Counter()
 for obj in obs:
  if obj.type!='MESH':continue
  if proxy:
   assert obj.parent.name==obj['sourceSocket']and bool(obj['trigger'])==(obj['proxy']=='Trigger')
   roles[obj['proxy']]+=1
   if obj['trigger']:continue
  v,t=data[obj.parent.name];st=len(v)
  v.extend((obj.matrix_world@p.co)-centre for p in obj.data.vertices)
  t.extend(tuple(st+i for i in face.vertices)for face in obj.data.polygons)
 def tree(k,rotation):
  v,t=data[k];return BVHTree.FromPolygons([rotation@p for p in v],t,all_triangles=True)
 assert set(data)=={f.stem,A,B}
 assert obs[B].parent==obs[A] and obs[A].parent==obs[f.stem]
 assert (obs[A].matrix_world.translation-centre).length<1.e-6
 if not proxy:assert (obs['Sight_Centre'].matrix_world.translation-centre).length<1.e-6
 if not proxy and not bob:
  near,far=[obs[key].matrix_world.translation-centre for key in ('Sight_Near','Sight_Far')]
  assert abs((near-far).length-.356)<1.e-6
 if not proxy and bob:
  tip=obs['Tip'].matrix_world.translation-centre
  assert abs(tip.length-.266)<1.e-6
 I=Matrix.Identity(3);fixed=tree(f.stem,I);parent0=tree(A,I)
 failures=[];blocked=[];checks=0;chords=0;drift=0;dz=0;rise=0;reach=0
 def test(label,angle,x,y):
  nonlocal checks
  checks+=1
  if x.overlap(y):failures.append([label,angle])
 poses=[i*.25 for i in range(-56,57)] if bob else list(range(360))
 for i in poses:
  r=Matrix.Rotation(radians(i),3,'X'if bob else'Z');a=tree(A,r)
  test('fixed:primary',i,a,fixed)
  test('fixed:secondary at relative zero',i,tree(B,r),fixed)
  if bob and not proxy:
   rt=r@tip;dz=max(dz,abs(rt.y));rise=max(rise,rt.z-tip.z);drift=max(drift,abs(rt.length-tip.length))
  if not bob and not proxy:
   reach=max(reach,(r@(obs['Heading_Index'].matrix_world.translation-centre)).xy.length)
 relative=list(range(360))if bob else list(range(61))
 for j in relative:
  r=Matrix.Rotation(radians(j),3,'Z'if bob else'X');child=tree(B,r)
  test('primary:secondary',j,parent0,child)
  test('fixed:secondary at parent zero',j,fixed,child)
  if not bob:
   if not proxy:drift=max(drift,((r@near+r@far)*.5).length)
   for n in range(9):
    x=0 if not n else .145*cos(n*pi/4);z=0 if not n else .145*sin(n*pi/4)
    origin=r@V((x,-.630,z));direction=r@V((0,1,0))
    if any(obj.ray_cast(origin,direction,1.260)[0]is not None for obj in [fixed,parent0,child]):blocked.append([j,n])
    chords+=1
 result=dict(file=f.name,primary_samples=len(poses),secondary_samples=len(relative),pair_tests=checks,contacts=len(failures),first_hits=failures[:2],sight_chords=chords,blocked=len(blocked),first_blocked=blocked[:2],roles=roles)
 if not proxy:result.update(drift=drift,tip_swing_abs_z=dz if bob else None,tip_rise=rise if bob else None,heading_radius=None if bob else reach)
 print(result,flush=True);return result
rows=[audit(f)for f in sorted((D/'glb').glob('*.glb'))+sorted((D/'collision').glob('*.glb'))]
(D/'qa'/'travel.json').write_text(json.dumps(rows,indent=2))
assert len(rows)==8 and not any(x['contacts']or x['blocked']for x in rows)
