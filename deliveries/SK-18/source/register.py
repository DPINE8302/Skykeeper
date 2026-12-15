"""Inspect the engraved slot floors and actual moon discs on the delivered vertices."""
from pathlib import Path
import json,math,struct
import numpy as np
D=Path(__file__).resolve().parents[1]
def check(file):
 data=file.read_bytes();l=struct.unpack_from('<I',data,12)[0]
 j=json.loads(data[20:20+l]);blob=data[28+l:];moon=file.name.startswith('AST-05')
 def attr(k):
  z=j['accessors'][k];q=j['bufferViews'][z['bufferView']]
  return np.frombuffer(blob,dtype='<f4',count=z['count']*3,offset=q.get('byteOffset',0)+z.get('byteOffset',0)).reshape(-1,3)
 def points(name):
  m=next(o for o in j['nodes'] if o['name'].startswith(name))
  return np.unique(np.concatenate([attr(p['attributes']['POSITION'])for p in j['meshes'][m['mesh']]['primitives']]).astype(float),axis=0)
 p=points('Case' if moon else 'Frame')
 x,y,z=p.T
 if not moon:y-=.086
 R=.296 if moon else .214
 target=.0166 if moon else .00115
 baseline=.019 if moon else .0026
 r=np.hypot(x,y)
 mask=(abs(z-target)<1.e-6)&(abs(r-R)<1.e-6)
 edge=(abs(z-baseline)<1.e-6)&(abs(r-R)<1.e-6)
 angle=np.rad2deg(np.arctan2(y[mask],x[mask]))
 targets=np.arange(56)*360/56 if moon else np.arange(-130,-49,2)
 assert len(angle)==2*len(targets)
 residual=[]
 for a in targets:
  delta=(angle-a+180)%360-180;pair=delta[np.argsort(abs(delta))[:2]]
  assert pair.min()<0<pair.max()
  residual.append(abs(np.mean(pair)))
 assert max(residual)<1e-4
 # Direct face profile; the initial orientation is for legibility only.
 arm=next(o for o in j['nodes'] if o['name']==('Reader_Z' if moon else 'Index_Z'))
 rotation=math.degrees(2*math.atan2(arm['rotation'][2],arm['rotation'][3]))
 measured=round((-rotation*56/360)%56 if moon else rotation+40,4)
 datum=dict(file=file.name,cut_count=len(targets),cut_depth_mm=round(1000*(np.median(z[edge])-np.median(z[mask])),5),max_center_error_deg=round(float(max(residual)),8),rest_register=measured)
 if moon:
  pts=points('Turn | eight phase')
  residual=[]
  for i in range(8):
   a=math.pi*i/4;c=np.array([.183*math.sin(a),.183*math.cos(a)])
   group=pts[(abs(pts[:,2]-.0086)<.000001)&(np.linalg.norm(pts[:,:2]-c,axis=1)<.055)]
   residual.append(np.linalg.norm(group[:,:2].mean(axis=0)-c))
  assert max(residual)<1e-6
  datum['max_lunar_disc_center_error_m']=round(float(max(residual)),10)
 return datum
r=[check(f) for f in sorted((D/'glb').glob('*.glb'))if f.stem[-1]!='2']
print(r)
(D/'qa'/'register.json').write_text(json.dumps(r,indent=2))
