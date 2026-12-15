"""Additional full-size, direct-geometry restocking test; no animation clips inferred."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from service import *
def islands(v,f):
 groups=[];v=np.round(v,5)
 for idx,face in enumerate(f):
  points={tuple(v[i]) for i in face}
  used=[k for k,(pts,tri) in enumerate(groups) if points&pts]
  tri=[idx]
  for k in reversed(used):
   pts,ids=groups.pop(k);points|=pts;tri+=ids
  groups.append((points,tri))
 return [f[ids] for pts,ids in groups]
def check():
 rack,cabinet=setup();rows=[];loads=[];slotGaps=[]
 for name in ['Low','High']:
  slide=bpy.data.objects['Slide_'+name];slide.location.y=-.290;bpy.context.view_layer.update()
  meal=bpy.data.objects['Harvest_'+name]
  v,f=extract(meal);groups=islands(v,f)
  assert len(groups)==10 and all(len(g)==56 for g in groups)
  r=bvh(*aggregate(rack,skip=[meal.name]))
  for j,g in enumerate(groups):
   pocket=v[g.ravel()];rest=bvh(v,np.vstack([h for i,h in enumerate(groups) if i!=j]))
   delta=-.400-float(pocket[:,1].mean())
   # Lift above the other fruit (but under the top cap), translate to the front, then out.
   path=[(0,z) for z in np.linspace(.0001,.05,11)]
   path+=[(y,.05) for y in np.linspace(0,delta,1+math.ceil(abs(delta)/.005))[1:]]
   path+=[(delta,z) for z in np.linspace(.055,.375,65)]
   cnt=0
   for dy,dz in path:
    fruit=bvh(v+[0,dy,dz],g)
    cnt+=len(fruit.overlap(r))+len(fruit.overlap(rest))
   assert cnt==0,(name,j,cnt)
   rows.append(dict(level=name,index=j,base=rounded(pocket.min(0)),width=round(float(np.ptp(pocket[:,0])),4),translationY=round(delta,5),clearPoses=len(path)))
  slide.location.y=0;bpy.context.view_layer.update()
 # Drawer payload bounds relative to actual inner faces and above bed.
 for key in ['West1','East2','West3']:
  slide=bpy.data.objects['Slide_'+key];p=slide.matrix_world.translation
  v,_=extract(bpy.data.objects['Seed_'+key]);empty=bvh(*extract(bpy.data.objects['Bin_'+key]))
  clear=[]
  for sign in [-1,1]:
   for k in range(2):
    axis=[X,Y][k]*sign
    hit,n,_,_=empty.ray_cast(p+Z*.075,axis)
    assert hit
    margin=float(hit[k]-v[:,k].max()) if sign==1 else float(v[:,k].min()-hit[k])
    assert margin>.0005,(key,margin)
    clear.append(round(margin,5))
  ground=empty.ray_cast(p+Z*.075,-Z)[0]
  assert abs(float(v[:,2].min())-ground.z)<1e-5
  loads.append(dict(name=key,seatZ=round(ground.z,5),highestKernel=round(float(v[:,2].max()),5),sideClearancesM=clear))
 for root in (rack,cabinet):
  scores=[]
  for obj in root.children:
   if not obj.name.startswith('Slide_'):continue
   v=aggregate(obj)[0];scores.append((obj.name,v.min(0),v.max(0)))
  for i,(name,lo,hi) in enumerate(scores):
   for other,a,b in scores[:i]:
    margin=np.maximum(lo-b,a-hi)
    v=max(margin[0],margin[2]);assert v>.001
    slotGaps.append(dict(pair=[name,other],greaterSeparationXZ=round(float(v),5)))
 info=dict(rings=rows,positions=sum(x['clearPoses'] for x in rows),loads=loads,slidePairs=slotGaps,
 method="LOD0 clean GLB. Split actual fruit ring triangle islands, move through the front with the tray extended, clear of all other rings, tray and rack (reversible). Not rigged per ring. Seed fill meshes are static toggleable loads; direct inner-face ray measurements. Positive X/Z separation between independent slides is invariant under local Y travel.")
 (P/'stock.json').write_text(json.dumps(info,indent=2))
 print('FIT stock',len(rows),info['positions'],loads,len(slotGaps),flush=True)
check()
