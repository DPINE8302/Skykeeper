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
 md=q.modifiers.new('Dressed edge','BEVEL');md.width=.013;md.segments=2
 return q
def luminous(name,c,w):
 m=surf(name,(0.,0.,0.));nt=m.node_tree;nt.nodes.clear();em=nt.nodes.new('ShaderNodeEmission')
 em.inputs[0].default_value=(*c,1);em.inputs[1].default_value=w
 nt.links.new(em.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]);return m

t=(0,2.76,0);eye=(5.3,1.755,12.32);ratio=1.46
ash=[surf('Moonstone',(.47-.032*i,.45-.028*i,.48-.026*i),0,.36) for i in range(5)]
white=surf('Cornice',(.84,.83,.795));gold=surf('Gilt',(.91,.51,.15),1,.28)
lapis=surf('Lapis',(.012,.061,.25),.11,.3)
lamp=luminous('Lamp',(1,.475,.104),9)
stars=luminous('Moon',(.72,.82,1),3.8)
def glow(loc,energy,radius):
 l=bpy.data.objects.new('Lamp spill',bpy.data.lights.new('Flame','POINT'));s.collection.objects.link(l);l.location=b(loc)
 l.data.energy=energy;l.data.color=(1,.412,.092);l.data.shadow_soft_size=radius
for j in range(-3,8):
 for k in range(-5,7):
  # Surrounding ashlar sits underneath the thin compass apron.
  x=1.4*k+.70;z=1.4*j+.70
  box((x,-.131,z),(1.385,.25,1.385),rng.choice(ash),.022)
box((0,-.46,2.9),(14,.42,14.28),ash[3])
for j in range(-3,6):
 x=j*1.67;z=-3.92
 box((x,.19,z),(.455,.4,.455),white,.026)
 box((x,.652,z),(.329,.582,.329),white,.016)
 box((x,.963,z),(.418,.065,.418),gold,.01)
 box((x,1.035,z),(.47,.11,.47),white,.014)
 if j%2:
  polygon((x,1.285,z),.131,.30,lamp,8)
  for h in [1.114,1.466]:polygon((x,h,z),.176,.09,gold,8)
  bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.173,radius2=.021,depth=.209,location=b((x,1.588,z)))
  bpy.context.object.data.materials.append(gold)
  glow((x,1.36,z+.24),68,.36)
 if j<5:
  box((x+.83,.152,z),(1.52,.156,.26),ash[0],.018)
  box((x+.83,.82,z),(1.50,.122,.26),white,.018)
  for k in range(4):
   xx=x+.36+k*.315
   polygon((xx,.487,z),.067,.54,white,8);polygon((xx,.4,z),.097,.175,white,8)
# A low reflecting inlet and the far settlement, only for the lighting study.
water=surf('Lagoon',(.012,.045,.095),.52,.15)
wnt=water.node_tree;wav=wnt.nodes.new('ShaderNodeTexNoise');wav.inputs['Scale'].default_value=1.82;wav.inputs['Detail'].default_value=3
geo=wnt.nodes.new('ShaderNodeNewGeometry');wnt.links.new(geo.outputs['Position'],wav.inputs[0])
bump=wnt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.04
wnt.links.new(wav.outputs[0],bump.inputs['Height']);wnt.links.new(bump.outputs[0],wnt.nodes.get('Principled BSDF').inputs['Normal'])
bpy.ops.mesh.primitive_plane_add(size=220,location=(0,0,-1.32));bpy.context.object.data.materials.append(water)
for idx in range(24):
 x=idx*2.25-35;z=-29.5
 box((x,-.145,z),(2.03,2.49,1.20),ash[1])
 box((x,1.164,z),(2.38,.124,1.38),white)
 for j in range(3):
  if rng.random()<.65:
   box((x+.59*(j-1),.319,z+.622),(.215,.536,.014),lamp)
 if idx%3==0:
  box((x,1.975,z),(1.04,1.5,1.17),ash[3])
  bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.84,radius2=.035,depth=1.66,location=b((x,3.49,z)))
  bpy.context.object.data.materials.append(lapis)
  box((x,2.09,z+.605),(.28,.68,.018),lamp)
# Low-poly ridgelines with snowy cap facets; no borrowed imagery.
for k in range(3):
 pal=[luminous('Night ridge',c,1) for c in [(.009,.015,.052),(.032,.054,.131),(.105,.139,.247),(.31,.384,.607)]]
 verts=[];faces=[];ids=[]
 for i in range(280):
  q=i/279*2.6-1.82;R=82-k*16
  slope=.106-.047*k+.053*cos(12*q+k)+.019*sin(27*q)+rng.uniform(-.013,.013)
  for minus in [0.,rng.uniform(.01,.044),.25]:
   verts.append(b((R*sin(q),R*(slope-minus),-R*cos(q))))
  if i:
   for h in range(2):
    a=(i-1)*3+h;faces.extend([(a,a+1,a+3),(a+1,a+4,a+3)])
    ids.extend([rng.choice([2,3]),2] if k==0 and h==0 else [1 if not k else 0,1 if not k else 0])
 d=bpy.data.meshes.new('Ridge');d.from_pydata(verts,[],faces);d.update()
 for z in pal:d.materials.append(z)
 for face,i in zip(d.polygons,ids):face.material_index=i
 o=bpy.data.objects.new('Snow ridge',d);s.collection.objects.link(o);o.visible_shadow=False
# Camera-only stars over a blue physical world. The registration marks remain unenlightened.
nt=s.world.node_tree
for bg in nt.nodes:
 if bg.type=='BACKGROUND' and bg.inputs[0].links:bg.inputs['Strength'].default_value=.125
bg=next(q for q in nt.nodes if q.type=='BACKGROUND' and not q.inputs[0].links)
c=next(q for q in nt.nodes if q.type=='TEX_COORD')
z=next(q for q in nt.nodes if q.type=='SEPXYZ')
def node(k):return nt.nodes.new('ShaderNode'+k)
def link(o,i,d,k):nt.links.new(o.outputs[i],d.inputs[k])
def ramp(x,y,lo,hi):
 n=node('ValToRGB');n.color_ramp.elements[0].position=x;n.color_ramp.elements[0].color=(*lo,1)
 n.color_ramp.elements[1].position=y;n.color_ramp.elements[1].color=(*hi,1);return n
norm=node('MapRange');norm.inputs[1].default_value=-.56;norm.inputs[2].default_value=.02;link(z,2,norm,0)
sky=ramp(.08,.996,(.006,.012,.071),(.185,.255,.625));link(norm,0,sky,0)
neb=node('TexNoise');neb.inputs['Scale'].default_value=5.88;neb.inputs['Detail'].default_value=7;neb.inputs['Roughness'].default_value=.73;link(c,'Normal',neb,0)
fog=ramp(.45,.707,(0,0,0),(.085,.038,.112));link(neb,0,fog,0)
mix=node('MixRGB');mix.blend_type='ADD';mix.inputs[0].default_value=1.;link(fog,0,mix,1);link(sky,0,mix,2)
vor=node('TexVoronoi');vor.inputs['Scale'].default_value=117;link(c,'Normal',vor,0)
spark=ramp(.016,.068,(6.8,7.5,10.7),(0,0,0));link(vor,'Distance',spark,0)
add=node('MixRGB');add.blend_type='ADD';add.inputs[0].default_value=1.;link(mix,0,add,1);link(spark,0,add,2);link(add,0,bg,0)
# Sphere on the distant sky, not attached to the mechanism.
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=24,radius=2.24,location=b((-10,25,-83)))
o=bpy.context.object;o.data.materials.append(stars);o.visible_shadow=False;o.visible_diffuse=False
light((-4,3.25,1.1),915,(1,.37,.077),2.25,(0,2,0))
light((4.0,1.4,3.0),710,(1,.58,.198),1.7,(0,3,0))
light((-2,6,-3.6),1450,(.29,.51,1.0),5.5,(0,2,0))
