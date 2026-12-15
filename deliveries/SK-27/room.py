"""Check actual integrated bounds, route, working reach and reciprocal clearance against two uninstalled plans."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from service import *
plans=json.loads((ROOT/'plans.json').read_text())
def layout(room):
 plan=plans[room];baseX=18. if room=='L-03' else 10.5
 leaves=[];swings=[]
 for x,y in [(13.5,0)]+[(p[2],p[3]) for p in plan['openings']]:
  swings.append([x-.85,y-.1,x+.85,y+1.6] if y in (0,6,12) else [x-.1,y-.85,x+1.6,y+.85])
  leaves.append([x-.85,y-.1,x-.65,y+1.6] if y in (0,6,12) else [x-.1,y-.85,x+1.6,y-.65])
 reserve=[[9,9,13,13],[17.1,10.375,18.9,12.45]] if room=='L-03' else []
 # Doorways held open. Leave a 20 mm installation gap behind stove at interior rear face.
 baseD=17.88
 inbound=[(13.5,-1),(13.5,14.44),(baseX,14.44),(baseX,baseD-1.262)]
 inbound.extend([(baseX,baseD-1.802),(baseX,baseD-1.262)])
 route=inbound+inbound[2::-1]
 return plan,leaves,swings,reserve,baseX,baseD,route
def gap(a,b):
 return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
def test(room):
 plan,leaves,swings,reserve,baseX,baseD,route=layout(room)
 walls=[[min(a,c)-.10,min(b,d)-.10,max(a,c)+.10,max(b,d)+.10] for a,b,c,d in plan['segments']]
 stats=[]
 for L in range(3):
  t,d=setup(L);sv=aggregate(t)[0];pv=aggregate(d)[0]
  bb=lambda v:[baseX-v[:,0].max(),baseD+v[:,1].min(),baseX-v[:,0].min(),baseD+v[:,1].max()]
  box=bb(sv);pot=bb(pv);pot[1]-=.54
  backGap=min(gap(box,q) for q in walls)
  swing=min(gap(op,q) for op in (box,pot) for q in swings)
  assert abs(backGap-.02)<.0001 and swing>.50
  if reserve:assert min(gap(a,b) for a in reserve for b in (box,pot))>.50
  obstacles=np.array(walls+leaves+reserve+[box])
  path=np.vstack([np.linspace(a,b,math.ceil(math.dist(a,b)/.02)+1) for a,b in zip(route,route[1:])])
  delta=path[:,None,:]-np.clip(path[:,None,:],obstacles[:,:2],obstacles[:,2:])
  dmin=float(np.min(np.linalg.norm(delta,axis=2))-.30)
  assert dmin>.13
  # Crouched shoulder samples. The translated away-from-wall motion keeps the cylinder behind the pot.
  lengths=[];knobs=[];trunk=[];blocked=0
  hob=bvh(*aggregate(t))
  sampleCount=0
  for dy in np.linspace(0,.54,109):
   offset=V((0,-dy,.032))
   for sign,key in [(-1,'SOCKET_Grip_L'),(1,'SOCKET_Grip_R')]:
    shoulder=V((.15*sign,-1.052-dy,.974));target=bpy.data.objects[key].matrix_world.translation+offset
    ray=target-shoulder
    if hob.ray_cast(shoulder,ray.normalized(),ray.length)[0] is not None:blocked+=1
    lengths.append(ray.length)
   trunk.append(1.262+dy+float(pv[:,1].min())-dy-.30)
   sampleCount+=1
  # Headroom beneath the hood: bend lower to slide the lid off the stationary pot.
  single=[]
  for dy in np.linspace(0,.54,109):
   shoulder=V((.15,-1.052-dy,.846));target=bpy.data.objects['SOCKET_Lid'].matrix_world.translation+V((0,-dy,.042))
   ray=target-shoulder
   if hob.ray_cast(shoulder,ray.normalized(),ray.length)[0] is not None:blocked+=1
   single.append(ray.length)
  assert max(single)<.66
  # After withdrawal the pot needs to be supported by a second grip/helper before lid removal.
  for lift in np.linspace(0,.210,85):
   shoulder=V((.15,-1.592,.974));target=bpy.data.objects['SOCKET_Lid'].matrix_world.translation+V((0,-.54,.032+lift))
   knobs.append((target-shoulder).length)
  assert not blocked and max(lengths)<.66 and max(knobs)<.66 and min(trunk)>.18
  stats.append(dict(lod=L,stove=rounded(box),sweptPot=rounded(pot),doorSwingMin=round(swing,5),wallGap=round(backGap,5),
   pathSamples=len(path),radius=.30,pathMargin=round(dmin,5),lidOnlyRays=len(single),maxLidOnlyReach=round(max(single),6),handRays=len(lengths),stoveIntersections=blocked,maxHandReach=round(max(lengths),6),
   withdrawalSamples=sampleCount,minTrunkToPot=round(min(trunk),6),knobSamples=len(knobs),maxKnobReach=round(max(knobs),6)))
  print('FIT',room,stats[-1],flush=True)
 return dict(origin=[baseX,baseD],wallWidth=.2,openLeaves=leaves,swingReserve=swings,otherReserve=reserve,route=route,stats=stats)
if __name__=='__main__':
 result={k:test(k) for k in plans}
 result['basis']='Local plan X=baseX minus Blender X; depth=baseD plus Blender Y. Solid walls and leaves are proxies. Full swing tested against stove and swept pot; dynamic carry assumes simultaneous backstep. Radius .30, crouched shoulders ±.15 m and 0.21 m forward. No IK, steam, bodily dynamics, or Unity approval.'
 (P/'room.json').write_text(json.dumps(result,indent=2))
