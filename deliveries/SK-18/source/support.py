"""Bound full-turn moving parts and the limited index by conservative separating planes. Raw glTF XYZ."""
from pathlib import Path
import numpy as np, math,struct,json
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
 return parts
def component(A,B,clip=False):
 # A are parent triangles about the moving origin; B are child triangles in that local frame.
 # For a given direction the support maximum is attained at a vertex; rotating a vertex around +Z
 # gives a cosine. Test both end points and the interior maximum if it lies inside the allowed arc.
 v=np.unique(B.reshape(-1,3),axis=0)
 if clip:
  v=v[ConvexHull(v).vertices]
  def h(n):
   a=n[:,0:1]*v[None,:,0]+n[:,1:2]*v[None,:,1];b=n[:,1:2]*v[None,:,0]-n[:,0:1]*v[None,:,1]
   t=math.radians(40)
   ac=a*math.cos(t)+np.abs(b)*math.sin(t)
   return np.max(np.where((a>0)&(np.abs(b)<a*math.tan(t)),np.hypot(a,b),ac)+n[:,2:3]*v[None,:,2],axis=1)
 else:
  profile=np.c_[np.hypot(v[:,0],v[:,1]),v[:,2]]
  profile=profile[ConvexHull(profile).vertices]
  def h(n):return (np.c_[np.hypot(n[:,0],n[:,1]),n[:,2]]@profile.T).max(axis=1)
 C=A.mean(axis=1);R=C.copy();R[:,2]=0
 test=[np.broadcast_to(axis,C.shape)for axis in ([0.,0.,-1.],[0.,0.,1.],[0.,1.,0.],[0.,-1.,0.])]
 for j in range(3):
  p=A[:,j,:2];q=A[:,(j+1)%3,:2]
  d=q-p;norm=p-d*(np.sum(d*p,axis=1)/np.maximum(1.e-20,(d*d).sum(axis=1)))[:,None]
  test.append(np.c_[norm,np.zeros(len(A))])
 test.extend([C,R])
 if clip:
  for deg in (-40,-30,-20,-10,10,20,30,40):
   d=math.radians(deg);test.append(np.broadcast_to([math.sin(d),math.cos(d),0.],C.shape))
 for d in (.02,.04,.08,.13,.30):
  diag=R/np.maximum(np.linalg.norm(R,axis=1),1.e-12)[:,None]
  test.extend([diag*d+[0,0,-1],diag*d+[0,0,1]])
 margin=np.full(len(A),-1.)
 for d in test:
  n=d/np.maximum(np.linalg.norm(d,axis=1),1.e-14)[:,None]
  lo=np.min(np.sum(A*n[:,None,:],axis=2),axis=1)
  mx=h(n);margin=np.maximum(margin,lo-mx)
 return margin
def test(A,B,clip=False):
 # Splitting mobile components by disjoint depth plane avoids treating decorative negative space as solid.
 buckets=[B]
 if not clip and np.ptp(B[:,:,2])>.027 and np.max(B[:,:,2])>.045:
  pivot=B[:,:,2].min(axis=1)<.03;buckets=[B[pivot],B[~pivot]]
 margin=np.min([component(A,group,clip)for group in buckets if len(group)],axis=0)
 if np.min(margin)<0:
  print("REMAINDER",A[margin<0][:2])
 return dict(parent_triangles=len(A),unresolved=int(np.sum(margin<1.e-5)),min_bound_mm=round(float(margin.min()*1000),5))
def check(f):
 d=local_faces(f)
 def grab(code):return next(v for k,v in d.items()if code in k)
 if '05_' in f.name:
  case=grab('Case');moon=grab('eight');hand=grab('waterline')
  checks={'back_vs_moon':test(case,moon),'back_vs_hand':test(case,hand),'moon_vs_hand':test(moon,hand)}
 else:
  frame=grab('Frame')-[0,.086,0];arm=grab('index');wheel=grab('adjustment')
  # The wheel is fully below the tube for every travel orientation, and in front of the rest of the frame.
  # Its transverse extent is enclosed in a cylinder about the wheel pivot.
  wheel_r=np.max(np.linalg.norm(wheel[:,:,:2],axis=2))
  upper_y=-.169*math.cos(math.radians(40))+wheel_r;lower_z=.026+wheel[:,:,2].min()
  bound=np.maximum(frame[:,:,1].min(axis=1)-upper_y,lower_z-frame[:,:,2].max(axis=1))
  checks={'frame_vs_index':test(frame,arm,True),'index_vs_wheel':test(arm-[0,-.169,.026],wheel),'frame_vs_wheel':dict(parent_triangles=len(frame),unresolved=int((bound<.00001).sum()),min_bound_mm=round(float(bound.min()*1000),5))}
 return dict(file=f.name,tests=checks)
r=[check(f) for f in sorted((D/'glb').glob('*.glb'))]
print(r)
(D/'qa'/'support.json').write_text(json.dumps(r,indent=1))
