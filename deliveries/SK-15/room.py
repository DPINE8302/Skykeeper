"""One L-02 proxy with the four separate models. No terrain, no engine or public site changes."""
from pathlib import Path
import sys,math,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from validate import *
from gallery import person
P=ROOT/'review'
plan=json.loads((ROOT/'L-02.json').read_text())
placements={'FUR-04':(16.32,13.60,0),'FUR-06':(16.32,11.78,0),'HOM-03':(12.12,2.05,90)}
def setup(L=0):
 clean();roots={}
 for a,(x,y,angle) in placements.items():roots[a]=import_model(a,L,pos=(x,y,0),angle=angle)
 bpy.context.view_layer.update()
 slot=bpy.data.objects['SOCKET_Pitcher'].matrix_world.translation.copy()
 roots['KIT-05']=import_model('KIT-05',L,pos=slot,angle=90)
 bpy.context.view_layer.update()
 return roots
def test():
 # open leaf boxes and conservative full-swing squares, with the authored .2 m wall.
 leaves=[[3.65,-.1,3.85,1.60],[11.9,3.65,13.60,3.85],[12.65,8.9,12.85,10.60]]
 sweepBoxes=[[3.65,-.10,5.35,1.60],[11.9,3.65,13.60,5.35],[12.65,8.9,14.35,10.60]]
 walls=[]
 for ax,ay,bx,by in plan['segments']:walls.append([min(ax,bx)-.10,min(ay,by)-.10,max(ax,bx)+.10,max(ay,by)+.10])
 order=[(4.5,-1),(4.5,4.5),(14.20,4.5),(14.20,2.48),(13.11,2.48),(14.20,2.48),(14.20,4.5),(13.50,4.5),(13.50,9),(13.5,11.05),(16.32,11.05),(17.46,11.05),(17.46,13.5),(17.46,11.05),(13.5,11.05),(13.50,4.50),(4.5,4.5),(4.5,-1)]
 report=[];reserve=[6.75,11.676,8.25,12.67]
 tests=json.loads((P/'sweep.json').read_text())['stats']
 for L in range(3):
  roots=setup(L);zones={};heights={}
  for name,o in roots.items():
   points=np.vstack([extract(g)[0] for g in o.children_recursive if g.type=='MESH'])
   a,b=points.min(0),points.max(0)
   if name!='KIT-05':assert abs(a[2])<1e-5
   else:assert abs(a[2]-1.004)<1e-5
   heights[name]=[round(float(a[2]),5),round(float(b[2]),5)]
   if name=='FUR-06':
    b[1]=max(b[1],placements[name][1]+tests[L]['sweepMax'][1])
    heights[name].append(tests[L]['sweepMax'][2])
   zones[name]=rounded([a[0],a[1],b[0],b[1]],5)
  def gap(a,b):
   return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
  wall=min(gap(q,z) for q in zones.values() for z in walls)
  swing=min(gap(q,z) for q in zones.values() for z in sweepBoxes)
  bed_gap=gap(zones['FUR-04'],zones['FUR-06'])
  assert wall>.01 and swing>.12 and bed_gap>.23
  # 0.30 m radius standing footprint with all doors held open. Sample every <= 2 cm.
  obstacles=np.array(walls+leaves+[reserve]+list(zones.values()))
  path=np.vstack([np.linspace(a,b,math.ceil(math.dist(a,b)/.02)+1) for a,b in zip(order,order[1:])])
  delta=path[:,None,:]-np.clip(path[:,None,:],obstacles[:,:2],obstacles[:,2:])
  dmin=float(np.min(np.linalg.norm(delta,axis=2))-.3)
  i,k=np.unravel_index(np.argmin(np.linalg.norm(delta,axis=2)),delta.shape[:2]);print('Near',dmin,path[i],obstacles[k],flush=True)
  assert dmin>.05
  reaches={}
  for k,shoulder in [('SOCKET_Lift',(16.32,11.313,1.064)),('SOCKET_Linen',(16.133,11.357,.904)),('SOCKET_Grip',(13.056,2.48,1.336)),('SOCKET_Shelf',(13.07,2.05,1.391))]:
   target=bpy.data.objects[k].matrix_world.translation
   length=math.dist(target,shoulder);assert length<.695,(k,length)
   reaches[k]=dict(shoulder=shoulder,target=rounded(target),m=round(length,5))
  report.append(dict(lod=L,footprintsIncludingOpenLid=zones,verticalExtentsClosedAndSweep=heights,wallMin=round(wall,5),swingSquareMin=round(swing,5),chestBedMin=round(bed_gap,5),samples=len(path),radius=.3,minExtraMargin=round(dmin,5),shoulderTargets=reaches))
  print('Route',L,dmin,bed_gap,wall,swing,flush=True)
 rec=dict(plan='L-02, local (X,depth). Blender Z up, yaw CCW. No Unity installation.',placements=placements,doorOpen=leaves,doorSweeps=sweepBoxes,route=order,benchReserve=reserve,stats=report,
  limits='AABB projections of imported meshes plus measured lid sweep and reserved bench footprint. Conservative door swing squares against static furnishings only; route with proxy leaves open. Reach is straight-line with bending for trunk, not IK.')
 (P/'room.json').write_text(json.dumps(rec,indent=2))
def camera(sc,name,eye,target,focal,w,h,samples):
 if not sc.camera:
  c=bpy.data.cameras.new('Study lens');o=bpy.data.objects.new('Study lens',c);bpy.context.collection.objects.link(o);sc.camera=o
 cam=sc.camera;cam.data.type='PERSP';cam.data.lens=focal;cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
 sc.cycles.samples=samples;sc.render.filepath=str(P/f'{name}.png');sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 bpy.ops.render.render(write_still=True)
def display():
 roots=setup();sc=stage_lights()
 for obj in sc.objects:
  if obj.type=='LIGHT':obj.hide_render=True
 light((14.22,11.148,3.11),(16.32,12.74,.55),302,(1.,.833,.62),2.18)
 light((16.72,11.5,2.46),(16.23,13.06,.55),112,(.64,.78,1.),1.12)
 light((15.4,14.0,1.88),(16.52,13.1,.54),78,(1,.73,.34),.95)
 light((14.15,.69,2.29),(12.25,2.08,.984),164,(1.,.86,.64),1.46)
 light((13.54,3.3,2.15),(12.25,2.08,.984),84,(.57,.81,1.),1.03)
 room=Part('Study walls and floor only')
 for i in range(-18,64):
  room.box((15.,.135+i*.28,-.037),(16.8,.278,.074),'oak' if i%3 else 'honey',.005,long=0)
 for i in range(9):
  for j in range(-4,25):
   room.box((11.75+j*.558+(i%2)*.279,15.,.166+i*.332),(.556,.2,.329),'ashlar',.006,long=0)
  for j in range(-7,16):
   room.box((12.,-.5+j*.558+(i%2)*.279,.166+i*.332),(.2,.556,.329),'ashlar',.006,long=1)
 for x in (12.55,14.22,15.46,17.26,18.63,20.1,21.8):
  room.box((x,14.837,1.495),(.117,.136,2.99),'oak',.011)
 for z in [.144,1.95]:
  room.box((15.,14.81,z),(17.5,.134,.112),'honey',.009,long=0)
 room.box((16.32,12.96,.006),(2.38,3.50,.012),'denim')
 # Cutaway floor rug shown in studio only. Shift its top to zero underneath the actual feet.
 for v in room.v[-8:]:v.z-=.012
 room.obj(None)
 # Prevent the zero-height textile plane from competing with the floor.
 for g in [o for o in sc.objects if o.name.startswith('Study walls')]:
  for v in g.data.vertices[:-8]:
   if -1e-5<v.co.z<1e-5:v.co.z-=.001
 sc.view_settings.exposure=-.45
 if 'onlypantry' not in sys.argv:camera(sc,'Sleeping',(14.13,9.52,1.965),(16.44,12.82,.347),42,1060,785,24)
 sc.view_settings.exposure=-.90
 if 'onlybed' not in sys.argv:camera(sc,'Pantry',(15.05,2.913,1.703),(12.40,2.07,1.003),39.5,807,899,17)
 sc.view_settings.exposure=-.45
 if 'onlybed' not in sys.argv and 'onlypantry' not in sys.argv:camera(sc,'Glaze',(13.596,2.72,1.306),(12.457,2.38,1.143),59,805,539,16)
def scale():
 clean();import_model('FUR-04',pos=(-1.49,.51,0));import_model('FUR-06',pos=(-1.49,-1.049,0))
 import_model('HOM-03',pos=(1.21,.1,0));import_model('KIT-05',pos=(1.533,-.244,1.004))
 sc=stage_lights();person((-.135,0,0))
 sc.cycles.samples=10
 render('Scale',(-.14,0,.824),4.78,15,15,1144,669)
if __name__=='__main__':
 test()
 if 'render' in sys.argv:display();scale()
 elif 'onlybed' in sys.argv or 'onlypantry' in sys.argv:display()

