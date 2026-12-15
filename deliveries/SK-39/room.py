"""Measure travel past a fully removed drawer, not just the closed prop, at both consumer plans."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from service import *
plans=json.loads((ROOT/'plan.json').read_text())
baseD=20.565
def loc(x,y,z):return V((4.5-x,y-baseD,z))
generic=[[3.65,-.1,3.85,1.60]]
config={
 'L-10':dict(x=4.5,leaves=generic+[[11.9,3.65,13.6,3.85],[15.65,8.9,15.85,10.6]],reserve=[[7.6,7.55,10.3,13.6],[13.89,12.5,15.6,15.4]],
 route=[(4.5,-1),(4.5,17.13),(4.2525,19.185),(2.84,19.185),(2.84,17.15),(4.5,15.4),(4.5,4.5),(16.5,4.5),(16.5,13.5),(16.5,4.5),(4.5,4.5),(4.5,-1)]),
 'K-06':dict(x=13.5,leaves=generic+[[8.9,.65,10.60,.85],[12.65,5.9,12.85,7.6]],reserve=[[2.5,9,7.5,18.45],[16,9,18.5,18.45]],
 route=[(4.5,-1),(4.5,1.5),(13.5,1.5),(13.5,19.185),(13.25,19.185),(13.5,17.35),(13.5,1.5),(4.5,1.5),(4.5,-1)])}
def gap(a,b):
 return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
def setup_pair(L):
 t,c=setup(L);t.location.x=1.66;bpy.context.view_layer.update();return t,c
def check(key,L):
 cfg=config[key];plan=plans[key];route=cfg['route']
 t,c=setup_pair(L);baseX=cfg['x']
 def zone(v):return [baseX-v[:,0].max(),baseD+v[:,1].min(),baseX-v[:,0].min(),baseD+v[:,1].max()]
 def sweeps(obj,dist):
  v=aggregate(obj)[0]
  return zone(v),zone(np.vstack([v]+[aggregate(o)[0]-[0,dist,0] for o in obj.children if o.name.startswith("Slide_")]))
 boxes,travel=zip(*([sweeps(c,.545),sweeps(t,.290)] if key=='L-10' else [sweeps(c,.545)]))
 walls=[[min(a,c)-.10,min(b,d)-.10,max(a,c)+.10,max(b,d)+.10] for a,b,c,d in plan['segments']]
 swings=[list(x) for x in cfg['leaves']]
 for bb in swings:
  if bb[2]-bb[0]<.5:bb[2]=bb[0]+1.70
  else:bb[3]=bb[1]+1.70
 wall=min(gap(box,u) for box in travel for u in walls)
 swing=min(gap(box,u) for box in travel for u in swings)
 assert abs(wall-.035)<.0001 and swing>1.
 obstacles=np.array(walls+cfg['leaves']+cfg['reserve']+list(travel))
 path=np.vstack([np.linspace(a,b,math.ceil(math.dist(a,b)/.02)+1) for a,b in zip(route,route[1:])])
 delta=path[:,None,:]-np.clip(path[:,None,:],obstacles[:,:2],obstacles[:,2:])
 spare=np.linalg.norm(delta,axis=2).min(1)-.30;margin=float(spare.min())
 hits=int(np.sum(spare<=0));assert not hits and margin>.15
 row=dict(lod=L,plan=key,park=[rounded(x) for x in boxes],emptySweep=[rounded(x) for x in travel],doorSwingMin=round(swing,5),wallGap=round(wall,5),
    pathSamples=len(path),radius=.30,pathMargin=round(margin,5),pathLengthM=round(sum(math.dist(a,b) for a,b in zip(route,route[1:])),3),
    closestAt=rounded(path[spare.argmin()]),hits=hits)
 print('FIT',row,flush=True);return row
if __name__=='__main__':
 results=[check(k,L) for k in config for L in range(3)]
 out=dict(config=config,stats=results,basis="Atlas plan +X right, +Z inward; proxy Blender local X=baseX minus plan X, local Y=plan depth minus 20.565 m. Walk R 0.30 m, 0.20 m walls and 1.50 m doors held open. Full empty removal envelope kept clear. L-10 adds an unassigned drying rack as a temporary fit trial. K-06 checks cabinet alone. No installation or room credit.")
 (P/'room.json').write_text(json.dumps(out,indent=2))
