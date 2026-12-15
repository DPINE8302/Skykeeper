"""SK-06 · Sunspire | Sol. Original metric construction in glTF coordinates.
Blender 4.3.2 --background --factory-startup --python make.py -- [01|02|04|all]
"""
import bpy,math,json,sys
from pathlib import Path
from math import cos,sin,pi,sqrt,hypot,radians
from mathutils import Vector as V, Matrix, Quaternion
D=Path(__file__).resolve().parents[1]; TAU=2*pi
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system='METRIC'
sel=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'all'
mats={};scales={}
def texture(nt,tex,cs):
 i=bpy.data.images.load(str(D/'maps'/tex),check_existing=True);i.colorspace_settings.name=cs
 n=nt.nodes.new('ShaderNodeTexImage');n.image=i;return n
def principled(k,n,c,metal,rough):
 mat=bpy.data.materials.new(n);mat.use_nodes=True;nt=mat.node_tree;p=nt.nodes.get('Principled BSDF');p.location=(120,180)
 nt.nodes.get('Material Output').location=(450,180)
 a=[(v/255.)**2.2 for v in bytes.fromhex(c)]+[1];mat.diffuse_color=a;p.inputs['Base Color'].default_value=a
 p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;mats[k]=mat
 return nt,p
for k,(id,c,m,s,w) in json.loads((D/'maps'/'recipes.json').read_text()).items():
 nt,p=principled(k,id+' | '+k,c,m,1-s);scales[k]=w
 col=texture(nt,k+'_BaseColor.png','sRGB');col.location=(-500,480)
 orm=texture(nt,k+'_ORM.png','Non-Color');orm.location=(-500,80)
 sep=nt.nodes.new('ShaderNodeSeparateColor');sep.location=(-160,20)
 nt.links.new(col.outputs['Color'],p.inputs['Base Color']);nt.links.new(orm.outputs['Color'],sep.inputs[0])
 nt.links.new(sep.outputs[1],p.inputs['Roughness']);nt.links.new(sep.outputs[2],p.inputs['Metallic'])
nt,p=principled('Glass','MAT-27 | Star cut','b6eaf6',0,.07)
img=texture(nt,'Prism_BaseColor.png','sRGB');img.location=(-330,120)
nt.links.new(img.outputs['Color'],p.inputs['Base Color']);scales['Glass']=1.
for k,c in [('Fixed','5585b4'),('Motion','df9e39'),('Trigger','25a875')]:
 principled(k,'Proxy | '+k,c,0,.6);scales[k]=1
def b(p):return (p[0],-p[2],p[1])
def empty(n,loc=(0,0,0),par=None,kind='PLAIN_AXES'):
 o=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(o)
 o.parent=par;o.location=b(loc);o.empty_display_type=kind;o.empty_display_size=.15;return o
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));O=V((0,0,0))
def axes(ax):
 if type(ax)==str:return {'z':(X,Y,Z),'x':(Y,Z,X),'y':(X,-Z,Y)}[ax]
 return ax
def level(h,m,l):return [h,m,l][L]
def tick(k,n):return TAU*k/n
class Build:
 def __init__(self):
  self.v=[];self.f=[];self.uv=[];self.m=[];self.s=[]
 def vert(self,p):self.v.append(b(p));return len(self.v)-1
 def face(self,ids,uv,k,s=False):
  self.f.append(ids);self.uv.extend([(u/scales[k],v/scales[k]) for u,v in uv]);self.m.append(k);self.s.append(s)
 def solid(self,name,par,loc=(0,0,0)):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
  keys=sorted(set(self.m))
  for k in keys:me.materials.append(mats[k])
  for f,m,s in zip(me.polygons,self.m,self.s):f.material_index=keys.index(m);f.use_smooth=s
  uv=me.uv_layers.new(name='MetricUV')
  for i,z in enumerate(self.uv):uv.data[i].uv=z
  if any(self.s):
   me.set_sharp_from_angle(angle=radians(44))
  o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.parent=par;o.location=b(loc)
  return o
 def revolve(self,origin,axis,profile,n,material,ang=0,smooth=True,closed=False):
  a,b0,d=axes(axis);o=V(origin);rings=[]
  for r,h in profile:
   if r<1e-7:rings.append([self.vert(o+h*d)]*n)
   else:rings.append([self.vert(o+h*d+r*(cos(ang+tick(j,n))*a+sin(ang+tick(j,n))*b0)) for j in range(n)])
  v=0
  for i in range(len(profile)-1+int(closed)):
   ip=(i+1)%len(profile);r0,h0=profile[i];r1,h1=profile[ip]
   if not r0 and not r1:continue
   q=rings[i];t=rings[ip];w=v+hypot(r1-r0,h1-h0)
   for j in range(n):
    jp=(j+1)%n
    if abs(h1-h0)<1e-8 or min(r0,r1)<1e-6 or abs(r1-r0)>2.5*abs(h1-h0):
     uv=[(r*cos(tick(u,n)),r*sin(tick(u,n))) for r,u in [(r0,j),(r0,j+1),(r1,j+1),(r1,j)]]
    else:
     ds=TAU*(r0+r1)/2/n
     uv=[(ds*j,v),(ds*(j+1),v),(ds*(j+1),w),(ds*j,w)]
    ids=[q[j],q[jp],t[jp],t[j]]
    if r0<1e-7:ids.pop(0);uv.pop(0)
    if r1<1e-7:ids.pop(-1);uv.pop(-1)
    k=material(i,j) if callable(material) else material[i%len(material)] if type(material)==list else material
    self.face(ids,uv,k,smooth)
   v=w
 def cyl(self,o,axis,r,h,n,k,t=0,ang=0,smooth=True):
  a=h/2
  if t>0:profile=[(0,-a),(r-t,-a),(r,-a+t),(r,a-t),(r-t,a),(0,a)]
  else:profile=[(0,-a),(r,-a),(r,a),(0,a)]
  self.revolve(o,axis,profile,n,k,ang,smooth)
 def ring(self,o,axis,r,R,w,n,k,t=0,ang=0,smooth=True):
  h=w/2
  if t>0:q=[(r,-h+t),(r+t,-h),(R-t,-h),(R,-h+t),(R,h-t),(R-t,h),(r+t,h),(r,h-t)]
  else:q=[(r,-h),(R,-h),(R,h),(r,h)]
  self.revolve(o,axis,q,n,k,ang,smooth,True)
 def panel(self,origin,axis,pts,th,k):
  a,b0,d=axes(axis);o=V(origin)
  if sum(x*Y1-y*X1 for (x,y),(X1,Y1) in zip(pts,pts[1:]+pts[:1]))<0:pts=list(reversed(pts))
  rr=[[self.vert(o+u*a+v*b0+h*d) for u,v in pts] for h in (-th/2,th/2)]
  self.face(rr[1],pts,k);self.face(rr[0][::-1],pts[::-1],k)
  for i,(u,v) in enumerate(pts):
   j=(i+1)%len(pts);dist=hypot(pts[j][0]-u,pts[j][1]-v)
   self.face([rr[0][i],rr[0][j],rr[1][j],rr[1][i]],[(0,0),(dist,0),(dist,th),(0,th)],k)
 def box(self,origin,size,k,axis='z',e=0):
  x,y,z=[r/2 for r in size]
  e=min(e,.75*min(x,y))
  pts=[(-x,-y),(x,-y),(x,y),(-x,y)] if not e else [(-x+e,-y),(x-e,-y),(x,-y+e),(x,y-e),(x-e,y),(-x+e,y),(-x,y-e),(-x,-y+e)]
  self.panel(origin,axis,pts,z*2,k)
 def rail(self,path,wide,th,k):
  # profile path as (point, unit lateral, unit normal); cross-section X cross Y follows tangent
  rr=[];z0=0
  for i,(p,d,h) in enumerate(path):
   rr.append([self.vert(p+u*d+v*h) for u,v in [(-wide/2,-th/2),(wide/2,-th/2),(wide/2,th/2),(-wide/2,th/2)]])
   if i:
    z1=z0+(p-path[i-1][0]).length
    for j in range(4):
     jp=(j+1)%4;w=wide if j%2==0 else th
     self.face([rr[i-1][j],rr[i-1][jp],rr[i][jp],rr[i][j]],[(0,z0),(w,z0),(w,z1),(0,z1)],k)
    z0=z1
  uv=[(0,0),(wide,0),(wide,th),(0,th)]
  self.face(rr[0][::-1],uv[::-1],k);self.face(rr[-1],uv,k)
A='Brass';B='Bronze';G='Burnish';M='Bowl';I='Ashlar';J='Lapis'
def mirror(parent):
 m=Build();n=level(96,64,32);d=level(11,7,5)
 curve=lambda r:.445*(r/2.34)**2
 rs=[2.34*i/d for i in range(d+1)]
 profile=[(r,curve(r)-.088) for r in rs]+[(r,curve(r)) for r in reversed(rs)]
 m.revolve(O,'z',profile,n,lambda i,j: M if i>d else B if i==d else (A if (j//(n//16))%4!=1 else G))
 # Heavy rolled lip; recessed cobalt enamel belt between brass fillets.
 q=[(2.315,.336),(2.38,.328),(2.45,.351),(2.5,.401),(2.5,.435),(2.477,.445),(2.477,.485),(2.5,.493),(2.5,.518),(2.478,.54),(2.397,.54),(2.383,.525),(2.327,.496),(2.315,.451)]
 if L==1:q=[(2.30,.336),(2.447,.351),(2.5,.401),(2.5,.507),(2.47,.54),(2.385,.54),(2.30,.45)]
 if L==2:q=[(2.30,.336),(2.5,.393),(2.5,.54),(2.30,.47)]
 m.revolve(O,'z',q,n,level([B,A,G,A,G,J,G,A,G,A,G,B,G,A],[A,G,A,G,A,B,A],[A,A,G,B]),closed=True)
 # Back hub ends precisely on a planar 460 mm mounting socket.
 prof=[(0,-.46),(.307,-.46),(.325,-.432),(.325,-.371),(.4,-.342),(.403,-.298),(.485,-.269),(.535,-.248),(.535,-.198),(.64,-.163),(.674,-.114),(.674,-.085),(.61,-.027),(0,-.027)]
 if L:prof=[(0,-.46),(.325,-.46),(.325,-.35),(.54,-.22),(.669,-.15),(.67,-.03),(0,-.03)]
 m.revolve(O,'z',prof,level(48,32,20),level([B,G,A,B,G,J,A,G,A,G,B,A,A],[B,A,G,A,B,B],[B,A,G,A,B,B]))
 if L<2:
  for r in ([1.18,1.91] if L==0 else [1.76]):
   m.ring((0,0,curve(r)-.102),'z',r-.018,r+.018,.052,level(80,48,24),A)
  for j in range(16):
   a=tick(j,16);u=cos(a)*X+sin(a)*Y;w=-sin(a)*X+cos(a)*Y
   path=[]
   for t in range(level(7,4,2)):
    r=.59+1.77*t/(level(7,4,2)-1)
    path.append((r*u+(curve(r)-.101)*Z,w,Z))
   m.rail(path,.039,.048,G if j%4==0 else A)
   if L==0:
    m.cyl(.552*u-.194*Z,'z',.049,.071,6,G,smooth=False)
    m.cyl(2.39*u+.342*Z,'z',.032,.056,6,G,smooth=False)
    m.cyl(2.439*u+.546*Z,'z',.026,.018,8,G,smooth=False)
   for t in range(3 if L==0 else 1):
    a=tick(j+(t+1)/(4 if L==0 else 2),16);d1=cos(a)*X+sin(a)*Y;d2=-sin(a)*X+cos(a)*Y
    m.box(2.437*d1+.5405*Z,(.063 if t==1 else .034,.012,.005),B,(d1,d2,Z))
  if L==0:
   # Four inset registration diamonds, legible from the plate edge.
   for j in range(4):
    a=tick(j,4);u=cos(a)*X+sin(a)*Y;w=-sin(a)*X+cos(a)*Y
    m.panel(2.441*u+.557*Z,(u,w,Z),[(0,-.103),(.043,0),(0,.103),(-.043,0)],.013,J)
 max_depth=max(-pt[1] for pt in m.v)
 # Raised face hardware is included in overall depth by moving the exposed rim inward together.
 for h,(x,y,z) in enumerate(m.v):
  zz=-y
  if zz>.495:zz=.495+(zz-.495)*.045/(max_depth-.495)
  m.v[h]=(x,-zz,z)
 return m.solid('OPT-01 | Solar bowl',parent)
exec((D/'source'/'fork.py').read_text())
exec((D/'source'/'prism.py').read_text())
exec((D/'source'/'export.py').read_text())
