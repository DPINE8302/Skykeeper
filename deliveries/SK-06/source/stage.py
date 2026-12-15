"""Exhibition-only scenic dressing. Nothing here is exported to game geometry."""
import random,json
from mathutils import Matrix
rng=random.Random(481)
fit=json.loads((D/'qa'/'path.json').read_text())[lod]
mirror=load('01');fork=load('02');prism=load('04')
tilt=bpy.data.objects['Tilt_X'];wheel=bpy.data.objects['Handwheel_X']
for o in (tilt,wheel):o.rotation_mode='XYZ'
tilt.rotation_euler.x=-radians(26);wheel.rotation_euler.x=-radians(26*.458/.246)
mirror.parent=tilt;mirror.location=b((0,0,.99));prism.location=b(fit['mount_origin'])
C=b(fit['centre']);T=b(fit['target'])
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
def lightbar(a,z,r,m):
 c=(a+z)/2;d=z-a
 bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=r,depth=d.length,location=c);o=bpy.context.object
 o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');o.data.materials.append(m);o.visible_shadow=False
 if hasattr(o,'visible_diffuse'):o.visible_diffuse=False
stone=[surf('Dawn '+str(i),(.69-.025*i,.538-.024*i,.359-.022*i)) for i in range(5)]
white=surf('Pearl',(.91,.78,.56));blue=surf('Enamel',(.025,.10,.31),.14,.3);gold=surf('Trim',(.85,.43,.105),.82,.28)
grout=surf('Mortar',(.16,.116,.064));aqua=surf('Jade',(.054,.18,.15))
xb,yb,zb=fit['mount_origin']
for i in range(-4,12):
 z=i*1.16-1.74
 for k in range(-4,8):
  x=k*1.16+.58
  box((x,-.117,z),(1.145,.22,1.145),rng.choice(stone),.014)
box((2.3,-.39,2.15),(13.87,.42,19.5),grout)
for sign in (-1,1):
 box((sign*1.94,-.011,2.2),(.23,.02,18.6),blue,.005)
 for ed in (-1,1):box((sign*1.94+.126*ed,-.007,2.2),(.024,.018,18.6),gold)
 for k in range(-5,14):
  box((sign*1.94,.0,k*.91-1.24),(.115,.016,.115),gold,.003,pi/4)
# Ivory view pedestal for the separate receiver.
for y,r,h,m in [(.13,1.96,.26,white),(.34,1.75,.16,white),(.56,1.56,.28,stone[1]),(.711,1.59,.064,gold),(1.96,1.484,2.44,white),(3.21,1.52,.099,blue),(3.325,1.58,.13,gold),(3.525,1.70,2*(yb-3.525),white)]:
 polygon((0,y,zb),r,h,m,8)
for j in range(8):
 a=j*pi/4;u=sin(a);v=cos(a)
 box((1.374*u,1.969,zb+1.374*v),(.686,1.9,.045),blue,.023,-a)
 for w in (-1,1):
  box((1.40*u+w*.379*v,1.968,zb+1.40*v-w*.379*u),(.046,2.12,.043),gold,.01,-a)
 box((1.411*u,1.968,zb+1.411*v),(.135,1.32,.026),gold,.018,-a)
# Arcaded gallery parapet.
for j in range(6):
 z=-1.68+2.6*j
 box((-4.23,.097,z),(.74,.21,.74),stone[0],.03)
 box((-4.23,.624,z),(.5,.954,.5),white,.024)
 box((-4.23,1.135,z),(.58,.102,.58),gold,.016)
 box((-4.23,1.22,z),(.62,.124,.62),white,.02)
 polygon((-4.23,1.38,z),.165,.23,gold,8)
 if j<5:
  box((-4.23,.252,z+1.30),(.37,.28,2.65),stone[3],.02)
  box((-4.23,.879,z+1.30),(.33,.111,2.65),white,.022)
  for k in range(5):polygon((-4.23,.612,z+.53+.384*k),.112,.46,stone[k],8)
# Layered matte ridgelines. Single-purpose scenic geometry, not game terrain.
mountains=[[(.19,.33,.65),(.464,.616,.882),(.86,.90,.99)],[(.12,.26,.45),(.204,.425,.62),(.44,.64,.75)],[(.064,.13,.24),(.09,.24,.26),(.16,.34,.34)]]
for k in range(3):
 palette=[luminous('Range',(r,g,b0),1.17) for r,g,b0 in mountains[k]]
 verts=[];faces=[];ids=[]
 for i in range(460):
  theta=i/459*2.35-2.06;r=65-k*13
  alt=[.115,.065,.014][k]+.038*cos(17*theta+k)+.012*sin(38*theta)+.025*cos(8*theta-4*k)+rng.uniform(-.006,.006)
  for drop in [0,rng.uniform(.008,.032),.27]:
   verts.append(b((r*sin(theta),r*(alt-drop),r*cos(theta))))
  if i:
   for t0 in range(2):
    a0=(i-1)*3+t0;faces.extend([(a0,a0+1,a0+3),(a0+1,a0+4,a0+3)])
    ids.extend(([rng.choice([1,2,2]),rng.choice([1,2])] if t0==0 else [0,0]))
 md=bpy.data.meshes.new('Flat range');md.from_pydata(verts,[],faces);md.update()
 for m in palette:md.materials.append(m)
 for p,i in zip(md.polygons,ids):p.material_index=i
 ob=bpy.data.objects.new('Backcloth',md);s.collection.objects.link(ob);ob.visible_shadow=False
# Camera-only horizon tint; physical reflections still use the world ramp.
nt=s.world.node_tree;eye_shader=next(v for v in nt.nodes if v.type=='BACKGROUND' and not v.inputs[0].links)
sep=next(v for v in nt.nodes if v.type=='SEPXYZ')
rngmap=nt.nodes.new('ShaderNodeMapRange');rngmap.inputs[1].default_value=-.46;rngmap.inputs[2].default_value=.015
sky=nt.nodes.new('ShaderNodeValToRGB');sky.color_ramp.elements[0].color=(.027,.176,.55,1)
sky.color_ramp.elements[1].color=(1.3,1.42,1.62,1);sky.color_ramp.elements.new(.64).color=(.083,.355,.895,1)
nt.links.new(sep.outputs[2],rngmap.inputs[0]);nt.links.new(rngmap.outputs[0],sky.inputs[0]);nt.links.new(sky.outputs[0],eye_shader.inputs[0])
sun=bpy.data.objects.new('Morning sun',bpy.data.lights.new('Warm','SUN'));s.collection.objects.link(sun)
sun.location=b((8,10,4));focus(sun,(0,0,0));sun.data.color=(1,.83,.60);sun.data.energy=2.8;sun.data.angle=.14
# Purely illustrative beams: separate camera graphics, not a baked solution.
beam=luminous('Direction',(1,.68,.23),6)
lightbar(C,C-8*b(fit['incident']),.008,beam);lightbar(C,T,.014,beam)
t=(0,3.00,2.50);eye=(11.73,3.18,-8.17);span=11.8;ratio=1.44
if 'walk' in mode:eye=(11.78,1.72,-7.75);t=(0,2.85,2.49);ratio=1.4
if 'wire' in mode:wire([o for o in s.objects if o.type=='MESH' and o.name.startswith('OPT')])

# Thin wisps in the upper sky, no changes to reflection probes.
noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=7.5;noise.inputs['Detail'].default_value=7;noise.inputs['Roughness'].default_value=.61
tc=next(v for v in nt.nodes if v.type=='TEX_COORD');nt.links.new(tc.outputs['Normal'],noise.inputs[0])
mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[2].default_value=(2.0,1.96,1.88,1)
gain=nt.nodes.new('ShaderNodeMapRange');gain.inputs[1].default_value=.535;gain.inputs[2].default_value=.69;gain.inputs[4].default_value=.74
nt.links.new(noise.outputs[0],gain.inputs[0]);nt.links.new(gain.outputs[0],mix.inputs[0]);nt.links.new(sky.outputs[0],mix.inputs[1]);nt.links.new(mix.outputs[0],eye_shader.inputs[0])
