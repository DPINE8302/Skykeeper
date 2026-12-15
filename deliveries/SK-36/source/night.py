# Isolated review stage: all data outside AST-04 and AST-06's export tree.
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
# An original isolated workshop vignette. Not an M-09 placement.
ratio=1.50;eye=(.946,2.257,3.67);t=(.014,1.491,-.149)
cam.data.dof.use_dof=True;cam.data.dof.focus_distance=3.818;cam.data.dof.aperture_fstop=7.8
disc=load('04');disc.location=b((-.474,1.606,-.389))
reader=load('06');reader.location=b((.664,1.355,.061))
bpy.data.objects['Sky_Z'].rotation_mode='XYZ';bpy.data.objects['Sky_Z'].rotation_euler.y=radians(-12)
bpy.data.objects['Cursor_Z'].rotation_mode='XYZ';bpy.data.objects['Cursor_Z'].rotation_euler.y=radians(54)
bpy.data.objects['Bridge_Y'].rotation_mode='XYZ';bpy.data.objects['Bridge_Y'].rotation_euler.z=radians(-21)
felt=surf('Teal baize',(.014,.172,.138),0,.88)
oak=surf('Casework',(.179,.048,.021),0,.37)
ink=surf('Star blue',(.014,.032,.104),.08,.4)
wal=surf('Chamfer',(.385,.128,.045),0,.45)
ceramic=surf('Glazed pottery',(.037,.191,.230),.06,.16)
paper=surf('Herb paper',(.70,.563,.323),0,.82)
pane=luminous('Frosted glazing',(1.,.474,.128),2.15)
def cabinet(cx,y,z,w,h,d):
 box((cx,y,z),(w,h,d),oak,.015)
 for sign in [-1,1]:
  box((cx,y+sign*(h*.5-.033),z),(w+.031,.064,d+.025),wal,.008)
 for i in range(4):
  box((cx,y+(i-1.5)*h*.205,z+d*.502),(w-.06,h*.199,.023),ink if i==2 else wal,.008)
  for sign in [-1,1]:
   o=(cx+sign*w*.295,y+(i-1.5)*h*.205,z+d*.54)
   bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.021,location=b(o));bpy.context.object.data.materials.append(gold)
def journal(x,y,z,c,w,d,a):
 for sy,th,m in [(0.,.041,paper),(.024,.008,c),(-.024,.008,c)]:box((x,y+sy,z),(w,th,d),m,.003,a)
 for sign in [-1,1]:box((x+sign*(w-.059)*.5*cos(a),y+.028,z-sign*(w-.059)*.5*sin(a)),(.005,.002,d-.032),gold,.001,a)
for i in range(-3,3):
 for j in range(4):box((.62*i+.31,-.05,.63*j-.30),(.61,.10,.622),rng.choice(ash))
box((-.42,1.57,-.566),(2.59,3.23,.151),ink,.011)
for i in range(15):
 x=-1.62+i*.166
 box((x,1.57,-.49),(.010,3.08,.004),lapis)
for i in range(5):box((-.42,.095+i*.145,-.418),(2.33,.137,.146),wal if i%2 else oak,.006)
for sign in [-1,1]:
 for w,y,z,h,m in [(.103,1.50,-.438,3,oak),(.055,1.50,-.376,3,wal),(.013,1.50,-.340,3,gold)]:
  box((-.474+sign*.906,y,z),(w,h,.04),m,.006)
for y in (.756,.782,2.442,2.475):box((-.474,y,-.471),(1.788,.008,.031),gold)
for angle in [pi/4+j*pi/2 for j in range(4)]:
 x=-.474+.997*cos(angle);y=1.606+.997*sin(angle)
 for a,w,h,m in [(pi/4,.111,.111,gold),(pi/4,.092,.092,lapis),(0,.014,.171,gold),(0,.171,.014,gold)]:
  box((x,y,-.465),(w,h,.022 if m==gold else .03),m,.003)
  bpy.context.object.rotation_euler.y=a
# Bay window beyond the case support.
box((1.481,1.822,-1.31),(1.753,3.02,.137),pane)
for i in range(8):
 x=.703+i*.214
 box((x,1.811,-1.18),(.027,2.81,.064),oak)
for i in range(10):box((1.449,.56+i*.278,-1.17),(1.67,.018,.049),wal)
for x in [.65,1.63]:
 for rad,y,h,m in [(.147,.497,.971,ash[2]),(.164,1.,.083,lapis),(.146,1.062,.037,gold),(.101,1.872,1.611,ash[0]),(.119,2.718,.082,gold),(.14,2.911,.3,white)]:polygon((x,y,-.86),rad,h,m)
for x in [-1.817,1.887]:
 for k in range(3):cabinet(x,.454+k*.881,-.181,.81,.873,.588)
# Freestanding felt table with a removable demonstration plinth.
cx=.664;cz=.061
cabinet(cx,.432,cz,1.21,.842,.807)
for y,h,m,d in [(.85,.052,wal,.893),(.877,.011,gold,.858),(.901,.042,oak,.89),(.929,.014,felt,.843)]:
 box((cx,y,cz),(1.284,h,d),m,.007)
for y,r,d,m in [(.97,.351,.068,oak),(1.011,.335,.026,gold),(1.094,.306,.156,ink),(1.173,.313,.025,gold),(1.239,.276,.121,wal),(1.296,.339,.043,oak),(1.322,.341,.014,gold),(1.343,.024+.312,.024,felt)]:polygon((cx,y,cz),r,d,m,32)
for i in range(24):
 a=2*pi*i/24
 box((cx+.304*sin(a),1.093,cz+.304*cos(a)),(.008,.132,.008),gold,0,a)
for j,m in enumerate([lapis,wal,ceramic]):journal(1.107,.965+.058*j,.213,m,.201,.264,.102*j)
for x,z in [(.157,-.053),(1.121,-.235)]:
 for y,r,d,m in [(.953,.066,.033,gold),(.994,.035,.062,wal),(1.037,.051,.038,gold),(1.122,.028,.167,paper),(1.207,.009,.027,lamp)]:polygon((x,y,z),r,d,m)
 glow((x,1.244,z),1.31,.052)
light((-1.28,2.526,1.548),85,(.48,.635,1),1.82,t,1.65)
light((1.66,2.741,1.362),133,(1,.729,.443),1.05,t,2.27)
light((1.37,2.438,-.422),118,(1,.449,.127),.53,t,1.647)
light((.68,1.11,1.679),26,(.313,.61,1),1.48,t,1.10)
