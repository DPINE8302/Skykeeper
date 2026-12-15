"""Verify engraved major marks, all index stops, animation group identities, sampler and mapping reuse."""
from motion import *
from math import radians,sin,cos,hypot
from collections import Counter
records=[]
for f in sorted((D/'glb').glob('*.glb')):
 data=f.read_bytes();j=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
 imgs=[v['name']for v in j['images']]
 mats=j['materials'];samplers=j.get('samplers',[])
 def channel(v):return imgs[j['textures'][v['index']]['source']]
 for m in mats:
  p=m['pbrMetallicRoughness'];base=channel(p['baseColorTexture']);mix=channel(p['metallicRoughnessTexture'])
  assert base.startswith(m['name'].split(' | ')[-1]) and 'ORM'in mix,(m['name'],base,mix)
 assert all(s.get(key,10497)==10497 for s in samplers for key in ['wrapS','wrapT'])
 assert len({str(z)for z in samplers})<=1
 e=next(m for m in mats if 'Light'in m['name'])
 assert max(e.get('emissiveFactor',[0]))>0
 records.append(dict(file=f.name,submeshes=sum(len(z['primitives'])for z in j['meshes']),primitives_by_mesh={node['name']:len(j['meshes'][node['mesh']]['primitives'])for node in j['nodes']if 'mesh'in node},materials=len(mats),samplers=samplers,images=imgs,emission=e['emissiveFactor']))
# Continuous lower bound between a 52 mm contact ball at the use point and every moving group.
bounds=json.loads((D/'qa'/'envelope.json').read_text())
hand={}
for r in bounds:
 hand[r['file']]=min(hypot(max(0,.699-v['r_hi']),max(0,v['y_lo']-.789))-.052 for k,v in r['extents'].items()if k!='Fixed')
assert min(hand.values())>.018
# At every stop, rotate a real 1st-person observation around the instrument and check the raised pointer.
# Keep the 3 orbit arms in the actual exported park poses. The drawing shows major marks only.
im=Image.new('RGB',(1798,1094),'#fcf7ed');g=ImageDraw.Draw(im)
def txt(*args):return title(g,*args)
txt(56,36,'THE PROCESSION    /    Reading the dial',42)
txt(1734,51,'LOD 0     •     all eight numbered marks',22,'#92622c','ra')
results=[]
for slot in range(24):
 a=slot*15;v=sin(radians(a));w=cos(radians(a))
 eye=np.array([v*1.115,1.612,w*1.115]);aim=np.array([.632*v,.842,.632*w]);front=eye-aim;front/=np.linalg.norm(front)
 U=np.array([w,0.,-v]);V=np.cross(front,U);A=np.stack([U,V,front]).T
 S=750
 rgb=np.zeros((S,S,3),np.uint8);rgb[:]=[240,237,227];z=np.full((S,S),-1.e9)
 pieces=pose(dict(Ember_Y=0,Tide_Y=0,Ivory_Y=0,Index_Y=a))
 def project(p):
  q=(p-eye)@A;depth=-q[:,2]
  assert depth.min()>0
  q[:,0]=S*(.5+q[:,0]/(.298*depth));q[:,1]=S*(.5-q[:,1]/(.298*depth));q[:,2]=1/depth
  return q
 def submit(data):
  p,n,uv,idx,tile=data;q=project(p)
  c=np.ascontiguousarray(np.concatenate([q,n@A,uv],axis=1)[idx],np.float64)
  render(c.ctypes.data,len(c),tile.ctypes.data,tile.shape[1],tile.shape[0],z.ctypes.data,rgb.ctypes.data,S)
 for name,data in zip(names,pieces):
  if reader not in name:submit(data)
 saved=z.copy()
 for name,data in zip(names,pieces):
  if reader in name:submit(data)
 x,y,depth=project(np.array([[.61*v,.8605,.61*w]]))[0]
 x=int(round(x));y=int(round(y));delta=z>saved
 visible=bool(delta[y,x]);n=int(delta[y-7:y+8,x-7:x+8].sum())
 results.append(dict(slot=slot,deg=a,pointer_depth_wins=visible,pointer_pixels_15x15=n))
 if slot%3==0:
  x=56+429*((slot//3)%4);y=118+451*(slot//12)
  im.paste(Image.fromarray(rgb).resize((398,398),Image.Resampling.LANCZOS),(x,y))
  txt(x,y+404,f'{slot:02d}      /      {a:03d}°',20,'#91612f')
txt(56,1040,'Parked planets   /   observer moved around the register   /   magnified player view, not a puzzle solution or world camera',21)
im.save(D/'qa'/'register.png')
(D/'qa'/'register.json').write_text(json.dumps(dict(records=records,hand_to_motion_bound=hand,stops=results),indent=2))
print('Clear pointer stops:',sum(q['pointer_depth_wins'] for q in results),'of',len(results),'hand bounds',hand)
