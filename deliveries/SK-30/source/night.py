# Isolated review stage: all data outside AST-03's export tree.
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
# An imaginary evening court; deliberately outside any authored room.
ratio=1.355;eye=(.76,1.50,3.25);t=(0,.764,0)
cam.data.dof.use_dof=True;cam.data.dof.focus_distance=3.22;cam.data.dof.aperture_fstop=5.0
r=math.hypot(eye[0],eye[2]);right=V((eye[2]/r,0,-eye[0]/r));into=V((-eye[0]/r,0,-eye[2]/r));up=V((0.,1.,0.))
def pos(x,h,z):return x*right+h*up+z*into
def slab(x,y,z,a,d,h,m,bevel=.004):
 box(pos(x,y,z),(a,d,h),m,bevel,math.atan2(-right.z,right.x))
def ring(x,y,z,R,w,d,m):
 bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=w,major_segments=56,minor_segments=6,location=b(pos(x,y,z)))
 o=bpy.context.object;o.data.materials.append(m);o.rotation_euler=b(-into).to_track_quat('Z','Y').to_euler()
shade=surf('Navy seams',(.025,.046,.113),0,.63)
corn=surf('Slate blue',(.118,.168,.292),0,.51)
prussian=surf('Celadon',(.049,.23,.29),.27,.45)
for i in range(-5,5):
 for j in range(-2,5):slab(.626*(i+.5),-.049,.626*(j+.5),.62,.072,.62,rng.choice([corn,shade,shade,lapis]))
slab(0,-.164,0,11,.18,9,shade)
for radius,h,m in [(1.26,-.012,gold),(1.246,-.010,shade),(.976,-.008,gold),(.962,-.006,lapis),(.808,-.004,gold),(.784,-.002,ash[1]),(.683,0,ash[2])]:
 polygon((0,h-.011,0),radius,.022,m,64)
for i in range(48):
 a=2*pi*i/48;q=.881
 box((q*sin(a),-.003,q*cos(a)),(.018,.003,.138 if i%4==0 else .058),gold,0,a)
for sign in [-1,1]:
 x=sign*1.405;z=1.14
 for rad,y,d,m,n in [(.286,.123,.246,ash[2],8),(.245,.266,.04,gold,12),(.223,.335,.109,white,12),(.192,.527,.28,lapis,12),(.216,.689,.044,gold,12),(.174,1.55,1.68,white,16),(.185,2.38,.05,gold,16)]:
  polygon(pos(x,y,z),rad,d,m,n)
 for i in range(12):
  a=pi*i/6
  polygon(pos(x+.17*sin(a),1.52,z+.17*cos(a)),.016,1.62,ash[2],8)
 # Coupled wall lanterns, lapis keystones, brass coves.
 for j in range(3):
  xx=sign*(1.142+j*.95);zz=2.69
  for rad,y,d,m in [(.135,.09,.18,ash[3]),(.092,.386,.48,white),(.143,.643,.055,lapis),(.110,.701,.070,gold),(.083,.865,.274,lamp),(.109,1.02,.042,gold),(.044,1.07,.062,gold)]:
   polygon(pos(xx,y,zz),rad,d,m,10)
  glow(pos(xx,.93,zz-.147),8,.124)
 for j in range(5):
  xx=sign*(1.392+j*.57)
  slab(xx,.985,1.94,.548,1.98,.134,lapis)
  slab(xx,.98,1.84,.497,1.82,.071,prussian)
  slab(xx,.71,1.795,.027,1.40,.025,gold)
  ring(xx,1.38,1.797,.156,.012,.02,gold)
for j in range(-8,9):
 x=j*.253
 for rad,y,d,m in [(.046,.204,.343,ash[0]),(.057,.332,.041,gold),(.085,.077,.102,ash[3])]:polygon(pos(x,y,2.92),rad,d,m,12)
for y,d,w,m in [(.409,.113,4.24,white),(.479,.030,4.27,gold),(.042,.094,4.57,ash[3])]:slab(0,y,2.92,w,d,.185,m)
# Distant constellation field; all positions are original art.
nt=s.world.node_tree
for q in nt.nodes:
 if q.type=='BACKGROUND' and q.inputs[0].links:q.inputs['Strength'].default_value=.29
bg=next(q for q in nt.nodes if q.type=='BACKGROUND' and not q.inputs[0].links)
z=next(q for q in nt.nodes if q.type=='SEPXYZ')
norm=nt.nodes.new('ShaderNodeMapRange');norm.inputs[1].default_value=-.13;norm.inputs[2].default_value=.23;nt.links.new(z.outputs[2],norm.inputs[0])
col=nt.nodes.new('ShaderNodeValToRGB');ramp=col.color_ramp;ramp.elements[0].color=(.004,.015,.11,1);ramp.elements[-1].color=(.65,.27,.21,1)
for k,c in [(.31,(.007,.04,.23)),(.54,(.035,.137,.53)),(.84,(.255,.257,.59))]:ramp.elements.new(k).color=(*c,1)
nt.links.new(norm.outputs[0],col.inputs[0]);nt.links.new(col.outputs[0],bg.inputs[0])
def bead(x,y,z,r,m):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=r,location=b(pos(x,y,z)))
 o=bpy.context.object;o.data.materials.append(m);o.visible_shadow=False;o.visible_diffuse=False
for i in range(173):
 bead(rng.uniform(-6.,6.),rng.uniform(-1.4,3.94),19,rng.uniform(.008,.037),rng.choice([lamp,stars,stars]))
# Crescent, hand traced between offset circular arcs.
vs=[];fs=[]
for i in range(48):
 a=-math.pi*.50+math.pi*i/47
 for s0 in [1,.49]:
  dx=.481*math.cos(a)*s0;dy=.481*math.sin(a)
  vs.append(b(pos(-2.61+.78*dx+.622*dy,2.32+.78*dy-.622*dx,14.0)))
 if i:
  j=i*2;fs.append((j-2,j-1,j+1,j))
m=bpy.data.meshes.new('Waning moon');m.from_pydata(vs,[],fs);m.update();m.materials.append(stars)
o=bpy.data.objects.new('Crescent',m);s.collection.objects.link(o);o.visible_shadow=False
light(pos(-1.64,2.725,-1.332),112,(.55,.7,1),1.96,t,1.3)
light(pos(1.417,2.01,-2.09),128,(1,.694,.361),1.35,t,2.27)
light(pos(-.566,2.111,1.345),198,(.481,.593,1),1.12,t,1.353)
glow(V((0,1.33,.21)),4.1,.13)
