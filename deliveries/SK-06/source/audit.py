"""Byte-level readback, metrics and acceptance fences independent of Blender."""
from pathlib import Path
from PIL import Image
import hashlib,io,json,struct,collections
import numpy as np
D=Path(__file__).resolve().parents[1]
targets={'OPT-01':[5,5,1],'OPT-02':[3,4,1.5],'OPT-04':[2,2,2]}
def audit(f):
 data=f.read_bytes();magic,ver,n,l,t=struct.unpack_from('<5I',data)
 assert magic==0x46546c67 and ver==2 and n==len(data) and t==0x4E4F534A
 j=json.loads(data[20:20+l]);blob=data[28+l:];assert not any('uri'in x for x in j['images']+j['buffers'])
 def view(k):
  z=j['bufferViews'][k];off=z.get('byteOffset',0);return blob[off:off+z['byteLength']]
 def attr(k):
  z=j['accessors'][k];typ={5123:'<u2',5125:'<u4',5126:'<f4'}[z['componentType']]
  q=np.frombuffer(view(z['bufferView']),np.dtype(typ),offset=z.get('byteOffset',0)).reshape(z['count'],-1)
  assert np.isfinite(q).all()
  return q.astype(np.float64) if typ=='<f4' else q.astype(int)
 sizes=[]
 for im in j['images']:
  pic=Image.open(io.BytesIO(view(im['bufferView'])));sizes.append(pic.size[0]);pic.verify()
 stats={};areas=[];amts=[];degen=0;tangent=0;badnorm=0;badwinding=0;tri=0;shells=[]
 for m in j['meshes']:
  edges=collections.Counter()
  for p in m['primitives']:
   att=p['attributes'];pos=attr(att['POSITION']);uv=attr(att['TEXCOORD_0']);no=attr(att['NORMAL']);ta=attr(att['TANGENT'])
   tangent+=int((np.abs(np.linalg.norm(ta[:,:3],axis=1)-1)>.01).sum())
   badnorm+=int((np.abs(np.linalg.norm(no,axis=1)-1)>.01).sum())
   idx=attr(p['indices']).reshape(-1,3)
   material=j['materials'][p['material']]
   tex=material['pbrMetallicRoughness']['baseColorTexture']['index']
   resolution=sizes[j['textures'][tex]['source']];tri+=len(idx)
   t=pos[idx];v=uv[idx]
   norms=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);fa=np.linalg.norm(norms,axis=1)*.5
   badwinding+=int(((norms*no[idx].mean(axis=1)).sum(axis=1)<0).sum())
   vec1=v[:,1]-v[:,0];vec2=v[:,2]-v[:,0];ua=np.abs((vec1[:,0]*vec2[:,1]-vec1[:,1]*vec2[:,0])*.5)
   degen+=int(((fa<1e-10)|(ua<1e-11)).sum())
   dens=resolution*np.sqrt(ua/fa)
   areas.extend(fa);amts.extend(dens)
   cl=material['name'];stats[cl]=stats.get(cl,0)+len(idx)
   pts=[tuple(x) for x in np.round(pos,6)]
   for a,b,c in idx:
    for i,k in [(a,b),(b,c),(c,a)]:edges[tuple(sorted([pts[i],pts[k]]))]+=1
  shells.append({'name':m['name'],'boundaryEdgesAt1um':sum(ct==1 for ct in edges.values()),'coincidentEdgesAt1um':sum(ct>2 for ct in edges.values())})
 assert tri<=[18000,7000,2000][int(f.stem[-1])] and degen==0 and badnorm==0
 return dict(file=f.name,sha256=hashlib.sha256(data).hexdigest(),triangles=tri,surfaces=stats,images=len(sizes),externalRefs=0,texelsPerM_weighted=round(float(np.average(amts,weights=areas)),2),degenerate=degen,badNormals=badnorm,badTangents=tangent,backwardsNormals=badwinding,shells=shells)
records=[audit(p) for p in sorted((D/'glb').glob('OPT-*_LOD*.glb'))]
clean=json.loads((D/'qa'/'reimport.json').read_text())
assert len(records)==len(clean)==9
for a,b in zip(records,clean):
 assert a['file']==b['file'] and a['triangles']==b['triangles'] and b['dimensions']==targets[a['file'][:6]] and not b['missingImages']
for x in json.loads((D/'qa'/'sweep.json').read_text()):
 assert len(x['tests'])==38 and x['floorMin_m']>1
 for t in x['tests']:assert not(t['dishFoot'] or t['dishHand'] or t['shaftFixed'][0] or t['dishFixed'][0] or t['handwheelFixed'][0])
for x in json.loads((D/'qa'/'path.json').read_text()):
 assert set(x['incoming_hits_m'])=={'mirror'} and set(x['outgoing_hits_m'])=={'crystal'}
 assert len(x['receiver_yaw'])==61 and len(x['base_yaw'])==61
 assert not any(v for t in x['receiver_yaw']+x['base_yaw'] for k,v in t.items() if k!='degrees')
coll=json.loads((D/'qa'/'proxies.json').read_text())
assert len(coll['meshes'])==14 and not any(t['intersections'] for t in coll['elevation'])
(D/'qa'/'audit.json').write_text(json.dumps(records,indent=2))
for x in records:print(x['file'],x['triangles'],x['texelsPerM_weighted'],x['badTangents'],x['backwardsNormals'],[(v['boundaryEdgesAt1um'],v['coincidentEdgesAt1um']) for v in x['shells']])
