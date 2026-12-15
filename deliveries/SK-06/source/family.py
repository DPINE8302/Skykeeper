"""Orthographic silhouettes of the *exported* GLBs; no concept art or stand-ins."""
from pathlib import Path
import matplotlib as mpl;mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle,Circle
import numpy as np, json, struct
from PIL import Image
D=Path(__file__).resolve().parents[1]
def polys(path,angle):
 data=path.read_bytes();l=struct.unpack_from('<I',data,12)[0]
 j=json.loads(data[20:20+l]);blob=data[28+l:]
 def read(k):
  z=j['accessors'][k];src=j['bufferViews'][z['bufferView']];off=src.get('byteOffset',0)+z.get('byteOffset',0)
  a=blob[off:off+src['byteLength']];t={5123:'<u2',5125:'<u4',5126:'<f4'}[z['componentType']]
  return np.frombuffer(a,np.dtype(t)).reshape(z['count'],-1)
 arr=[]
 def child(i,o):
  n=j['nodes'][i];o=o+np.array(n.get('translation',[0,0,0]))
  assert not any(k in n for k in ('matrix','rotation','scale'))
  if 'mesh' in n:
   for p in j['meshes'][n['mesh']]['primitives']:
    xyz=read(p['attributes']['POSITION'])+o
    idx=read(p['indices']).reshape(-1,3).astype(int);a=np.radians(angle)
    arr.append(np.stack([xyz[:,0]*np.cos(a)+xyz[:,2]*np.sin(a),xyz[:,1]],1)[idx])
  for k in n.get('children',[]):child(k,o)
 for k in j['scenes'][0]['nodes']:child(k,np.zeros(3))
 return np.concatenate(arr,axis=0)
fg='#163749';bg='#fbf8ef';gold='#af6c25';f=plt.figure(figsize=(12,9.5),facecolor=bg)
f.text(.05,.94,'SUNSPIRE   /   LOWER MIRROR',size=21,color=fg,family='serif')
f.text(.95,.948,'SK-06     •     01     /     02     /     04',ha='right',size=10,color=gold)
f.text(.05,.906,'Actual exported silhouettes at the same scale.  Each amber line marks a 1.72 m height reference, not a game character.',color=fg,size=10)
for l in range(3):
 a=f.add_axes([.052,.229+(2-l)*.218,.90,.20]);a.axis('off');a.set_aspect('equal');a.set_xlim(-.5,23.5);a.set_ylim(-.6,5.5)
 a.hlines(0,-.3,23,color='#ccb689',lw=.75)
 for k,x,ang in [('01',3,28),('02',8.2,42),('04',12.0,22),('01',15.1,90),('02',17.6,90),('04',20.3,90)]:
  p=polys(D/'glb'/f'OPT-{k}_LOD{l}.glb',ang);p[:,:,0]+=x;p[:,:,1]-=p[:,:,1].min()
  a.add_collection(PolyCollection(p,facecolors=fg,edgecolors=fg,linewidths=.19))
 a.vlines(22.4,0,1.72,color=gold,lw=2);a.hlines([0,1.72],22.21,22.59,color=gold,lw=1.1)
 a.text(22.5,4.75,'LOD '+str(l),ha='right',size=10,color=gold,weight='bold')
 for x,t in ((3,'CONCAVE MIRROR'),(8.2,'TILTING FORK'),(12,'PRISM'),(17.7,'SIDE ELEVATIONS')):a.text(x,-.4,t,ha='center',size=7,color=fg)
f.text(.05,.184,'Surface palette     /     actual base-colour tiles',size=13,color=fg,family='serif')
for i,(k,t) in enumerate([('Brass','04  Brass'),('Bronze','08  Bronze'),('Burnish','04  Wear'),('Bowl','04  Polish'),('Ashlar','01  Ashlar'),('Lapis','03  Lapis'),('Prism','27  Lens')]):
 a=f.add_axes([.051+i*.13,.065,.117,.097]);a.axis('off');a.imshow(Image.open(D/'maps'/(k+'_BaseColor.png')),aspect='auto');f.text(.051+i*.13,.044,t,size=9,color=fg)
f.savefig(D/'qa'/'family.png',dpi=145)
