"""Reimport UV1, inspect for overlaps via 2D separating axes, then emit indexed masks from the actual triangles."""
from pathlib import Path
import collections,json,struct,hashlib,sys,math
import numpy as np
from PIL import Image,ImageDraw
D=Path(__file__).resolve().parents[1]
dest=D/'maps'/'paint';dest.mkdir(exist_ok=True)
palette=json.loads((D/'maps'/'recipes.json').read_text())
lookup=['empty']+list(palette)
(dest/'index.json').write_text(json.dumps(lookup,indent=1))
def overlap(a,b):
 for poly in [a,b]:
  for (x,y),(s,t) in zip(poly,poly[1:]+poly[:1]):
   dx,dy=s-x,t-y
   pp=[dx*py-dy*px for px,py in a];qq=[dx*py-dy*px for px,py in b]
   if min(max(pp),max(qq))-max(min(pp),min(qq))<1e-6:return False
 return True
def check(f):
 data=f.read_bytes();l=struct.unpack_from('<I',data,12)[0]
 j=json.loads(data[20:20+l]);blob=data[28+l:]
 def attr(k):
  z=j['accessors'][k];typ={5123:'<u2',5125:'<u4',5126:'<f4'}[z['componentType']]
  q=j['bufferViews'][z['bufferView']]
  assert 'byteStride' not in q
  return np.frombuffer(blob,dtype=typ,count=z['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[z['type']],offset=q.get('byteOffset',0)+z.get('byteOffset',0)).reshape(z['count'],-1)
 stats=[];h=hashlib.sha256()
 for o in j['nodes']:
  if 'mesh' not in o:continue
  ex=o.get('extras',{});name=ex.get('paintAtlas');tr=0
  if name:
   size=ex['paintPixels']
   mask=Image.new('P',(size,size),0)
   mask.putpalette([0,0,0]+sum([list(bytes.fromhex(palette[k][1])) for k in lookup[1:]],[]))
   draw=ImageDraw.Draw(mask);bins=collections.defaultdict(list);clashes=0;area=0.
  for prim in j['meshes'][o['mesh']]['primitives']:
   att=prim['attributes'];idx=attr(prim['indices']).reshape(-1,3)
   k=j['materials'][prim['material']]['name'].split(' | ')[-1]
   h.update(k.encode())
   for prop in ('POSITION','NORMAL','TEXCOORD_0'):
    h.update(attr(att[prop])[idx].tobytes())
   if not name:continue
   uv=attr(att['TEXCOORD_1'])[idx].astype(np.float64)*size
   assert uv.min()>3.99 and uv.max()<=size-3.99
   a=uv[:,1,:]-uv[:,0,:];b=uv[:,2,:]-uv[:,0,:]
   det=abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]);assert det.min()>1e-7;area+=det.sum()/2
   for row in uv.tolist():
    tr+=1
    a,b=zip(*row)
    x1=min(a);x2=max(a);y1=min(b);y2=max(b)
    seen=set()
    for x in range(int(x1/64),int(x2/64)+1):
     for y in range(int(y1/64),int(y2/64)+1):
      for num,p,lo,hi,bm,tp in bins[(x,y)]:
       if num in seen or x1>=hi or x2<=lo or y1>=tp or y2<=bm:continue
       seen.add(num)
       clashes+=int(overlap(p,row))
      bins[(x,y)].append((tr,row,x1,x2,y1,y2))
    draw.polygon([tuple(p) for p in row],fill=lookup.index(k))
  if name:
   mask.save(dest/name,transparency=0,bits=4)
   stats.append(dict(page=name,pixels=size,triangles=tr,overlap_pairs=clashes,filled_ratio=round(float(area/size**2),4)))
   print(stats[-1],flush=True);assert not clashes
 return dict(file=f.name,pages=stats,expanded_geometry_normal_uv0_sha=h.hexdigest())
r=[check(f) for f in sorted((D/'glb').glob('*.glb'))]
assert len(r)==3 and all(len(p['pages'])==4 for p in r)
(D/'qa'/'atlas.json').write_text(json.dumps(r,indent=2))
