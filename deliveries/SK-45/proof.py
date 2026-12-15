"""Editable review-only handling tests and a measured walk through an L-16 proxy."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from room import *
from details import lights
def proof():
 t,b,c=arrange();sc=lights()
 sc.render.resolution_x=960;sc.render.resolution_y=680;sc.render.resolution_percentage=100
 sc.cycles.samples=12;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 sc.frame_start=1;sc.render.fps=24
 def cut(frame,name,eye,target,lens):
  cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));bpy.context.collection.objects.link(cam)
  cam.data.lens=lens;cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
  sc.timeline_markers.new(name,frame=frame).camera=cam;sc.camera=cam
  return cam

 cut(1,'Basin',(1.909,-2.282,1.854),(1.196,-.439,.855),43)
 cut(49,'Wash bar',(2.145,-1.512,1.521),(1.59,-.405,.892),52)
 cut(97,'Footwear',(-1.953,-2.009,.876),(-1.306,-.485,.357),44)
 cut(193,'Loop',(-1.904,-1.883,1.761),(-2.588,-.483,1.234),42)
 walk=cut(241,'Walk',(0,-2,1.5),(0,-.4,.75),26)
 shifts={};actors=[]
 for i,(_,name,_,path) in enumerate(motion):
  obj=bpy.data.objects[name];actors.append(obj);rest=obj.location.copy();shifts[name]=[list(rest),path[-1]]
  pairs=list(zip([1,10,19] if len(path)==3 else [1,6,14,19],path))
  for frame,(p,z) in pairs+[(49-t,x) for t,x in reversed(pairs)]:
   obj.location=rest+V((0,-p,z));obj.keyframe_insert(data_path='location',frame=48*i+frame)
 light((12.,6.2,3.27),(11.9,6.,.65),543,(.96,.86,.70),2.3)
 light((6.5,7.55,3.42),(4.7,7.81,.9),533,(.88,.93,1.),2.7)
 light((.4,-4.8,3.16),(0,-4.1,.4),137,(1.,.91,.76),2.3)
 colors=[mat('Washhouse limewash',(.326,.41,.395)),mat('Open leaf proxy',(.117,.193,.201)),mat('Work reserve',(.22,.206,.19))]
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

 bpy.ops.mesh.primitive_plane_add(size=1,location=loc(18.215,5.05,-.001))
 matWet=bpy.context.object;matWet.dimensions=(1.73,1.70,0);matWet.data.materials.append(mat('QA wet zone',(.13,.228,.243)))
 trace={};f=241;keys={};prevYaw=0;prevPitch=pi*.5
 def frame(p,pitch,yaw):
  nonlocal f
  walk.location=p;walk.rotation_euler=(pitch,0,yaw)
  walk.keyframe_insert(data_path='location',frame=f);walk.keyframe_insert(data_path='rotation_euler',frame=f)
  trace[f]=p.copy();f+=1
 for i,(a,b) in enumerate(zip(route,route[1:])):
  start=loc(*a,1.58);end=loc(*b,1.58)
  def heading(p):
   if i==0:aim=V((0.,-.31,.90))
   elif i in (1,2,3):aim=V((baseX-[0.,22.10,20.8,18.25][i],-.32,[0.,1.13,.312,.80][i]))
   else:aim=p+(end-start).normalized()*3+V((0,0,-.33))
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
 for obj in [walk]+actors:
  for curve in obj.animation_data.action.fcurves:
   for kp in curve.keyframe_points:kp.interpolation='LINEAR'
 sc.frame_end=f-1;sc.frame_set(1);bpy.ops.file.pack_all()
 path=ROOT/'out/Proof-Entry.blend'
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(path))

 sc=bpy.context.scene;atEnd={key:0 for key in shifts}
 for f in range(1,sc.frame_end+1):
  sc.frame_set(f)
  if f in trace:
   assert sc.camera.name=='Walk' and (sc.camera.location-trace[f]).length<1e-5
  else:
   moving=0
   for name,(origin,stop) in shifts.items():
    obj=bpy.data.objects[name];delta=obj.location-V(origin)
    if delta.length>.0001:moving+=1
    if (delta-V((0,-stop[0],stop[1]))).length<.00001:atEnd[name]+=1
   assert moving<=1
 assert min(atEnd.values())>=10
 info=dict(frames=sc.frame_end,walkFrames=len(trace),motionFrames=240,heldFrames=atEnd,walkKeys=keys)
 print('FIT proof',sc.frame_end,len(trace),atEnd,flush=True)
 if 'render' in sys.argv:
  sc.render.resolution_x=526;sc.render.resolution_y=372;sc.cycles.samples=7
  for frame,i in zip([252,keys[2],keys[3],keys[4]],[1,2,3,4]):
   sc.frame_set(frame);sc.render.filepath=str(P/f'Walk0{i}.png');bpy.ops.render.render(write_still=True)
 return info
if __name__=='__main__':
 proofdata=proof()
 files=[]
 for fn in sorted((ROOT/'out').glob('*.blend')):
  bpy.ops.wm.open_mainfile(filepath=str(fn))
  maps=[im for im in bpy.data.images if im.users and im.source=='FILE'];assert maps and all(im.packed_file for im in maps)
  files.append(dict(file=fn.name,imagesPacked=len(maps),meshes=len([o for o in bpy.context.scene.objects if o.type=='MESH'])))
 assert len(files)==10
 (P/'proof.json').write_text(json.dumps(dict(reopened=files,results=proofdata),indent=2))

