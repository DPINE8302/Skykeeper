# Isolated review stage: all data outside AST-01's export tree.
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
# Hero instruments live on a small review stand. All other objects stay out of the exports.
ratio=1.49;eye=(.366,1.62,1.58);t=(.015,1.50,0)
cam.data.dof.use_dof=True;cam.data.dof.focus_distance=1.59;cam.data.dof.aperture_fstop=2.65
left=load('05');left.location=b((-.20,1.521,0))
right=load('10');right.location=b((.35,1.406,.122));right.rotation_euler.z=radians(-5)
# Quiet veining through the cut stone. Base is blue-grey; the dial receives warm reflection.
for m in ash:
 nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
 q=nt.nodes.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=3.4;q.inputs['Distortion'].default_value=.52;q.inputs['Detail'].default_value=6.
 col=nt.nodes.new('ShaderNodeValToRGB');col.color_ramp.elements[0].position=.36;col.color_ramp.elements[0].color=(.61,.51,.33,1)
 col.color_ramp.elements[1].position=.471;col.color_ramp.elements[1].color=(.815,.794,.719,1)
 nt.links.new(q.outputs[0],col.inputs[0]);nt.links.new(col.outputs[0],p.inputs['Base Color'])
dark=surf('Midnight glaze',(.009,.028,.069),.18,.31);rail=surf('Hand-polished trim',(.64,.302,.08),1,.28)
box((0,1.110,-.056),(1.52,.088,.61),ash[2],.012)
box((0,1.051,-.076),(1.49,.036,.588),rail,.006)
box((0,1.005,-.076),(1.468,.064,.56),lapis,.008)
box((-.20,1.49,-.110),(.175,.683,.114),dark,.018)
box((-.20,1.80,-.068),(.088,.056,.049),rail,.009)
box((-.20,1.25,-.068),(.088,.056,.049),rail,.009)
box((.346,1.201,.085),(.408,.091,.226),dark,.01)
box((.346,1.169,.085),(.414,.012,.23),rail,.004)
box((.346,1.250,.085),(.396,.012,.216),ash[0],.004)
for x in [.266,.428]:
 box((x,1.362,.041),(.014,.211,.014),rail,.003)
 box((x,1.45,.076),(.018,.017,.067),rail,.003)
# A still pool, a high gallery behind it and the edge of a blue tiled stair.
water=surf('Still well',(.011,.071,.126),.58,.12);nt=water.node_tree
noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=30.
n=nt.nodes.new('ShaderNodeBump');n.inputs['Distance'].default_value=.071;n.inputs['Strength'].default_value=.123
nt.links.new(noise.outputs[0],n.inputs['Height']);nt.links.new(n.outputs[0],nt.nodes.get('Principled BSDF').inputs['Normal'])
box((0,.97,-2.9),(14,.043,5.54),water)
box((0,.89,-5.10),(11,.25,1),ash[0])
box((0,1.04,-5.10),(11,.058,1.05),dark)
for j in range(-5,5):
 x=.97*j+.12;z=-4.80
 polygon((x,2.338,z),.117,2.69,ash[2],16)
 for y,r,h,m in [(1.12,.17,.12,white),(1.27,.155,.14,lapis),(1.36,.136,.04,rail),(2.46,.147,.077,rail),(2.58,.165,.16,lapis)]:
  polygon((x,y,z),r,h,m,16)
 for k in range(6):
  a=k*pi/6;pos=(x+.48+.48*cos(a+pi/12),2.62+.48*sin(a+pi/12),z)
  o=box(pos,(.27,.17,.296),ash[k%4],.012);o.rotation_euler.y=a-pi/2+pi/12
 if j%2==0:
  lx=x+.46;ly=1.525;z=-4.796
  polygon((lx,1.27,z),.074,.48,dark)
  polygon((lx,ly,z),.108,.38,lamp,8)
  for delta in [-.23,.23]:polygon((lx,ly+delta,z),.132,.082,rail,8)
  glow((lx,ly,z+.13),52,.23)
for x in [-.90,.79]:
 for y,r,h,m in [(1.89,.161,2.7,ash[3]),(1.174,.182,.133,rail),(1.433,.176,.41,lapis),(1.664,.18,.046,rail)]:
  polygon((x,y,-.216),r,h,m,24)
# A second measuring rail behind the instruments. Reflected lamps provide a horizontal cue.
box((0,1.22,-1.65),(5,.061,.136),ash[4],.013)
box((0,1.257,-1.65),(5,.011,.14),rail,.004)
for j in range(-6,6):
 polygon((j*.417,1.109,-1.65),.051,.242,ash[1],12)
for i in range(7):
 x=i*.963-4.391
 box((x,1.46,-6.10),(.064,.484,.05),lamp)
# Warm and cold from opposite sides with a narrow rim on the engraved register.
light((-.822,2.31,1.34),43,(1,.71,.413),.78,t,1.21)
light((.782,1.772,.97),19,(.63,.79,1),.36,t,1.30)
light((.11,2.61,-.625),90,(.37,.64,1.),.33,t,1.19)
light((-.615,1.026,.530),14,(1,.497,.192),.51,t,.18)
for n in s.world.node_tree.nodes:
 if n.type=='BACKGROUND' and n.inputs[0].links:n.inputs['Strength'].default_value=.31
