# Isolated review stage: all data outside AST-07 and AST-09's export tree.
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
lapis=surf('Lapis',(.008,.041,.163),.11,.3)
lamp=luminous('Lamp',(1,.475,.104),2.1)
stars=luminous('Moon',(.72,.82,1),3.8)
def glow(loc,energy,radius):
 l=bpy.data.objects.new('Lamp spill',bpy.data.lights.new('Flame','POINT'));s.collection.objects.link(l);l.location=b(loc)
 l.data.energy=energy;l.data.color=(1,.412,.092);l.data.shadow_soft_size=radius
# First measure, an isolated passage built solely to show cast sunlight and support scale.
ratio=1.306;eye=(.796,2.625,6.258);t=(-.059,1.441,.438)
slit=load('07');slit.location=b((-.539,1.612,0))
dial=load('09');dial.location=b((.499,1.612,.031))
for name,d in dict(Halo_Z=34,Witness_Z=-28,Sector_Z=-67.5,Fine_Z=108).items():
 q=bpy.data.objects[name];q.rotation_mode='XYZ';q.rotation_euler.y=radians(d)
ink=surf('Enamel',(.021,.041,.124),.10,.38)
night=surf('Marine marble',(.037,.097,.137),.17,.42)
ochre=surf('Gilded leaf',(.558,.266,.085),.85,.37)
paper=surf('Pale glaze',(.956,.631,.246),.08,.36)
matt=surf('Terrazzo',(.070,.122,.164),.025,.36)
def disk(x,y,z,r,d,m,n=48):
 q=polygon((x,y,z),r,d,m,n);q.rotation_euler=(pi/2,0,0)
 return q
def ring(x,y,z,r,w,d,m,floor=False):
 # Annular mesh, chamfered outline.
 pts=[];faces=[];count=96
 for i in range(count):
  a=2*pi*i/count
  for R,f in [(r-w/2,0),(r+w/2,0),(r+w/2,d),(r-w/2,d)]:
   X=x+R*cos(a);Y=y+R*sin(a);u=z+R*sin(a)
   pts.append(tuple(b((X,Y,z+f)if not floor else(X,y+f,u))))
  nxt=4*((i+1)%count)
  for j in range(4):
   p=[4*i+j,nxt+j,nxt+(j+1)%4,4*i+(j+1)%4]
   faces.append(p if not floor else p[::-1])
 mesh=bpy.data.meshes.new('Brass inlay');mesh.from_pydata(pts,[],faces);mesh.update()
 q=bpy.data.objects.new('Brass inlay',mesh);s.collection.objects.link(q);q.data.materials.append(m)
for i in range(-4,4):
 for j in range(5):
  box((.83*i+.415,-.059,.68*j+.095),(.825,.118,.675),matt if abs(i)<=1 else rng.choice(ash),.003)
for r in [.44,.79,.84,1.2,1.57,1.615,2.08]:ring(-.539,.0001,.013,r,.010,.0013,ochre,True)
for i in range(5):
 for side in [-1,1]:
  box((-.539+side*.20,.001,.459+i*.262),(.106,.002,.008),gold)
# Split wall: no full-width panel, reflector or luminous strip crosses the aperture.
for x0,x1 in [(-6,-.686),(-.392,6)]:
 box(((x0+x1)*.5,1.9,-.227),(x1-x0,5.2,.210),ink)
for y in [-.237,3.531]:box((-.539,y,-.24),(.312,.766,.236),ink)
for x0,x1 in [(-1.471,-.689),(-.389,1.450)]:
 w=x1-x0;x=(x0+x1)*.5
 box((x,1.612,-.102),(w,3.012,.04),lapis)
 for i in range(12):
  if i%2==0:box((x,.309+.239*i,-.080),(w,.002,.005),gold)
 for xx in [x0+.02,x1-.02]:
  box((xx,1.612,-.072),(.012,2.973,.020),ochre)
  box((xx,1.612,-.055),(.017,2.605,.018),gold)
 for y in [.415,2.809]:
  box((x,y,-.068),(w,.021,.022),gold)
  box((x,y,-.060),(w-.020,.008,.014),white)
  for a in range(1,4):
   xx=x0+w*a*.25
   disk(xx,y,-.037,.015,.021,gold,8)
 for y in [.272,2.952]:
  box((x,y,-.070),(w,.170,.029),ink,.005)
  for j in range(int(w/.112)):
   xx=x-(int(w/.112)-1)*.054+j*.108;disk(xx,y,-.051,.013,.017,gold,4)
# Star inlays around the index plate. Mounting holes line up with the diagonal stays.
disk(.499,1.612,-.062,.629,.037,ink)
for r in [.319,.369,.588,.623]:ring(.499,1.612,-.043,r,.009,.014,ochre)
for i in range(32):
 a=2*pi*i/32
 x=.499+.481*cos(a);y=1.612+.481*sin(a)
 disk(x,y,-.033,.029 if i%4==0 else .010,.018,gold if i%4 else white,4)
for i in range(4):
 a=pi*.25+i*pi*.5
 x=.499+.365*cos(a);y=1.612+.365*sin(a)
 disk(x,y,-.031,.020,.022,gold)
# Pair of stone columns, inlaid bands and projecting cornice.
for side in [-1,1]:
 x=side*1.513
 polygon((x,1.575,.074),.185,2.878,white,20)
 for j in range(-3,4):
  a=j*pi/9
  polygon((x+.184*sin(a),1.575,.074+.184*cos(a)),.014,2.273,ash[1],8)
 for y in [.124,3.012]:
  box((x,y,.074),(.649,.236,.619),white,.021)
  for dy,r,w,mat in [(0,.356,.040,gold),(.124,.294,.099,ash[1]),(.201,.269,.058,white),(.247,.226,.045,gold),(.297,.213,.076,lapis),(.344,.224,.020,gold)]:
   polygon((x,y+(dy if y<1 else -dy),.074),r,w,mat,20)
 for i in range(3):
  for j in range(6):box((side*(1.92+i*.51),.3+j*.60,-.17),(.5,.590,.25),rng.choice(ash),.007)
for y in [.056,3.20]:
 box((0,y,-.03),(4.9,.108,.443),white,.006)
 box((0,y,.193),(4.9,.019,.025),gold)
for y in [3.31,3.51,3.74]:box((0,y,-.147),(6.3,.190,.506),ash[1],.011)
for side in [-1,1]:
 x=side*1.87;z=.628
 polygon((x,.399,z),.274,.743,ash[0],8);polygon((x,.061,z),.300,.112,white,8)
 for y,r,d,ma in [(.728,.296,.080,gold),(.785,.28,.081,white),(.858,.157,.06,ochre),(.94,.145,.126,lapis),(1.012,.166,.022,gold),(1.192,.121,.356,lamp),(1.366,.178,.035,ochre),(1.4,.114,.060,gold),(1.47,.037,.092,ochre)]:
  polygon((x,y,z),r,d,ma,8)
 for i in range(8):
  a=2*pi*i/8
  polygon((x+.128*cos(a),1.194,z+.128*sin(a)),.007,.356,ochre,6)
 glow((x-side*.152,1.21,z+.097),12,.13)
# Real sunlight with small angular width, otherwise only fill and practicals.
sun=bpy.data.lights.new('First light','SUN');sun.energy=46.;sun.color=(1,.616,.245);sun.angle=.003
q=bpy.data.objects.new('First light',sun);s.collection.objects.link(q)
q.rotation_euler=b((0,-1.38,1)).to_track_quat('-Z','Y').to_euler()
light((-.85,3.61,2.5),62,(1,.74,.55),2.27,(0,1.56,.04),1.01)
light((1.82,1.61,2.867),37,(.4,.65,1),1.03,(-.17,1.28,0),1.95)
light((-1.4,1.82,.817),16,(1,.55,.2),.36,(.02,1.35,.12),2.50)
# A bright horizon far behind the finite test wall, below the simulated sun path.
box((0,2.0,-10),(16,12,.1),luminous('Distant morning',(1,.58,.15),5.0))
