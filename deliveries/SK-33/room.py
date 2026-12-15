"""L-08 proxy. Actual oven, closed/open crock and lid carry vs walk path and arm trials."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from service import *
plan=json.loads((ROOT/'plan.json').read_text())
baseX,baseD=10.5,14.88
def loc(x,y,z):return V((baseX-x,y-baseD,z))
leaves=[[12.65,-.1,12.85,1.60],[.65,14.90,.85,16.60],[5.9,18.65,7.6,18.85]]
swings=[[12.65,-.10,14.35,1.6],[.65,14.90,2.35,16.60],[5.9,18.65,7.6,20.35]]
reserve=[[15.2,7.4,18.4,11.5]]
# The first four waypoints approach the opening, then sidestep to the crock.
r=[(13.5,-1),(13.5,9.375),(10.72,9.375),(10.72,12.62),(9.961,12.62),(8.27,12.62),(8.27,11.50),(1.5,11.50),(1.5,19.5),(7.92,19.5)]
route=r+[r[8],r[7],r[6],(13.50,11.50),(13.50,-1)]
def gap(a,b):
 return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
def check(L):
 t,c=setup(L);ov,of=aggregate(t);cv,cf=extract(bpy.data.objects['BreadJar']);lv,lf=cover()
 def zone(v):return [baseX-v[:,0].max(),baseD+v[:,1].min(),baseX-v[:,0].min(),baseD+v[:,1].max()]
 box=zone(ov);jar=zone(cv);coverbox=zone(np.vstack([lv,lv-[.462,0,.166]]))
 walls=[[min(a,c)-.10,min(b,d)-.10,max(a,c)+.10,max(b,d)+.10] for a,b,c,d in plan['segments']]
 wall=min(gap(box,u) for u in walls)
 swing=min(gap(box,u) for u in swings)
 assert abs(wall-.02)<.0001 and swing>1.
 obstacles=np.array(walls+leaves+reserve+[box])
 path=np.vstack([np.linspace(a,b,math.ceil(math.dist(a,b)/.02)+1) for a,b in zip(route,route[1:])])
 delta=path[:,None,:]-np.clip(path[:,None,:],obstacles[:,:2],obstacles[:,2:])
 margin=float(np.min(np.linalg.norm(delta,axis=2))-.30)
 assert margin>.14
 lengths=[];hits=0;shoulder=V((.539,-2.06,1.308))
 start=bpy.data.objects['SOCKET_Grip'].matrix_world.translation.copy()
 vault=bvh(ov,of);jarTree=bvh(cv,cf)
 for x,z in [(0,0)]+moves()+[(.462,-.166)]:
  end=start+V((-x,0,z));ray=end-shoulder
  hits+=sum(q.ray_cast(shoulder,ray.normalized(),ray.length)[0] is not None for q in [vault,jarTree])
  lengths.append(ray.length)
 assert max(lengths)<.65 and not hits
 # Parked cover. Demonstrate access inside the now-open empty pot.
 entry=V((.77,-1.55,1.168));target=V((.77,-1.55,.965))
 hand=V((.77,-2.047,1.218))
 lid=bvh(lv-[.462,0,.166],lf)
 for a,b in [(hand,entry),(entry,target)]:
  for q in [vault,lid,jarTree]:assert q.ray_cast(a,(b-a).normalized(),(b-a).length)[0] is None
 # Baker reaches the exposed stone landing; deep-vault reach is deliberately not claimed.
 baker=V((-.22,-2.063,1.298));landing=V((-.22,-1.563,.949))
 line=landing-baker;assert not vault.ray_cast(baker,line.normalized(),line.length)[0] and line.length<.65
 row=dict(lod=L,stove=rounded(box),crock=rounded(jar),sweptCover=rounded(coverbox),doorSwingMin=round(swing,5),wallGap=round(wall,5),
   pathSamples=len(path),radius=.30,pathMargin=round(margin,5),gripRays=len(lengths),hits=hits,maxHandReach=round(max(lengths),6),
   openProbePath=[rounded(hand),rounded(entry),rounded(target)],landingReach=round(line.length,6))
 print('FIT',row,flush=True);return row
if __name__=='__main__':
 results=[check(L) for L in [0,1,2]]
 out=dict(origin=[baseX,baseD],openLeaves=leaves,swingReserve=swings,otherReserve=reserve,route=route,stats=results,
 basis='Plan X=10.50−local Blender X, plan depth=14.88+local Blender Y. Static furnishing respects 1.5 m swing reserve + jamb allowance, walk with leaves held open. Probe rays and segment tests only, no IK or Unity approval.')
 (P/'room.json').write_text(json.dumps(out,indent=2))
