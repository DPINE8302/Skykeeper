"""Read raw binary GLB attributes to test angular quality, including atlas exports."""
from pathlib import Path
import struct,json
import numpy as np
D=Path(__file__).resolve().parent
def validate(path):
 b=path.read_bytes();hn=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+hn])
 def read(idx):
  a=j['accessors'][idx];v=j['bufferViews'][a['bufferView']]
  count,n=a['count'],{'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
  assert 'byteStride' not in v
  r=np.frombuffer(b,{5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=count*n,offset=28+hn+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(count,n)
  assert np.isfinite(r).all()
  return r
 eps=[];samples=0;tiny=0;mirrored=0
 for mesh in j['meshes']:
  for p in mesh['primitives']:
   att=p['attributes'];u=read(att['TEXCOORD_0']).astype(float);f=read(p['indices']).reshape(-1,3)
   ns=read(att['NORMAL']);ts=read(att['TANGENT']);samples+=len(ns)
   eps.extend([abs(np.linalg.norm(ns,axis=1)-1).max(),abs(np.linalg.norm(ts[:,:3],axis=1)-1).max(),abs((ns*ts[:,:3]).sum(axis=1)).max()])
   assert set(np.unique(ts[:,3]))<={-1,1}
   a=u[f[:,1]]-u[f[:,0]];b0=u[f[:,2]]-u[f[:,0]];det=a[:,0]*b0[:,1]-b0[:,0]*a[:,1]
   tiny+=int((np.abs(det)<1e-13).sum());mirrored+=int((det<0).sum())
 m=float(max(eps));print(path.relative_to(D),samples,m,tiny)
 assert m<.001 and tiny==0
 return dict(file=str(path.relative_to(D)),sampledVertices=samples,maxUnitOrOrthogonalityError=m,collapsedTexcoordTriangles=tiny,negativeUVDeterminants=mirrored)
r=[validate(path) for path in sorted((D/'out').rglob('*.glb'))]
(D/'review/vectors.json').write_text(json.dumps(r,indent=2))


