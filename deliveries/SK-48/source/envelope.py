"""Continuous bound for the two nested mechanisms, supplementing the physical travel samples."""
from plate import *
def caps(tri,axis):
 radial=np.delete(tri,axis,2)
 # Best supporting line normal: closest edge projection. Includes face-through-axis cases.
 e=np.roll(radial,-1,axis=1)-radial
 p=np.clip(-np.sum(radial*e,axis=2)/np.maximum(1.e-26,np.sum(e*e,axis=2)),0,1)
 foot=radial+p[:,:,None]*e
 n=foot[np.arange(len(foot)),np.argmin(np.sum(foot**2,axis=2),axis=1)]
 n/=np.maximum(1.e-16,np.linalg.norm(n,axis=1)[:,None])
 lo=np.maximum(0,(radial*n[:,None,:]).sum(axis=2).min(axis=1));hi=np.linalg.norm(radial,axis=2).max(axis=1)
 return np.stack([lo,hi,np.min(tri[:,:,axis],axis=1),np.max(tri[:,:,axis],axis=1)],axis=1)
def gap(a,b,axis,bounded_swing=False):
 if bounded_swing:
  # Upper cap vs the downward line: the height intervals over ±14° can
  # separate the small swinging parts even when a full-turn annulus cannot.
  low=np.min(b[:,:,1],axis=1);high=np.max(b[:,:,1],axis=1);drift=np.max(np.abs(b[:,:,2]),axis=1)*np.sin(np.deg2rad(14))
  low=np.minimum(low,low*np.cos(np.deg2rad(14)))-drift;high=np.maximum(high,high*np.cos(np.deg2rad(14)))+drift
  aa=np.concatenate((caps(a,axis),a[:,:,1].min(axis=1)[:,None],a[:,:,1].max(axis=1)[:,None]),axis=1)
  bb=np.concatenate((caps(b,axis),low[:,None],high[:,None]),axis=1)
  return bounded(np.unique(aa.round(10),axis=0),np.unique(bb.round(10),axis=0),axis)
 return bounded(np.unique(caps(a,axis).round(10),axis=0),np.unique(caps(b,axis).round(10),axis=0),axis)
def bounded(a,b,axis):
 best=10;pair=[]
 for k in range(0,len(a),100):
  x=a[k:k+100,None,:];y=b[None,:,:]
  score=np.maximum(np.maximum(x[:,:,0]-y[:,:,1],y[:,:,0]-x[:,:,1]),np.maximum(x[:,:,2]-y[:,:,3],y[:,:,2]-x[:,:,3]))
  if x.shape[2]==6:score=np.maximum(score,np.maximum(x[:,:,4]-y[:,:,5],y[:,:,4]-x[:,:,5]))
  if np.min(score)<best:
   i,j=np.unravel_index(score.argmin(),score.shape);best=score[i,j];pair=[x[i,0].tolist(),y[0,j].tolist()]
 return dict(axis='XY'[axis],gap=float(best),witness_r_min_max_axis_min_max=pair)
def test(f):
 bob='08_'in f.stem
 tags=[];fs=fragments(f,tags,True);groups=[[],[],[]]
 for name,(p,n,uv,tri,_) in zip(tags,fs):
  if name.startswith('USE_'):continue
  group=0
  if any(k in name for k in ['Swing','Azimuth']):group=1
  if any(k in name for k in ['Trim','Altitude']):group=2
  if not bob:p=p-[0,1.122,0]
  groups[group].append(p[tri])
 F,P,C=[np.vstack(q)for q in groups]
 a=gap(F,P,0 if bob else 1,bob);b=gap(P,C,1 if bob else 0)
 if bob:
  # Trim motion preserves local Y, so no point comes closer to the hinge than |max(Y)|.
  # The entire fixed object lies inside a ball of the maximum vertex distance.
  fixed=np.max(np.linalg.norm(F,axis=2));child=-np.max(C[:,:,1]);g=child-fixed
  d=dict(method='inner distance to pivot minus maximum fixed radius',fixed=fixed,secondary=child)
 else:
  # At any pitch, the vertical drop is at most the largest YZ radius, preserved by tilt.
  # Azimuth only turns around vertical. Thus this applies at all pairs of angles.
  fixed=np.max(F[:,:,1]);child=-np.max(np.linalg.norm(C[:,:,[1,2]],axis=2));g=child-fixed
  d=dict(method='vertical separation from fixed base around pivot',fixed=fixed,secondary=child)
 d['gap']=float(g)
 r=dict(file=f.name,fixed_primary=a,primary_secondary=b,fixed_secondary=d,minimum=min(a['gap'],b['gap'],g))
 print(f.name,round(a['gap'],6),round(b['gap'],6),round(g,6));return r
rows=[test(f)for f in sorted((D/'glb').glob('*.glb'))+sorted((D/'collision').glob('*.glb'))]
(D/'qa'/'envelope.json').write_text(json.dumps(rows,indent=2))
assert len(rows)==8 and min(r['minimum'] for r in rows)>0
