"""SK-21 surface checks. Shared seams allowed; fail if flat, same-facing triangles overlap by > 0.5 μm."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from service import *
from collections import defaultdict
def check(obj):
 v,f=aggregate(obj)
 a=v[f]
 normal=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);normal/=np.linalg.norm(normal,axis=1)[:,None]
 group=defaultdict(list)
 for idx,(p,n) in enumerate(zip(a,normal)):
  key=tuple(np.rint(n*100000).astype(int))+(int(np.rint(n@p[0]*1000000)),)
  group[key].append(idx)
 hits=[]
 for g in group.values():
  if len(g)<2:continue
  # Project on greatest face area. A separating axis is any edge normal.
  rect=np.delete(a[g],np.argmax(np.abs(normal[g[0]])),axis=2)
  hi=rect.max(1);lo=rect.min(1)
  for i,p in enumerate(rect):
   for j in np.nonzero(((lo[i]<hi-5e-7)&(hi[i]>lo+5e-7)).all(1))[0]:
    if j>=i:continue
    r=rect[j];edge=np.vstack([p-np.roll(p,1,0),r-np.roll(r,1,0)])
    axes=edge[:,::-1]*np.array([1.,-1.]);axes/=np.linalg.norm(axes,axis=1)[:,None]
    low1=(axes@p.T);low2=(axes@r.T)
    depth=np.minimum(low1.max(1),low2.max(1))-np.maximum(low1.min(1),low2.min(1))
    if depth.min()>5e-7:hits.append([rounded(np.mean(a[g[i]],axis=0),4),rounded(np.mean(a[g[j]],axis=0),4)])
 print('FIT',obj.name,'coincident',len(hits),hits[:5],flush=True)
 return len(hits)
rows=[]
for L in range(3):
 t,c,d=setup(L)
 body={o.name:check(o) for o in (t,c,d)}
 runner=bvh(*extract(bpy.data.objects['HarvestRunner']));top=bvh(*extract(bpy.data.objects['BreadboardTop']))
 hits=len(runner.overlap(top));print('FIT runner',hits,flush=True)
 rows.append(dict(lod=L,coincident=body,clothAgainstTop=hits))
(P/'surface.json').write_text(json.dumps(rows,indent=2))
assert not any(sum(r['coincident'].values())+r['clothAgainstTop'] for r in rows)

