"""Bound each triangle by an annulus-height rectangle; sufficient all-angle pairwise rejection."""
from plate import *
import itertools

def audit(f):
 disc='04_'in f.stem;tags=[];fs=fragments(f,tags,True);groups={}
 for k,(p,n,uv,idx,_)in zip(tags,fs):
  if k.startswith('USE_'):continue
  name=k.split(' | ')[-1] if k.startswith('Turn') else 'Fixed'
  if k.startswith('COL_'):
   name={'Disc':'Sky_Z','Reader':'Cursor_Z','Hub':'Cursor_Z','Turn':'Scale_Y','Dial':'Bridge_Y','Frame':'Bridge_Y','Support':'Bridge_Y','Loop':'Bridge_Y'}.get(k.split('_')[1],'Fixed')
  if disc:p=p[:,[0,2,1]]
  groups.setdefault(name,[]).append(p[idx])
 def caps(v):
  tri=np.vstack(v);horizontal=tri[:,:,[0,2]]
  # Radial minimum >= minimum projection onto any fixed unit direction.
  d=horizontal.mean(axis=1);d/=np.maximum(1.e-16,np.linalg.norm(d,axis=1)[:,None])
  rlo=np.maximum(0,(horizontal*d[:,None,:]).sum(axis=2).min(axis=1));rhi=np.linalg.norm(horizontal,axis=2).max(axis=1)
  return np.stack([rlo,rhi,np.min(tri[:,:,1],axis=1),np.max(tri[:,:,1],axis=1)],axis=1)
 def distance(a,b):
  a=np.unique(a.round(10),axis=0);b=np.unique(b.round(10),axis=0)
  worst=4.;where=None
  for k in range(0,len(a),120):
   x=a[k:k+120,None,:];y=b[None,:,:]
   gaps=np.maximum(np.maximum(x[:,:,0]-y[:,:,1],y[:,:,0]-x[:,:,1]),np.maximum(x[:,:,2]-y[:,:,3],y[:,:,2]-x[:,:,3]))
   if np.min(gaps)<worst:
    i,j=np.unravel_index(gaps.argmin(),gaps.shape);worst=gaps[i,j];where=[x[i,0].tolist(),y[0,j].tolist()]
  return float(worst),where
 assert len(groups)==3
 caps={n:caps(v) for n,v in groups.items()};rows=[]
 for a,b in itertools.combinations(caps,2):
  gap,pair=distance(caps[a],caps[b]);rows.append(dict(groups=[a,b],axis_margin=gap,example_rlo_rhi_ylo_yhi=pair))
  if gap<=0:print('Review',f.name,a,b,gap,pair)
 totals={k:dict(r_hi=max(v[:,1]),y_lo=min(v[:,2]),y_hi=max(v[:,3]))for k,v in caps.items()}
 return dict(file=f.name,extents=totals,margin=min(q['axis_margin']for q in rows),pairs=rows)
rows=[audit(f) for f in sorted((D/'glb').glob('*.glb'))+list((D/'collision').glob('*.glb'))]
print([(r['file'],r['margin'])for r in rows])
(D/'qa'/'envelope.json').write_text(json.dumps(rows,indent=2))
assert all(r['margin']>0 for r in rows) and len(rows)==8
