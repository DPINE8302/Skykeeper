"""SK-45 basin, footwear and hanging cord checks from clean Blender imports."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from validate import *
P=ROOT/'review'
def setup(L=0):
 clean();s=import_model('HOM-04',L);c=import_model('HOM-05',L);h=import_model('HOM-06',L);bpy.context.view_layer.update()
 return s,c,h
def aggregate(obj,skip=()):
 rows=[extract(o) for o in obj.children_recursive if o.type=='MESH' and o.name not in skip]
 return np.vstack([v for v,f in rows]),np.vstack([f+sum(len(z[0]) for z in rows[:i]) for i,(v,f) in enumerate(rows)])

# (parent, clip, hand sockets, forward distance & lift in metres)
motion=[
 (0,'CarryBasin',['GRIP_Basin_Left','GRIP_Basin_Right'],[(0,0),(0,.155),(.365,.155)]),
 (0,'WashBar',['GRIP_Bar'],[(0,0),(0,.080),(.257,.080)]),
 (1,'Move_StormBoot_L',['GRIP_StormBoot_L'],[(0,0),(0,.008),(.470,.008),(.470,.542)]),
 (1,'Move_StormBoot_R',['GRIP_StormBoot_R'],[(0,0),(0,.008),(.470,.008),(.470,.542)]),
 (2,'ReleaseLoop',['GRIP_Loop'],[(0,0),(0,.031),(.215,.031),(.215,-.26)])]
def states(points):
 return np.vstack([np.linspace(a,b,math.ceil(math.dist(a,b)/.005)+1)[1:] for a,b in zip(points,points[1:])])
def mover(obj):return extract(obj) if obj.type=='MESH' else aggregate(obj)
def test(L):
 roots=setup(L);checks=[];hits=grip=steps=0;maximum=0.
 for key,name,sockets,points in motion:
  obj=bpy.data.objects[name];whole=roots[key];v,f=mover(obj)
  static,b=aggregate(whole,[o.name for o in [obj]+list(obj.children_recursive)])
  tree=bvh(static,b);approach=0;h=0;count=0;maxReach=0.
  seating=[]
  # Exclude intended seat contact at rest and check that the pieces are actually supported.
  if key<2:
   low=v[v[:,2]<v[:,2].min()+.00001]
   for x in low:
    pt,n,_,_=tree.ray_cast(x+[0,0,.001],-Z,.009)
    if pt and abs(pt.z-x[2])<.00001:seating.append(rounded(pt))
   assert len(seating)>=2,(name,len(seating))
  else:
   assert not tree.overlap(bvh(v,f))
  for p,z in states(points):
   delta=V((0,-p,z));shifted=bvh(v+np.asarray(delta),f)
   nh=len(tree.overlap(shifted));h+=nh;steps+=1
   if nh and h<=nh:print("FIT overlap",name,p,z,nh)
   for socket in sockets:
    point=bpy.data.objects[socket].matrix_world.translation.copy()+delta
    if key==0:
     if name=='CarryBasin':start=V((-.123+.228*(1 if point.x>0 else -1),-.921-p*.40,1.144+z))
     else:start=V((point.x,-.925-p*.38,1.042+z))
    elif key==1:
     start=V((point.x,-.828-p*.76,.406+z))
    else:start=V((point.x,-.987-p*.65,1.398+z))
    line=point-start
    if tree.ray_cast(start,line.normalized(),line.length)[0] is not None:approach+=1
    maxReach=max(maxReach,line.length);count+=1
  print('FIT',L,name,len(states(points)),len(seating),'hits',h,'rays',count,approach,maxReach,flush=True)
  checks.append(dict(moving=name,positions=len(states(points)),hits=h,probes=count,obstructed=approach,maxReachM=round(maxReach,6),seatPoints=len(seating),waypoints=points))
  hits+=h+approach;grip+=count;maximum=max(maximum,maxReach)
 # Basin: 200 mm clear, not just a dish decal. Stop above the raised glaze mark.
 below=bvh(*aggregate(roots[0]))
 for a in np.linspace(0,tau,32,endpoint=False):
  pos=V((-.123+.10*cos(a),-.328+.10*sin(a),1.08))
  assert not below.ray_cast(pos,-Z,.260)[0]
 # Empty floor clearance. Monolithic collision boxes are guides, not physics objects.
 for ob in roots:
  points=aggregate(ob)[0];assert abs(points[:,1].max())<1e-5 and abs(points[:,2].min())<1e-5
 return dict(lod=L,checks=checks,hits=hits,grip=grip,positions=steps,maxReachM=round(maximum,6))
if __name__=='__main__':
 rows=[test(i) for i in range(3)]
 assert all(not a['hits'] and a['maxReachM']<.65 for a in rows)
 (P/'service.json').write_text(json.dumps(dict(stats=rows,method="Single moving item, static imported fixtures. Sample spacing ≤5 mm; exclude deliberate seated contact and verify bearing separately. Each waypoint is forward travel followed by lift, from rest. Independent approach shoulder proxies, not IK."),indent=2))
