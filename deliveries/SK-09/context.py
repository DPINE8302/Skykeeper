"""L-02 physical review. No Unity scene, shared prefab or accepted placement is written."""
import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from validate import *
from gallery import person
def setup(L=0):
 clean();bench=import_model('AGR-04',L);lamp=import_model('LMP-01',L,pos=(.488,.13,.823));bpy.context.view_layer.update()
 return bench,lamp
def check():
 r=json.loads((ROOT/'L-02.json').read_text())
 # Use a 12 x 15 m room with an unobstructed right-hand pantry connection. Proxy position relative to L-02's own plan.
 x0,y0=7.5,12.32
 zones=[]
 for x,y,x2,y2 in r['segments']:
  a,b=sorted([x,x2]);c,d=sorted([y,y2]);pad=r['wallThickness']/2
  zones.append([a-pad,c-pad,b+pad,d+pad])
 a,b=setup()
 positions=[]
 for o in [*a.children_recursive,*b.children_recursive]:
  if o.type=='MESH':
   v,_=extract(o);positions.extend(v)
 v=np.array(positions);xbound=np.min(v[:,0]),np.max(v[:,0])
 ybound=np.min(v[:,1])-.294,np.max(v[:,1])
 zones.append([x0+xbound[0],y0+ybound[0],x0+xbound[1],y0+ybound[1]])
 start=(r['doorX'],-1)
 path=[start,(4.5,2.3),(4.5,9.5),(7.5,11.22),(9.2,11.22),(10.,8.),(10.,4.5),(13.5,4.5),(13.5,10.5),(13.5,4.5),(4.5,4.5),start]
 def margin(P):
  x,y=P
  return min(math.hypot(x-max(a,min(x,b)),y-max(c,min(y,d))) for a,c,b,d in zones)-.30
 def sample(seq):
  return [np.array(a)+(np.array(b)-a)*t for a,b in zip(seq,seq[1:]) for t in np.linspace(0,1,int(math.dist(a,b)/.025)+2)]
 points=sample(path);gap=min(map(margin,points))
 assert gap>0
 # During inspection the drawer is closed. Clear a full 0.30 m footprint behind the proposed front edge before opening.
 reach={}
 for key,shoulder,target in [('scion',[.03,-.46,1.31],[.03,-.055,.86]),('drawer',[0,-.79,1.18],[0,-.335,.676]),('lamp',[.488,-.46,1.31],[.488,.028,.934])]:
  d=math.dist(shoulder,target);assert d<.70
  reach[key]=dict(shoulder=shoulder,target=target,straightLine_m=round(d,4))
 # Real imported contact: all near lamp feet lie on tabletop, never overlap the scion or gauge.
 m=lambda o:[k for k in o.children_recursive if k.type=='MESH']
 lampMin=min(min(extract(o)[0][:,2]) for o in m(b));height=max(extract(bpy.data.objects['WorkSurface'])[0][:,2])
 assert abs(lampMin-.823)<.0001
 obstacles={o.name:bvh(*extract(o)) for o in m(a) if o.name!='WorkSurface'}
 hits=[]
 for o in m(b):
  t=bvh(*extract(o))
  for name,ob in obstacles.items():
   if ob.overlap(t):hits.append([name,o.name])
 assert not hits
 # Inspect local support points under the annular base. Tiny joins between pine planks remain open.
 surface=bvh(*extract(bpy.data.objects['WorkSurface']));match=[]
 for a0 in np.linspace(0,tau,64,endpoint=False):
  pt=(.488+.073*cos(a0),.13+.073*sin(a0),1.0)
  p,n,i,dist=surface.ray_cast(pt,(0,0,-1.))
  match.append(None if p is None else round(p.z,5))
 support=sum(q==.823 for q in match)
 assert support>=50
 j=dict(plan='L-02 proxy only, metre coordinates x,z on plan. Front of kit faces decreasing plan depth.',bench_center=[x0,y0],route=path,radius_m=.3,poses=len(points),min_margin_m=round(gap,4),openDrawerReserved=True,reachLocalZup=reach,checkedSupportCirclePts=support,totalSupportCirclePts=64,lampBaseZ=round(float(lampMin),6),nonTabletopHits=hits,
 limits='Static analytical plan segments. Open doorways only; no hinge or character animation, camera, terrain or engine claim. Reach via local shoulder proxy, bending for drawer. The inlay and plank gaps mean some contact samples are over open air.')
 print('PROXY',j,flush=True);(ROOT/'review/circulation.json').write_text(json.dumps(j,indent=2))
def camera(sc,name,origin,target,focal,w,h,samples):
 if not sc.camera:
  c=bpy.data.cameras.new('Studio');o=bpy.data.objects.new('Studio',c);bpy.context.collection.objects.link(o);sc.camera=o
 cam=sc.camera;cam.data.type='PERSP';cam.data.lens=focal;cam.location=origin;cam.rotation_euler=(V(target)-V(origin)).to_track_quat('-Z','Y').to_euler()
 sc.cycles.samples=samples;sc.render.filepath=str(ROOT/f'review/{name}.png');sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 bpy.ops.render.render(write_still=True)
def room():
 setup();sc=stage_lights();sc.view_settings.exposure=-.35
 for o in list(sc.objects):
  if o.type=='LIGHT':o.data.energy*=.095
 sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.19
 b=Part('StudyOnly');b.box((0,.55,-.067),(13,16,.12),'toast')
 for j in range(-6,10):
  b.box((0,j*.29,-.017),(10.1,.289,.034),'pine' if j%3!=0 else 'toast',.005,long=0)
 for i in range(9):
  for j in range(-6,7):
   b.box((j*.55+(i%2)*.275,2.68,.1625+i*.325),(.547,.198,.322),'stone',.01,long=0)
 for x in [-1.8,-.69,.61,1.8]:
  b.box((x,2.527,1.35),(.123,.114,2.74),'toast',.012)
 b.box((0,2.50,.32),(9,.129,.135),'pine',.012,long=0)
 b.obj(None)
 data=bpy.data.lights.new('Photometric study only','POINT');data.color=(1,.43,.09);data.energy=5.75;data.shadow_soft_size=.036
 o=bpy.data.objects.new('Photometric study only',data);bpy.context.collection.objects.link(o);o.location=(.488,.114,1.01)
 light((-2.41,-.135,2.50),(0,0,.82),54,(.46,.73,1.),1.35)
 camera(sc,'Context',(.93,-2.30,1.604),(0,.03,.533),37.5,1216,832,48)
 camera(sc,'Clue',(-.62,-1.25,1.62),(.084,.013,.876),45,1000,676,25)
 data.energy=0;bpy.data.objects['Flame'].hide_render=True
 camera(sc,'Unlit',(-.62,-1.25,1.62),(.084,.013,.876),52,770,520,13)
def scales():
 setup();sc=stage_lights();person((-.994,.063,0));sc.cycles.samples=12
 render('Scale',(-.22,0,.856),2.73,13,12,818,649)
 for L in range(3):
  setup(L);sc=stage_lights();sc.cycles.samples=8;render('LOD'+str(L),(0,0,.534),2.10,26,19,520,423)
if __name__=='__main__':check();room();scales()


