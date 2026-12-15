"""Create optional shared-atlas runtime GLBs. Preserve original tiles, UV phase, node order, attributes and geometry.
Only duplicate a vertex at a wrap discontinuity. No source masters are changed.
"""
import io,struct,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from maps import M
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out/atlas'
OUT.mkdir(exist_ok=True)
def footprints():
 lookup={f'MAT-{parts[0]}_{parts[1]}':k for k,parts in M.items()};need={}
 for f in sorted((ROOT/'out').glob('*-*_LOD*.glb')):
  b=f.read_bytes();ln=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+ln]);base=ln+28
  def read(i,n):
   a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
   assert not v.get('byteStride')
   return np.frombuffer(b,{5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*n,offset=base+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],n)
  for mesh in j['meshes']:
   for p in mesh['primitives']:
    k=lookup[j['materials'][p['material']]['name']];r=M[k][-1]
    uv=read(p['attributes']['TEXCOORD_0'],2).astype(float)
    faces=read(p['indices'],1).reshape(-1,3)
    local=uv[faces]-np.floor(uv[faces].min(1))[:,None,:]
    need[k]=np.maximum(need.get(k,[0,0]),np.ceil(local.max((0,1))*r).astype(int))
 return need
W,H=2048,2048;pad=10
def pack():
 regions={};floor=np.zeros(W,dtype=int)
 for k,(w,h) in sorted(footprints().items(),key=lambda v: -v[1][1]):
  w=int(w)+2*pad;h=int(h)+2*pad
  y,x=min((int(np.max(floor[i:i+w])),i) for i in range(0,W+1-w,4))
  assert y+h<=H,(k,x,y,w,h)
  regions[k]=x,y,w,h;floor[x:x+w]=y+h
 return regions
regions=pack()
byName={};colors=np.zeros((H,W,3),np.uint8);orm=np.zeros_like(colors);orm[:,:,0]=255
taken=np.zeros((H,W),np.uint8)
for k,(x,y,w,h) in regions.items():
 i,n,c,m,s,r=M[k];byName[f'MAT-{i}_{n}']=k
 src=np.asarray(Image.open(ROOT/f'out/maps/{k}.png'))
 assert src.shape==(r,r,3)
 v,u=np.mgrid[:h,:w];colors[y:y+h,x:x+w]=src[(v-pad)%r,(u-pad)%r]
 orm[y:y+h,x:x+w,1:]=[round((1-s)*255),round(m*255)]
 taken[y:y+h,x:x+w]+=1
assert taken.max()==1
for name,pix in [('BaseColor',colors),('ORM',orm)]:Image.fromarray(pix).save(OUT/(name+'.png'),compress_level=6)
def dump(fn):
 b=fn.read_bytes();ln=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+ln]);base=ln+28
 def arr(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
  assert 'byteStride' not in v
  n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
  return np.frombuffer(b,{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*n,offset=base+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],n)
 new={k:j[k] for k in ['asset','scenes','scene','nodes']};new.update(accessors=[],bufferViews=[],textures=[],images=[],meshes=[])
 buf=bytearray()
 def view(payload,target=0):
  desc={'byteOffset':len(buf),'byteLength':len(payload),'buffer':0}
  if target:desc['target']=target
  new['bufferViews'].append(desc);buf.extend(payload);buf.extend(bytes((-len(buf))%4))
  return len(new['bufferViews'])-1
 def acc(a,index=False,bounds=False):
  a=a.astype('<u2' if index else '<f4');n=a.shape[1]
  obj=dict(bufferView=view(a.tobytes(),34963 if index else 34962),componentType=5123 if index else 5126,count=len(a),type={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4'}[n])
  if bounds:obj.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
  new['accessors'].append(obj);return len(new['accessors'])-1
 for i,name in enumerate(['BaseColor','ORM']):
  new['images'].append(dict(bufferView=view((OUT/(name+'.png')).read_bytes()),mimeType='image/png',name='SK45_'+name))
  new['textures'].append(dict(source=i))
 new['materials']=[{'name':'SK45_Mooring_PBR','doubleSided':True,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':1}},'extras':{'sources':list(byName)}}]
 kinds={};kinds['Surface']=0
 if 'extensionsUsed' in j:new['extensionsUsed']=j['extensionsUsed']
 for mtl in j['materials']:
  if mtl['name'] in ('MAT-42_Light','MAT-09_Glazing'):
   kinds[mtl['name']]=len(new['materials'])
   alt=dict(mtl)
   pbr=alt['pbrMetallicRoughness']
   pbr['baseColorTexture']={'index':0};pbr['metallicRoughnessTexture']={'index':1}
   pbr.pop('metallicFactor',None);pbr.pop('roughnessFactor',None)
   new['materials'].append(alt)
 oldP=totalTri=0;compared=0;maxerr=0
 for m in j['meshes']:
  mats=[];vertices=[];elems=[];offset=0
  for p in m['primitives']:
   oldP+=1
   label=j['materials'][p['material']]['name'];mats.append(label);k=byName[label];res=M[k][-1];x,y,w,h=regions[k]
   t=p['attributes'];f=arr(p['indices']).reshape(-1,3).astype(int);totalTri+=len(f);uv=arr(t['TEXCOORD_0']).astype(np.float64)
   shift=np.floor(uv[f].min(axis=1));ix=np.column_stack([f.flatten(),np.repeat(shift,3,axis=0)])
   keys,ind=np.unique(ix,axis=0,return_inverse=True)
   orig=keys[:,0].astype(int);phase=keys[:,1:];local=(uv[orig]-phase)*res
   assert np.all(local>=-1e-4) and np.all(local<=[w-2*pad,h-2*pad]),(k,local.max(0),w,h)
   atlas_uv=((local+[x+pad,y+pad])/[W,H]).astype(np.float32)
   err=np.abs((atlas_uv*[W,H]-[x+pad,y+pad])/res+phase-uv[orig])*res
   maxerr=max(maxerr,float(err.max()));compared+=len(orig)
   elems.append(ind.reshape(-1,1)+offset);offset+=len(keys)
   vertices.append(np.column_stack([arr(t['POSITION'])[orig],arr(t['NORMAL'])[orig],atlas_uv,arr(t['TANGENT'])[orig],arr(t['TEXCOORD_1'])[orig] if 'TEXCOORD_1' in t else np.zeros_like(atlas_uv)]))
  verts=np.vstack(vertices);indices=np.vstack(elems);assert len(verts)<65535
  attributes={'POSITION':acc(verts[:,:3],bounds=True),'NORMAL':acc(verts[:,3:6]),'TEXCOORD_0':acc(verts[:,6:8]),'TANGENT':acc(verts[:,8:12])}
  if np.any(verts[:,12:]):attributes['TEXCOORD_1']=acc(verts[:,12:])
  new['meshes'].append({'name':m['name'],'primitives':[{'material':kinds.get(mats[0],0),'indices':acc(indices,True),'attributes':attributes}],'extras':{'sourceSlots':mats}})
 new['buffers']=[{'byteLength':len(buf)}]
 txt=json.dumps(new,separators=(',',':')).encode();txt+=b' '*((-len(txt))%4)
 raw=struct.pack('<4sIII4s',b'glTF',2,28+len(txt)+len(buf),len(txt),b'JSON')+txt+struct.pack('<I4s',len(buf),b'BIN\0')+buf
 fname=OUT/fn.name;fname.write_bytes(raw)
 return dict(file=fn.name,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),triangles=totalTri,sourcePrimitives=oldP,runtimePrimitives=len(new['meshes']),uvSamples=compared,maxTexelDrift=maxerr)
rows=[dump(f) for f in sorted((ROOT/'out').glob('*-*_LOD*.glb'))]
print(rows)
(ROOT/'review/atlas.json').write_text(json.dumps(dict(size=[W,H],pad=pad,region_xywh=regions,results=rows),indent=2))







