"""Read UV1.x from each standalone and atlased hanging scarf in packed binary GLB."""
import json,struct,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent;stats=[]
for f in sorted((root/'out').rglob('HOM-06*.glb')):
 data=f.read_bytes();ln=struct.unpack_from('<I',data,12)[0];j=json.loads(data[20:20+ln]);mesh=next(m for m in j['meshes'] if m['name']=='TideScarf')
 def unpack(i,n):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];assert a['componentType']==5126 and not v.get('byteStride')
  return np.frombuffer(data,'<f4',count=n*a['count'],offset=ln+28+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],n)
 vals=[]
 for p in mesh['primitives']:
  attr=p['attributes'];y=unpack(attr['POSITION'],3)[:,1];uv=unpack(attr['TEXCOORD_1'],2)
  assert np.allclose(uv[:,0],np.clip((-.084-y)/.608,0,1)**2,atol=1e-5)
  vals.extend(uv[:,0].tolist())
 assert min(vals)<.002 and max(vals)>.8
 stats.append(dict(name=str(f.relative_to(root)),vertices=len(vals),min=min(vals),max=max(vals)))
assert len(stats)==6
(root/'review/hem.json').write_text(json.dumps(stats,indent=2))
print('FIT hem',len(stats))
