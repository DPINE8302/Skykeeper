"""L-16 isolated threshold model. Holding open the doors does not certify the full furnished room."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from service import *
plan=json.loads((ROOT/'plan.json').read_text())
baseX,baseD=19.5,5.86
def loc(x,y,z):return V((baseX-x,y-baseD,z))
xs=[18.25,20.80,22.10]
def arrange(L=0):
 assets=setup(L)
 for o,x in zip(assets,xs):o.location=loc(x,baseD,0)
 bpy.context.view_layer.update()
 return assets
leaves=[[18.65,-.1,18.85,1.6],[6.65,5.9,6.85,7.6],[14.9,12.65,16.6,12.85]]
swings=[[a,b,a+1.70,b+1.70] for a,b,c,d in leaves]
wet=[17.35,4.20,19.08,5.90]
threshold=[18.75,-.10,20.25,1.60]
reserve=[[3.,10.6,5.6,17.34],[11.,17.,13.8,21.5],[17.78,19.33,21.22,22.77]]
route=[(19.5,-1),(19.5,3.50),(22.10,3.50),(20.8,3.50),(18.25,3.50),(7.5,3.50),(7.5,13.5),(19.5,13.5),(7.5,13.5),(7.5,3.50),(19.5,3.50),(19.5,-1)]
def gap(a,b):
 return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
def check(L):
 roots=arrange(L);meshes=[aggregate(o) for o in roots]
 def box(v):return [baseX-v[:,0].max(),baseD+v[:,1].min(),baseX-v[:,0].min(),baseD+v[:,1].max()]
 boxes=[box(v) for v,f in meshes];sweeps=[]
 for k,(v,f) in enumerate(meshes):
  a=[v]
  for key,name,_,points in motion:
   if key!=k:continue
   ev,_=mover(bpy.data.objects[name])
   a.extend([ev+[0,-p,z] for p,z in points])
  sweeps.append(box(np.vstack(a)))
 walls=[[min(a,c)-.10,min(b,d)-.10,max(a,c)+.10,max(b,d)+.10] for a,b,c,d in plan['segments']]
 wall=min(gap(q,w) for q in sweeps for w in walls)
 swing=min(gap(q,w) for q in sweeps for w in swings)
 separation=min(gap(u,v) for i,u in enumerate(sweeps) for v in sweeps[:i])
 wetToBoot=gap(wet,sweeps[1]);dry=gap(threshold,wet)
 assert abs(wall-.04)<.0001 and swing>1.5 and separation>.49 and wetToBoot>1.2 and dry>2.5
 obstacles=np.array(walls+leaves+reserve+[wet]+sweeps)
 path=np.vstack([np.linspace(a,b,math.ceil(math.dist(a,b)/.02)+1) for a,b in zip(route,route[1:])])
 delta=path[:,None,:]-np.clip(path[:,None,:],obstacles[:,:2],obstacles[:,2:])
 spare=np.linalg.norm(delta,axis=2).min(1)-.30;margin=float(spare.min())
 hits=int(np.sum(spare<=0));assert not hits and margin>.15
 # Sight probes from outside centre of the entry. Require the first visible triangle is the requested asset.
 trees=[bvh(*mesh) for mesh in meshes];look=[]
 for j,target in enumerate([loc(xs[0]+.123,5.54,.851),loc(xs[1],5.821,.529),loc(xs[2],5.535,1.343)]):
  for eyeHeight in (1.38,1.58,1.75):
   for x in [19.47,19.50,19.53]:
    start=loc(x,-.25,eyeHeight);line=(target-start).normalized()
    found=[]
    for k,t in enumerate(trees):
     pt,_,_,dist=t.ray_cast(start,line)
     if pt:found.append((dist,k))
    assert found and min(found)[1]==j,(found,j)
    distance=min(found)[0];pts=np.linspace(start,start+line*distance,801)
    hz=np.stack([baseX-pts[:,0],baseD+pts[:,1]],axis=1)
    for a,b,c,d in walls+leaves+reserve:
     assert not np.any((hz[:,0]>=a)&(hz[:,0]<=c)&(hz[:,1]>=b)&(hz[:,1]<=d)),(j,x,a,b)
    look.append([j,x,eyeHeight,round(distance,4)])
 row=dict(lod=L,park=[rounded(x) for x in boxes],swept=[rounded(x) for x in sweeps],doorSwingMin=round(swing,5),
   wallGap=round(wall,5),operatingGap=round(separation,5),wetDryBoundaryGap=round(wetToBoot,5),dryLanding=round(dry,5),
   pathSamples=len(path),radius=.30,pathMargin=round(margin,5),pathLengthM=round(sum(math.dist(a,b) for a,b in zip(route,route[1:])),3),
   closestAt=rounded(path[spare.argmin()]),hits=hits,sightHits=look)
 print('FIT',L,len(path),margin,dry,wetToBoot,separation,len(look),flush=True);return row
if __name__=='__main__':
 rows=[check(i) for i in range(3)]
 (P/'room.json').write_text(json.dumps(dict(stats=rows,route=route,wet=wet,doorThreshold=threshold,otherReserve=reserve,
    swingReserve=swings,openLeaves=leaves,method="Atlas L-16 plan. Proxy X=19.5 minus Blender X, depth=5.86 plus Blender Y. Walls 0.20, doors 1.50 held open, path radius 0.30, include active swept bounds and hypothetical wet zone. Sight first-hit from outside to closed models with sampled wall occlusion. Not a water system, game scene or final installation."),indent=2))
