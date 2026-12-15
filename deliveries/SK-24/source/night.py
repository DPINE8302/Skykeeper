# Isolated review stage: all data outside AST-02's export tree.
import random
rng=random.Random(7206)
def box(loc,sz,m,bev=.0,angle=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=b(loc))
 q=bpy.context.object;q.data.materials.append(m)
 for v in q.data.vertices:v.co.x*=sz[0];v.co.y*=sz[2];v.co.z*=sz[1]
 if bev:
  md=q.modifiers.new('Cut edge','BEVEL');md.width=bev;md.segments=2
 q.rotation_euler.z=angle;return q
def polygon(loc,r,h,m,n=12):
 bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h,location=b(loc),rotation=(0,0,pi/n))
 q=bpy.context.object;q.data.materials.append(m)
 md=q.modifiers.new('Dressed edge','BEVEL');md.width=min(.005,h*.16,r*.09);md.segments=2
 return q
def luminous(name,c,w):
 m=surf(name,(0.,0.,0.));nt=m.node_tree;nt.nodes.clear();em=nt.nodes.new('ShaderNodeEmission')
 em.inputs[0].default_value=(*c,1);em.inputs[1].default_value=w
 nt.links.new(em.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]);return m

ash=[surf('Moonstone',(.47-.032*i,.45-.028*i,.48-.026*i),0,.36) for i in range(5)]
white=surf('Cornice',(.84,.83,.795));gold=surf('Gilt',(.91,.51,.15),1,.28)
lapis=surf('Lapis',(.012,.061,.25),.11,.3)
lamp=luminous('Lamp',(1,.475,.104),2.1)
stars=luminous('Moon',(.72,.82,1),3.8)
def glow(loc,energy,radius):
 l=bpy.data.objects.new('Lamp spill',bpy.data.lights.new('Flame','POINT'));s.collection.objects.link(l);l.location=b(loc)
 l.data.energy=energy;l.data.color=(1,.412,.092);l.data.shadow_soft_size=radius
# Private dawn study. The fixture is deliberately not sent to gameplay.
ratio=1.48;eye=(5.12,1.63,-3.48);t=(0,1.28,0)
cam.data.dof.use_dof=True;cam.data.dof.focus_distance=5.72;cam.data.dof.aperture_fstop=5.6
scope=bpy.data.objects['Altitude_X'];scope.rotation_mode='XYZ';scope.rotation_euler.x=radians(-17)
r=math.hypot(eye[0],eye[2]);side=V((eye[2]/r,0,-eye[0]/r));back=V((-eye[0]/r,0,-eye[2]/r));up=V((0.,1.,0.))
def pos(x,h,z):return x*side+h*up+z*back
# Fluted pilasters and a low gallery frame a sunrise over the glacier.
shade=surf('Shadow in the cut',(.16,.12,.15),0,.73)
for i in range(-4,4):
 for j in range(-3,5):
  box((1.265*i+.6325,-.071,j*1.265+.6325),(1.256,.133,1.256),rng.choice(ash),.005)
box((0,-.315,0),(10,.43,8),shade)
for radius,h,m in [(1.825,-.011,gold),(1.797,-.009,lapis),(1.639,-.007,gold),(1.623,-.005,white),(1.026,-.004,gold),(.984,-.002,lapis)]:
 polygon((0,h-.009,0),radius,.022,m,64)
for i in range(48):
 a=2*pi*i/48;q=1.721
 box((q*sin(a),.002,q*cos(a)),(.018,.004,.111 if i%3==0 else .058),gold,0,a)
for sign in [-1,1]:
 origin=sign*2.76
 for rad,y,d,m,n in [(.445,.19,.38,ash[2],8),(.40,.416,.072,gold,12),(.367,.541,.184,white,12),(.31,.77,.278,lapis,12),(.338,.931,.044,gold,12),(.285,2.32,2.75,white,16),(.325,3.72,.062,gold,16),(.36,3.912,.34,lapis,12),(.41,4.14,.14,ash[0],12)]:
  polygon(pos(origin,y,1.84),rad,d,m,n)
 for i in range(12):
  a=pi*i/6
  polygon(pos(origin+.288*sin(a),2.31,1.84+.288*cos(a)),.026,2.69,ash[1],8)
 for j in range(4):
  x=sign*(1.84+j*.53)
  for rad,y,d,m in [(.16,.08,.16,ash[3]),(.116,.394,.50,white),(.146,.676,.086,lapis),(.156,.748,.083,gold)]:
   polygon(pos(x,y,3.18),rad,d,m,10)
for j in range(-5,6):
 x=j*.33
 for rad,y,d,m in [(.078,.24,.47,ash[0]),(.089,.412,.07,gold),(.103,.076,.109,ash[3])]:
  polygon(pos(x,y,3.18),rad,d,m,12)
for h,d,w,m in [(.535,.15,3.78,white),(.612,.021,3.85,gold),(.062,.124,4.82,ash[3])]:
 box(pos(0,h,3.18),(w,d,.291),m,.006,math.atan2(-side.z,side.x))
# Camera-facing emissive sky gradient and sun.
nt=s.world.node_tree
for q in nt.nodes:
 if q.type=='BACKGROUND' and q.inputs[0].links:q.inputs['Strength'].default_value=.50
bg=next(q for q in nt.nodes if q.type=='BACKGROUND' and not q.inputs[0].links)
z=next(q for q in nt.nodes if q.type=='SEPXYZ')
c=next(q for q in nt.nodes if q.type=='TEX_COORD')
def node(k):return nt.nodes.new('ShaderNode'+k)
def link(o,i,d,k):nt.links.new(o.outputs[i],d.inputs[k])
norm=node('MapRange');norm.inputs[1].default_value=-.335;norm.inputs[2].default_value=.144;link(z,2,norm,0)
col=node('ValToRGB');ramp=col.color_ramp;ramp.elements.remove(ramp.elements[1])
ramp.elements[0].color=(.044,.115,.39,1)
for k,d in [(.28,(.214,.31,.76)),(.51,(1.46,.55,.41)),(.678,(2.98,1.395,.635)),(.77,(4.,2.71,1.584)),(1,(.782,.35,.352))]:ramp.elements.new(k).color=(*d,1)
link(norm,0,col,0)
stripes=node('VectorMath');stripes.operation='MULTIPLY';link(c,'Normal',stripes,0);stripes.inputs[1].default_value=(2,1,10)
noise=node('TexNoise');noise.inputs['Scale'].default_value=5.42;noise.inputs['Detail'].default_value=5
link(stripes,0,noise,0)
silk=node('ValToRGB');silk.color_ramp.elements[0].position=.42;silk.color_ramp.elements[0].color=(0,0,0,1)
silk.color_ramp.elements[1].position=.73;silk.color_ramp.elements[1].color=(1.12,.62,.31,1);link(noise,0,silk,0)
mix=node('MixRGB');mix.inputs[0].default_value=.68;mix.blend_type='ADD';link(col,0,mix,1);link(silk,0,mix,2);link(mix,0,bg,0)
solar=luminous('Sun',(.96,.82,.45),8)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=28,radius=3.49,location=b(pos(21.15,13.2,81)))
o=bpy.context.object;o.data.materials.append(solar);o.visible_shadow=False;o.visible_diffuse=False
for i in range(3):
 R=62-14*i
 pal=[luminous('Crown ridge',c,1) for c in [(.048,.062,.136),(.096,.123,.255),(.28,.28,.47),(.61,.60,.792),(1.11,.752,.65),(1.54,1.33,1.35)]]
 verts=[];faces=[];ids=[]
 for j in range(98):
  x=1.46*(j/97-.5)
  q=.067-.066*i+.063*cos(13*x+1.8*i)+.015*sin(37*x)+rng.uniform(-.017,.017)
  for depth in [0,rng.uniform(.016,.061),.43]:
   verts.append(b(pos(R*x,R*(q-depth),R)))
  if j:
   for h in range(2):
    k=(j-1)*3+h;faces.extend([(k,k+1,k+3),(k+1,k+4,k+3)])
    ids.extend([rng.choice([3,5,4]),rng.choice([3,4])] if not i and not h else [rng.choice([2-i,3-i]),2-i])
 d=bpy.data.meshes.new('Ridge');d.from_pydata(verts,[],faces);d.update()
 for material in pal:d.materials.append(material)
 for face,index in zip(d.polygons,ids):face.material_index=index
 o=bpy.data.objects.new('Crown heights',d);s.collection.objects.link(o);o.visible_shadow=False
light(pos(-2.67,3.21,-2.83),224,(.46,.658,1),1.8,t,2.8)
light(pos(2.14,3.47,3.28),877,(1,.51,.18),.514,t,2.14)
light(pos(2.50,3.32,-2.34),148,(1,.725,.34),1.36,t,1.85)
light(pos(-1.5,1.94,1.74),225,(.59,.74,1),1.2,t,2.6)
