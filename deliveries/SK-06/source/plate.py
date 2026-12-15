"""Diagnostic plate from shipped GLBs; simple direct light, not Unity or the Cycles showcase."""
import ctypes as C, tempfile, subprocess, os
from pathlib import Path
exec((Path(__file__).resolve().parent/'audit.py').read_text().split('def audit(')[0])
from PIL import ImageDraw,ImageFont
with tempfile.TemporaryDirectory() as temp:
 so=Path(temp)/'raster.so'
 subprocess.run(['g++','-O2','-fPIC','-shared',str(D/'source'/'plate.cpp'),'-o',str(so)],check=True)
 render=C.CDLL(str(so)).paint
render.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int];render.restype=None
def fragments(f):
 data=f.read_bytes();l=struct.unpack_from('<I',data,12)[0]
 j=json.loads(data[20:20+l]);blob=data[28+l:]
 def view(k):
  z=j['bufferViews'][k];off=z.get('byteOffset',0);return blob[off:off+z['byteLength']]
 def attr(k):
  z=j['accessors'][k];typ={5123:'<u2',5125:'<u4',5126:'<f4'}[z['componentType']]
  return np.frombuffer(view(z['bufferView']),np.dtype(typ),offset=z.get('byteOffset',0)).reshape(z['count'],-1)
 result=[]
 def visit(i,t):
  node=j['nodes'][i];t=t+np.array(node.get('translation',[0,0,0]))
  if 'mesh' in node:
   for p in j['meshes'][node['mesh']]['primitives']:
    a=p['attributes'];xyz=attr(a['POSITION'])+t;norm=attr(a['NORMAL']);uv=attr(a['TEXCOORD_0'])
    material=j['materials'][p['material']];tex=material['pbrMetallicRoughness']['baseColorTexture']['index']
    image=j['images'][j['textures'][tex]['source']]
    pix=np.array(Image.open(io.BytesIO(view(image['bufferView']))).convert('RGB'))
    result.append((xyz,norm,uv,attr(p['indices']).reshape(-1,3),pix))
  for k in node.get('children',[]):visit(k,t)
 for i in j['scenes'][0]['nodes']:visit(i,np.zeros(3))
 return result
def frame(fs,eye,span,y0,persp):
 S=1260;rgb=np.zeros((S,S,3),np.uint8);rgb[:]=[240,237,227];z=np.full((S,S),-1.e9)
 w=np.array(eye)/np.linalg.norm(eye);u=np.cross([0.,1.,0.],w);u/=np.linalg.norm(u);v=np.cross(w,u);A=np.stack([u,v,w]).T
 for p,n,uv,idx,tile in fs:
  q=(p-[0,y0,0])@A
  if persp:q[:,:2]/=1-q[:,2:3]/(span*1.96)
  q[:,0]=S*(.5+q[:,0]/span);q[:,1]=S*(.5-q[:,1]/span)
  data=np.ascontiguousarray(np.concatenate([q,n@A,uv],axis=1)[idx],np.float64)
  render(data.ctypes.data,len(data),tile.ctypes.data,tile.shape[1],tile.shape[0],z.ctypes.data,rgb.ctypes.data,S)
 return Image.fromarray(rgb).resize((416,416),Image.Resampling.LANCZOS)
im=Image.new('RGB',(1900,1654),'#fbf8ef');g=ImageDraw.Draw(im)
def label(x,y,s,size,c='#1c3447'):
 try:font=ImageFont.truetype('DejaVuSans.ttf',size)
 except:font=ImageFont.load_default(size=size)
 g.text((x,y),s,fill=c,font=font)
label(60,46,'SUNSPIRE    /    OBSERVATION PLATE',45)
label(1388,62,'SK–06     •     GLB     /     LOD 0',25,'#a56a2e')
for i,q in enumerate(('PERSPECTIVE','FRONT  +Z','SIDE  +X','REAR  −Z')):label(65+453*i,139,q,21)
for k,(name,desc,span,y) in enumerate([('01','Concave mirror',5.8,0),('02','Tilting fork',4.75,2),('04','Prism receiver',2.78,1)]):
 fs=fragments(D/'glb'/('OPT-'+name+'_LOD0.glb'))
 for i,eye in enumerate([(1,.42,1.37),(0,0,1),(1,0,0),(0,0,-1)]):
  im.paste(frame(fs,eye,span,y,i==0),(65+453*i,184+481*k))
 label(65,608+481*k,'OPT–'+name+'     '+desc,22)
label(1150,1570,'Scaled to fit each row  /  Diagnostic lighting, not Unity',20,'#a56a2e')
im.save(D/'qa'/'views.png')
