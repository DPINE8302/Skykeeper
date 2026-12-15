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
def fragments(f,tags=None,geometry=False):
 data=f.read_bytes();l=struct.unpack_from('<I',data,12)[0]
 j=json.loads(data[20:20+l]);blob=data[28+l:]
 def view(k):
  z=j['bufferViews'][k];off=z.get('byteOffset',0);return blob[off:off+z['byteLength']]
 def attr(k):
  z=j['accessors'][k];typ={5123:'<u2',5125:'<u4',5126:'<f4'}[z['componentType']]
  return np.frombuffer(view(z['bufferView']),np.dtype(typ),offset=z.get('byteOffset',0)).reshape(z['count'],-1)
 result=[]
 def visit(i,t,R):
  node=j['nodes'][i];t=t+R@np.array(node.get('translation',[0,0,0]))
  from scipy.spatial.transform import Rotation
  R=R@Rotation.from_quat(node.get('rotation',[0,0,0,1])).as_matrix()
  assert 'matrix' not in node and np.allclose(node.get('scale',[1,1,1]),1)
  if 'mesh' in node:
   for p in j['meshes'][node['mesh']]['primitives']:
    a=p['attributes'];xyz=attr(a['POSITION'])@R.T+t;norm=attr(a['NORMAL'])@R.T;uv=attr(a['TEXCOORD_0'])
    if geometry:
     result.append((xyz,norm,uv,attr(p['indices']).reshape(-1,3),None));tags.append(node['name']);continue
    material=j['materials'][p['material']];tex=material['pbrMetallicRoughness']['baseColorTexture']['index']
    image=j['images'][j['textures'][tex]['source']]
    pix=np.array(Image.open(io.BytesIO(view(image['bufferView']))).convert('RGB'))
    result.append((xyz,norm,uv,attr(p['indices']).reshape(-1,3),pix))
    if tags is not None:tags.append(node['name'])
  for k in node.get('children',[]):visit(k,t,R)
 for i in j['scenes'][0]['nodes']:visit(i,np.zeros(3),np.eye(3))
 return result
def frame(fs,eye,span,y0,persp,S=1260,size=416):
 rgb=np.zeros((S,S,3),np.uint8);rgb[:]=[240,237,227];z=np.full((S,S),-1.e9)
 w=np.array(eye)/np.linalg.norm(eye);u=np.cross([0.,1.,0.],w);u/=np.linalg.norm(u);v=np.cross(w,u);A=np.stack([u,v,w]).T
 for p,n,uv,idx,tile in fs:
  q=(p-[0,y0,0])@A
  if persp:q[:,:2]/=1-q[:,2:3]/(span*1.96)
  q[:,0]=S*(.5+q[:,0]/span);q[:,1]=S*(.5-q[:,1]/span)
  data=np.ascontiguousarray(np.concatenate([q,n@A,uv],axis=1)[idx],np.float64)
  render(data.ctypes.data,len(data),tile.ctypes.data,tile.shape[1],tile.shape[0],z.ctypes.data,rgb.ctypes.data,S)
 return Image.fromarray(rgb).resize((size,size),Image.Resampling.LANCZOS)
def title(g,x,y,text,size,c='#1a3648',anchor='la'):
 face=ImageFont.truetype('DejaVuSans.ttf',size);g.text((x,y),text,font=face,fill=c,anchor=anchor)
def output():
 records=json.loads((D/'qa'/'audit.json').read_text());recipes=json.loads((D/'maps'/'recipes.json').read_text())
 for k,tag in enumerate(('AST-08','AST-11')):
  paper=Image.new('RGB',(1900,1915),'#fbf8ef');g=ImageDraw.Draw(paper)
  def lab(*args):return title(g,*args)
  name=['PLUMB BOB','POLAR MOUNT'][k];dim=['120 × 300 × 120 mm','2000 × 1600 × 2000 mm'][k]
  lab(64,46,'STILL POINT    /    '+name,45)
  lab(1817,65,'SK–48     •     '+tag+'    /    '+dim,25,'#a56a2e','ra')
  for i,t in enumerate(('PERSPECTIVE','FRONT    +Z','SIDE    +X','REAR    −Z')):lab(65+453*i,139,t,21)
  for l,rec in enumerate(records[3*k:3*k+3]):
   fs=fragments(D/'glb'/rec['file'])
   span=.341 if not k else 2.33
   for j,eye in enumerate([(.6,.35,1.3) if not k else (.58,.39,1.1),(0,0,1),(1,0,0),(0,0,-1)]):
    paper.paste(frame(fs,eye,span*(1.078 if not j else 1),-.116 if not k else .789,j==0),(65+453*j,184+481*l))
   lab(65,608+481*l,'LOD '+str(l)+'     /     '+format(rec['triangles'],',')+' tris',22)
   lab(65+453,608+481*l,'UV0     /     '+str(rec['texelsPerM_weighted'])+' px/m',22)
   lab(65+906,608+481*l,'Separate paint pages    /    2',22)
   lab(65+1359,608+481*l,'Swing and trim' if not k else 'Azimuth and altitude',22)
  lab(65,1648,'SHARED RECIPE     /     ALBEDO   +   ORM',22,'#a56a2e')
  for i,(name,v) in enumerate(recipes.items()):
   x=65+302*i
   for j,channel in enumerate(('BaseColor','ORM')):
    surf=Image.open(D/'maps'/(name+'_'+channel+'.png'));paper.paste(surf.resize((134,112),Image.Resampling.LANCZOS),(x+j*138,1692))
   lab(x,1818,v[0]+'   /   '+name,20)
  lab(65,1870,'Direct-light diagnostic raster from exported geometry. Each plate fitted separately. Base colour sRGB; linear ORM. Not Unity.',18)
  paper.save(D/'qa'/(tag+'-views.png'))
if __name__=='__main__':output()
