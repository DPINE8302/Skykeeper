"""SK-21 | proxy walk around a pulled chair. Local plan axes: +X right, +depth inside."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from service import *
plan=json.loads((ROOT/'L-03.json').read_text())
leaves=[[12.65,-.1,12.85,1.60],[12.65,5.90,12.85,7.60],[5.9,.65,7.6,.85]]
swings=[[12.65,-.10,14.35,1.60],[12.65,5.90,14.35,7.60],[5.9,.65,7.6,2.35]]
press=[9,9,13,13]
order=[(13.5,-1),(13.5,8.25),(16.4,8.25),(16.4,9.57),(18.108,9.57),(18.108,9.85),(18.108,9.57),(19.6,9.57),(19.6,12),(19.6,13.32),(18,13.32),(16.4,13.32),(16.4,9.57),(16.4,8.25),(13.5,8.25),(13.5,-1)]
def plan_to_blender(x,d,z=0):return V((18-x,d-12,z))
def gap(a,b):
 return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
def test():
 walls=[]
 for ax,ay,bx,by in plan['segments']:walls.append([min(ax,bx)-.10,min(ay,by)-.10,max(ax,bx)+.10,max(ay,by)+.10])
 report=[]
 for L in range(3):
  t,c,d=setup(L,.60);zones={};heights={}
  for o in (t,c,d):
   points=aggregate(o)[0]
   points[:,0]=18-points[:,0];points[:,1]+=12
   a,b=points.min(0),points.max(0)
   if o==c:b[1]+=.60
   zones[o.name.split('_')[0]]=rounded([a[0],a[1],b[0],b[1]],5)
   heights[o.name.split('_')[0]]=rounded([a[2],b[2]])
  margin=min(gap(q,z) for q in zones.values() for z in walls)
  swing=min(gap(q,z) for q in zones.values() for z in swings)
  pressGap=min(gap(q,press) for q in zones.values())
  assert margin>.1 and swing>.1 and pressGap>1.
  obstacles=np.array(walls+leaves+[press]+list(zones.values()))
  path=np.vstack([np.linspace(a,b,math.ceil(math.dist(a,b)/.02)+1) for a,b in zip(order,order[1:])])
  delta=path[:,None,:]-np.clip(path[:,None,:],obstacles[:,:2],obstacles[:,2:])
  dmin=float(np.min(np.linalg.norm(delta,axis=2))-.30)
  i,k=np.unravel_index(np.argmin(np.linalg.norm(delta,axis=2)),delta.shape[:2])
  assert dmin>.1
  shoulder=plan_to_blender(18.108,9.85,1.084)
  target=bpy.data.objects['SOCKET_Pull'].matrix_world.translation.copy()
  reach=math.dist(shoulder,target)
  assert reach<.66
  # Seated reach trial is separate, performed with chair near table.
  c.location.y=-.75;bpy.context.view_layer.update()
  sat=bpy.data.objects['SOCKET_Sit'].matrix_world.translation.copy()
  hand=sat+V((0,.042,.538))
  lengths=[math.dist(hand,bpy.data.objects['SOCKET_Grip_'+a].matrix_world.translation) for a in ['L','R']]
  assert max(lengths)<.66
  report.append(dict(lod=L,footprintsFullSweep=zones,verticalExtents=heights,wallMin=round(margin,5),swingSquareMin=round(swing,5),pressMin=round(pressGap,5),samples=len(path),radius=.30,minExtraMargin=round(dmin,5),nearest=rounded(path[i]),pullReachM=round(reach,5),seatedReachM=rounded(lengths)))
  print('FIT',report[-1],flush=True)
 rec=dict(plan='L-03 isolated proxy; plan X=18-local Blender X, depth=12+local Blender Y. In glTF rotate whole fixture 180 degrees about Y and place at X=18, Z=12. Not approved for installation.',doorOpen=leaves,doorSweeps=swings,route=order,pressReserve=press,stats=report,
  limits='Measured AABBs, whole chair travel and 4x4 press reserve. Wall and open leaves are proxies; swing squares for static fit only. Reach is a straight-line estimate, not IK. No claim about placement, Unity or live doors.')
 (P/'room.json').write_text(json.dumps(rec,indent=2))
if __name__=='__main__':test()
