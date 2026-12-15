"""Find a separating plane per parent triangle against a rotating child's continuous convex support.
Only adjacent pairs; relative X/Y pivots are coincident. Raw RH glTF local coordinates.
"""
from pathlib import Path
import numpy as np,struct,json
from scipy.spatial import ConvexHull
D=Path(__file__).resolve().parents[1]
def local_faces(f):
 data=f.read_bytes();l=struct.unpack_from('<I',data,12)[0]
 j=json.loads(data[20:20+l]);blob=data[28+l:]
 def attr(k):
  z=j['accessors'][k];typ={5123:'<u2',5125:'<u4',5126:'<f4'}[z['componentType']]
  q=j['bufferViews'][z['bufferView']]
  assert 'byteStride' not in q
  return np.frombuffer(blob,dtype=typ,count=z['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[z['type']],offset=q.get('byteOffset',0)+z.get('byteOffset',0)).reshape(z['count'],-1)
 parts={}
 for o in j['nodes']:
  if 'mesh' not in o:continue
  assert not any(k in o for k in ['translation','rotation','matrix','scale'])
  tris=np.concatenate([attr(p['attributes']['POSITION'])[attr(p['indices']).reshape(-1,3)] for p in j['meshes'][o['mesh']]['primitives']]).astype(np.float64)
  parts[o['name']]=tris
 return [next(v for k,v in parts.items() if k.startswith(tag)) for tag in ['Fixed | meridian','Ring 1','Ring 2','Ring 3']]
def support(parent,child,axis):
 V=child.reshape(-1,3);ax=V[:,axis]
 rad=np.linalg.norm(np.delete(V,axis,axis=1),axis=1)
 profile=np.c_[ax,rad]
 profile=profile[ConvexHull(profile).vertices]
 C=parent.mean(axis=1);U=C.copy();U[:,2]=0
 A=np.arctan2(parent[:,:,1],parent[:,:,0])
 A=np.unwrap(A,axis=1)
 M=(A.min(axis=1)+A.max(axis=1))*.5
 n=[U,C,np.c_[np.cos(M),np.sin(M),np.zeros_like(M)]]
 for k in range(3):
  p=parent[:,k];q=parent[:,(k+1)%3];a=q-p
  n.append(p-a*(np.sum(p*a,axis=1)/np.sum(a*a,axis=1))[:,None])
 margins=[]
 for t in n:
  t=t/np.maximum(1e-9,np.linalg.norm(t,axis=1))[:,None]
  pmin=np.min(np.sum(parent*t[:,None,:],axis=2),axis=1)
  h=np.c_[t[:,axis],np.linalg.norm(np.delete(t,axis,axis=1),axis=1)]
  cmax=np.max(h@profile.T,axis=1)
  margins.append(pmin-cmax)
 q=np.stack(margins).max(axis=0)
 return dict(parent_triangles=len(q),unresolved=int(np.sum(q<1.e-5)),min_bound_m=round(float(q.min()),7))
rows=[]
for f in sorted((D/'glb').glob('*.glb')):
 rings=local_faces(f)
 for i,axis in enumerate([0,1,0]):
  row=dict(lod=f.name[-5],pair=i+1,axis='XY'[axis],**support(rings[i],rings[i+1],axis))
  print(row);rows.append(row)
(D/'qa'/'support.json').write_text(json.dumps(rows,indent=2))
