"""Editable review-only closure and a measured walk through an L-08 proxy."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from room import *
from details import lights
def proof():
 t,d=setup();sc=lights()
 sc.render.resolution_x=960;sc.render.resolution_y=680;sc.render.resolution_percentage=100
 sc.cycles.samples=12;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 sc.frame_start=1;sc.render.fps=24
 def cut(frame,name,eye,target,lens):
  cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));bpy.context.collection.objects.link(cam)
  cam.data.lens=lens;cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
  sc.timeline_markers.new(name,frame=frame).camera=cam;sc.camera=cam
  return cam

 cut(1,'Service',(.836,-2.719,1.954),(.539,-1.55,1.073),44)
 walk=cut(121,'Walk',(0,-2,1.5),(0,-.4,.75),22)
 lid=bpy.data.objects['BreadLid'];rest=lid.location.copy()
 def coverkeys(offset):
  for frame,x,h in [(1,0,0),(7,0,0),(17,0,.09),(34,.462,.09),(50,.462,-.166),(71,.462,-.166),(87,.462,.09),(104,0,.09),(114,0,0),(120,0,0)]:
   lid.location=rest+V((-x,0,h));lid.keyframe_insert(data_path='location',frame=frame+offset)
 coverkeys(0)
 colors=[mat('Kitchen limewash',(.326,.41,.395)),mat('Open leaf proxy',(.117,.193,.201)),mat('Work reserve',(.22,.206,.19))]
 def block(name,bb,h,c):
  a,b,x,y=bb
  bpy.ops.mesh.primitive_cube_add(size=1,location=loc((a+x)/2,(b+y)/2,h*.5))
  obj=bpy.context.object;obj.dimensions=(x-a,y-b,h);obj.name='QA ONLY / '+name;obj.data.materials.append(colors[c])
 segments=[]
 for a,b,x,y in plan['segments']:
  if segments and [a,b]==segments[-1][2:] and ((segments[-1][0]==a==x) or (segments[-1][1]==b==y)):
   segments[-1][2:]=[x,y]
  else:segments.append([a,b,x,y])
 for a,b,x,y in segments:
  if b==y:
   block('partition',[a+.1 if a==0 else a-.1,b-.1,x-.1 if x==plan['width'] else x+.1,b+.1],3.6,0)
  else:
   side=a in (0,plan['width'])
   block('partition',[a-.1,b-.1 if side or b else .1,a+.1,y+.1 if side or y<6 else y-.1],3.6,0)
 for box in leaves:block('door leaf',box,2.4,1)
 for box in reserve:block('keep clear',box,.78,2)

 trace={};f=121;keys={};prevYaw=0;prevPitch=pi*.5
 def frame(p,pitch,yaw):
  nonlocal f
  walk.location=p;walk.rotation_euler=(pitch,0,yaw)
  walk.keyframe_insert(data_path='location',frame=f);walk.keyframe_insert(data_path='rotation_euler',frame=f)
  trace[f]=p.copy();f+=1
 for i,(a,b) in enumerate(zip(route,route[1:])):
  start=loc(*a,1.58);end=loc(*b,1.58)
  def heading(p):
   aim=V((.539,-1.55,1.05)) if i==3 else V((-.22,-1.39,1.181)) if i in (1,2) else p+(end-start).normalized()*3+V((0,0,-.33))
   dx,dy,dz=aim-p
   yaw=math.atan2(-dx,dy)
   while yaw-prevYaw>pi:yaw-=2*pi
   while yaw-prevYaw< -pi:yaw+=2*pi
   return math.atan2(math.hypot(dx,dy),-dz),yaw
  pitch,yaw=heading(start);n=max(1,math.ceil(abs(yaw-prevYaw)*8))
  for bfrac in np.linspace(0.,1.,n+1)[1:]:frame(start,prevPitch*(1-bfrac)+pitch*bfrac,prevYaw*(1-bfrac)+yaw*bfrac)
  n=math.ceil(math.dist(a,b)*24/1.7)
  for j in range(n):
   pt=start.lerp(end,(j+1)/n);prevPitch,prevYaw=heading(pt);frame(pt,prevPitch,prevYaw)
  keys[i+1]=f-1
  if i==3:
   coverkeys(f-1)
   for _ in range(120):frame(end,prevPitch,prevYaw)
 for obj in [walk,lid]:
  for curve in obj.animation_data.action.fcurves:
   for kp in curve.keyframe_points:kp.interpolation='LINEAR'
 sc.frame_end=f-1;sc.frame_set(1);bpy.ops.file.pack_all()
 path=ROOT/'out/Proof-L-08.blend'
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(path))

 sc=bpy.context.scene;rows=[];closed=0;parked=0
 for f in range(1,sc.frame_end+1):
  sc.frame_set(f);lid=bpy.data.objects['BreadLid'];handle=bpy.data.objects['SOCKET_Grip']
  now=lid.location-rest;dx=-now.x;dh=now.z
  assert (handle.matrix_world.translation-lid.matrix_world.translation-V((0,0,.088))).length<1e-5
  assert -.0001<=dx<=.4621 and -.1661<=dh<=.0901
  if .0001<dx<.4619:assert abs(dh-.09)<1e-5
  if abs(dx-.462)<1e-5 and abs(dh+.166)<1e-5:parked+=1
  if abs(dx)<1e-5 and abs(dh)<1e-5:closed+=1
  if f in trace:
   assert sc.camera.name=='Walk' and (sc.camera.location-trace[f]).length<1e-5
  if f in [1,17,34,50,71,87,104,114,121,sc.frame_end,keys[4]+51] or f in keys.values():
   rows.append(dict(frame=f,shift=round(dx,5),height=round(dh,5),camera=sc.camera.name,eye=rounded(sc.camera.location)))
 assert parked>40 and closed>100
 info=dict(frames=sc.frame_end,walkFrames=len(trace),closedFrames=closed,restingOnApron=parked,timing=rows)
 print('FIT proof',sc.frame_end,len(trace),parked,flush=True)
 if 'render' in sys.argv:
  sc.render.resolution_x=546;sc.render.resolution_y=387;sc.cycles.samples=7
  for frame,i in zip([keys[2],keys[3],keys[4]+52,keys[9]-31],[1,2,3,4]):
   sc.frame_set(frame);sc.render.filepath=str(P/f'Walk0{i}.png');bpy.ops.render.render(write_still=True)
 return info
if __name__=='__main__':
 proofdata=proof()
 files=[]
 for fn in sorted((ROOT/'out').glob('*.blend')):
  bpy.ops.wm.open_mainfile(filepath=str(fn))
  maps=[im for im in bpy.data.images if im.users and im.source=='FILE'];assert maps and all(im.packed_file for im in maps)
  files.append(dict(file=fn.name,imagesPacked=len(maps),meshes=len([o for o in bpy.context.scene.objects if o.type=='MESH'])))
 assert len(files)==7
 (P/'proof.json').write_text(json.dumps(dict(reopened=files,results=proofdata),indent=2))
