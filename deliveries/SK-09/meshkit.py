"""Original SK-09 procedural geometry. Author Z up / -Y front; GLB Y up / +Z front."""
import bpy,sys,os,math,random,numpy as np
from pathlib import Path
from math import pi,sin,cos,radians,sqrt,tau
from mathutils import Vector as V, Matrix as Mat, Quaternion as Quat
from maps import M
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
def clean():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.scene.unit_settings.system='METRIC'
 bpy.context.scene.render.threads_mode='FIXED'
 bpy.context.scene.render.threads=2
def material(k):
 i,tag,c,metal,smooth,res=M[k];name='MAT-'+i+'_'+tag
 if name in bpy.data.materials:return bpy.data.materials[name]
 m=bpy.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=1-smooth
 t=m.node_tree.nodes.new('ShaderNodeTexImage');t.location=(-410,340)
 img=bpy.data.images.load(str(ROOT/f'out/maps/{k}.png'),check_existing=True);img.pack()
 t.image=img;m.node_tree.links.new(t.outputs['Color'],p.inputs['Base Color'])
 if k=='glass':
  p.inputs['Alpha'].default_value=.105;m.surface_render_method='BLENDED'
 if k=='flare':
  p.inputs['Emission Color'].default_value=(1.,.33,.042,1.);p.inputs['Emission Strength'].default_value=12.
 return m
def empty(name,p=(0,0,0),parent=None):
 o=bpy.data.objects.new(name,None);o.empty_display_type='PLAIN_AXES';o.empty_display_size=.04
 bpy.context.collection.objects.link(o);o.parent=parent;o.location=p;return o
class Part:
 def __init__(self,name,origin=(0,0,0)):
  self.name=name; self.v=[];self.f=[];self.mat=[];self.uv=[];self.origin=V(origin);self.smooth=[];self.offset=.0
 def start(self):
  self.base=len(self.v);self.offset=(self.base*.273)%1
 def verts(self,pts):
  self.v.extend([V(pt)-self.origin for pt in pts])
 def face(self,inds,m,uv=None,smooth=False):
  g=[self.base+i for i in inds]
  self.f.append(g);self.mat.append(m);self.smooth.append(smooth)
  if uv is None:
   vs=[self.v[i] for i in g];e=vs[1]-vs[0];w=vs[-1]-vs[0]
   u=e.normalized();v=e.cross(w).normalized().cross(u)
   uv=[((q-vs[0]).dot(u),(q-vs[0]).dot(v)) for q in vs]
  dens=256/M[m][-1]
  self.uv.extend([(x*dens+self.offset,y*dens+self.offset*.75) for x,y in uv])
 def obj(self,parent):
  if not self.v:return
  b=bpy.data.meshes.new(self.name)
  b.from_pydata(self.v,[],self.f);b.update()
  keys=list(dict.fromkeys(self.mat))
  for k in keys:b.materials.append(material(k))
  uv=b.uv_layers.new(name='Surface256')
  uv.data.foreach_set('uv',np.asarray(self.uv,dtype=np.float32).flatten())
  for i,face in enumerate(b.polygons):
   face.material_index=keys.index(self.mat[i]);face.use_smooth=self.smooth[i]
  o=bpy.data.objects.new(self.name,b);bpy.context.collection.objects.link(o);o.location=self.origin;o.parent=parent
  print('TRIS',self.name,sum(len(x)-2 for x in self.f))
  return o
 def beam(self,A,B,w,d,m='pine',ch=.0,u=X,cap=None,wx=1.,dx=1.):
  a,b=V(A),V(B);z=(b-a).normalized();u=V(u)
  if abs(z.dot(u))>.998:u=Y
  v=z.cross(u).normalized();u=v.cross(z)
  r=w/2;s=d/2;ch=min(ch,r*.88,s*.88)
  if ch>0:P=[(-r+ch,-s),(r-ch,-s),(r,-s+ch),(r,s-ch),(r-ch,s),(-r+ch,s),(-r,s-ch),(-r,-s+ch)]
  else:P=[(-r,-s),(r,-s),(r,s),(-r,s)]
  n=len(P);self.start();self.verts([a+u*x+v*y for x,y in P]+[b+u*x*wx+v*y*dx for x,y in P])
  self.face(list(reversed(range(n))),cap or m);self.face(list(range(n,2*n)),cap or m)
  for i in range(n):
   j=(i+1)%n;self.face([i,j,j+n,i+n],m)
 def box(self,c,dims,m='pine',ch=0,long=2,cap=None):
  c=V(c);d=V(dims);axis=[X,Y,Z][long]
  self.beam(c-axis*d[long]/2,c+axis*d[long]/2,d[(long+1)%3],d[(long+2)%3],m,ch,[X,Y,Z][(long+1)%3],cap)
 def lathe(self,c,profile,m='gold',n=12,axis=Z,cap=True,close=False,smooth=False,phase=0,ex=1,ey=1):
  # profile follows the exterior bottom → top, then the interior. Radius,z.
  self.start();c=V(c);z=V(axis).normalized();u=Z if abs(z.dot(X))>.95 else X
  v=z.cross(u).normalized();u=v.cross(z);N=len(profile)
  around=[u*(ex*cos(phase+tau*i/n))+v*(ey*sin(phase+tau*i/n)) for i in range(n)]
  self.verts([c+D*r+z*a for r,a in profile for D in around])
  if cap and not close:
   self.face(list(reversed(range(n))),m if isinstance(m,str) else m[0])
   self.face(list(range((N-1)*n,N*n)),m if isinstance(m,str) else m[-1])
  t=0
  for j in range(N-1+int(close)):
   r1,a=profile[j];r2,b=profile[(j+1)%N];dt=math.hypot(r2-r1,b-a);l=j*n;h=((j+1)%N)*n
   for i in range(n):
    k=(i+1)%n; cyl1=around[i];cyl2=around[k];ds=(cyl2-cyl1).length
    self.face([l+i,l+k,h+k,h+i],m if isinstance(m,str) else m[j],
      [(ds*i*r1,t),(ds*(i+1)*r1,t),(ds*(i+1)*r2,t+dt),(ds*i*r2,t+dt)],smooth and abs(a-b)>abs(r1-r2)*.3)
   t+=dt
 def cyl(self,A,B,r,m='gold',n=10,smooth=True):
  v=V(B)-V(A);self.lathe(A,[(r,0),(r,v.length)],m,n,v,smooth=smooth)
 def tube(self,pts,r,m='gold',n=6,w=Y,closed=False,smooth=True):
  pts=[V(p) for p in pts];self.start();N=len(pts);d=0
  for j,p in enumerate(pts):
   tangent=(pts[min(j+1,N-1) if not closed else (j+1)%N]-pts[max(0,j-1) if not closed else j-1]).normalized()
   b=tangent.cross(V(w)).normalized();a=b.cross(tangent)
   self.verts([p+r*(a*cos(tau*i/n)+b*sin(tau*i/n)) for i in range(n)])
  if not closed:
   self.face(list(reversed(range(n))),m if isinstance(m,str) else m[0]);self.face(list(range((N-1)*n,N*n)),m if isinstance(m,str) else m[-1])
  for j in range(N-1+int(closed)):
   l=j*n;h=((j+1)%N)*n;dd=(pts[(j+1)%N]-pts[j]).length
   for i in range(n):
    k=(i+1)%n;f=tau*r/n
    self.face([l+i,l+k,h+k,h+i],m[j] if not isinstance(m,str) else m,[(f*i,d),(f*(i+1),d),(f*(i+1),d+dd),(f*i,d+dd)],smooth)
   d+=dd
 def coin(self,c,r,n=12):
  x,y,z=c;self.lathe(c,[(r,0),(r,.13*r),(.84*r,.23*r)],'gold',n,-Y,True)
  self.cyl((x,y-.22*r,z),(x,y-.265*r,z),r*.77,'blue',n)
  self.lathe((x,y-.265*r,z),[(r*.62,0),(r*.62,.05*r)],'gold',6,-Y,ex=.55,phase=pi/2)
 def tri(self):return sum(len(x)-2 for x in self.f)
def stage(asset,lod):
 clean();md=asset;name=f'{md}_LOD{lod}'
 root=empty(name)
 root['author']='Pippa | Skykeeper Refresh';root['units']='m';root['front']='+Z';root['assetID']=md
 return root
def finish(root,asset,lod):
 name=root.name;out=ROOT/'out'/name;sc=bpy.context.scene
 print('TOTAL',name,sum(len(p.vertices)-2 for o in sc.objects if o.type=='MESH' for p in o.data.polygons),flush=True)
 # Single collider recommendation belongs to the independent integration pass, not visible triangles.
 bpy.ops.wm.save_as_mainfile(filepath=str(out)+'.blend',compress=True)
 # Keep the editable source n-gons on disk; triangulate caps in memory for MikkTSpace.
 import bmesh
 for obj in sc.objects:
  if obj.type!="MESH":continue
  b=bmesh.new();b.from_mesh(obj.data)
  bmesh.ops.triangulate(b,faces=[face for face in b.faces if len(face.verts)>4])
  b.to_mesh(obj.data);b.free();obj.data.update()
 bpy.ops.export_scene.gltf(filepath=str(out)+'.glb',export_format='GLB',export_extras=True,
  export_yup=True,export_texcoords=True,export_apply=False,export_animations=False,export_cameras=False,
  export_normals=True,export_tangents=True,export_materials='EXPORT')


