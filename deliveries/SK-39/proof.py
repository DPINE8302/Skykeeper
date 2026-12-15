"""Editable review-only drawer and orchard tests plus two proxy walks."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from room import *
from details import lights
def proof():
 t,d=setup_pair(0);sc=lights()
 sc.render.resolution_x=960;sc.render.resolution_y=680;sc.render.resolution_percentage=100
 sc.cycles.samples=12;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 sc.frame_start=1;sc.render.fps=24
 def cut(frame,name,eye,target,lens):
  cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));bpy.context.collection.objects.link(cam)
  cam.data.lens=lens;cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
  sc.timeline_markers.new(name,frame=frame).camera=cam;sc.camera=cam
  return cam

 cut(1,'Missing register',(.79,-1.958,1.71),(.13,-.315,.92),43)
 cut(61,'Seed stock',(-.253,-1.753,1.643),(-.180,-.334,.94),48)
 cut(121,'Drying rack',(1.108,-1.882,1.661),(1.594,-.352,.86),43)
 slides={}
 for i,(code,dist) in enumerate([('East3',.545),('West3',.298),('High',.29)]):
  obj=bpy.data.objects['Slide_'+code];slides[code]=(obj,dist)
  for f,h in [(1,0),(4,0),(24,dist),(37,dist),(57,0),(60,0)]:
   obj.location.y=-h;obj.keyframe_insert(data_path='location',frame=i*60+f)
 # Second independent camera walk; never treat the two as connected.
 second=import_model('AGR-08',0,pos=(37.0,0,0))
 light((35.2,-2.4,3.13),(37,0,1),343,(1.,.91,.78),2.44)
 colors=[mat('Agricultural limewash',(.226,.34,.32)),mat('Open leaf proxy',(.117,.193,.201)),mat('Work reserve',(.22,.206,.19))]
 trace={};f=181;keys={};checks={};walkcams=[]
 for site in ('L-10','K-06'):
  plan=plans[site];cfg=config[site];route=cfg['route'];dx=0 if site=='L-10' else 37.
  def point(x,y,z):return V((cfg['x']+dx-x,y-baseD,z))
  def block(name,bb,h,c):
   a,b,x,y=bb
   bpy.ops.mesh.primitive_cube_add(size=1,location=point((a+x)/2,(b+y)/2,h*.5))
   obj=bpy.context.object;obj.dimensions=(x-a,y-b,h);obj.name='QA ONLY / '+site+' / '+name;obj.data.materials.append(colors[c])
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
  for box in cfg['leaves']:block('door leaf',box,2.4,1)
  for box in cfg['reserve']:block('keep clear',box,.78,2)
  startframe=f;walk=cut(f,'Walk '+site,(dx,-2,1.5),(dx,-.4,.75),24)
  walkcams.append(walk)
  def frame(p,pitch,yaw):
   nonlocal f
   walk.location=p;walk.rotation_euler=(pitch,0,yaw)
   walk.keyframe_insert(data_path='location',frame=f);walk.keyframe_insert(data_path='rotation_euler',frame=f)
   trace[f]=(p.copy(),walk.name);f+=1
  prevYaw=0;prevPitch=pi*.5;keys[site]={}
  for i,(a,b) in enumerate(zip(route,route[1:])):
   start=point(*a,1.58);end=point(*b,1.58)
   def heading(p):
    if site=='L-10' and i in (0,1,2):
     aim=V((.24 if i<2 else 1.66,-.236,.827))
    elif site=='K-06' and i in (2,3):aim=V((37.1,-.16,.838))
    else:aim=p+(end-start).normalized()*3+V((0,0,-.33))
    sx,sy,sz=aim-p
    yaw=math.atan2(-sx,sy)
    while yaw-prevYaw>pi:yaw-=2*pi
    while yaw-prevYaw< -pi:yaw+=2*pi
    return math.atan2(math.hypot(sx,sy),-sz),yaw
   pitch,yaw=heading(start);n=max(1,math.ceil(abs(yaw-prevYaw)*9))
   for bfrac in np.linspace(0.,1.,n+1)[1:]:frame(start,prevPitch*(1-bfrac)+pitch*bfrac,prevYaw*(1-bfrac)+yaw*bfrac)
   n=math.ceil(math.dist(a,b)*24/1.7)
   for j in range(n):
    pt=start.lerp(end,(j+1)/n);prevPitch,prevYaw=heading(pt);frame(pt,prevPitch,prevYaw)
   keys[site][i+1]=f-1
  checks[site]=dict(start=startframe,end=f-1,frames=f-startframe,waypoints=keys[site])
 for obj in walkcams+[a for a,dst in slides.values()]:
  for curve in obj.animation_data.action.fcurves:
   for kp in curve.keyframe_points:kp.interpolation='LINEAR'
 sc.frame_end=f-1;sc.frame_set(1);bpy.ops.file.pack_all()
 path=ROOT/'out/Proof-Orchard.blend'
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(path))
 sc=bpy.context.scene;stops={key:0 for key in slides};samples=[]
 for f in range(1,sc.frame_end+1):
  sc.frame_set(f)
  if f in trace:
   p,cam=trace[f];assert sc.camera.name==cam and (sc.camera.location-p).length<1e-5
  if f<181:
   moving=0
   for key,(_,stop) in slides.items():
    obj=bpy.data.objects['Slide_'+key];now=-obj.location.y
    assert -.00001<=now<=stop+.00001
    if now>.0001:moving+=1
    if abs(now-stop)<.00001:stops[key]+=1
   assert moving<=1
 assert min(stops.values())>12
 info=dict(frames=sc.frame_end,walkFrames=len(trace),operationFrames=180,atFullStroke=stops,walks=checks)
 print('FIT proof',sc.frame_end,len(trace),stops,flush=True)
 if 'render' in sys.argv:
  sc.render.resolution_x=546;sc.render.resolution_y=387;sc.cycles.samples=8
  for i,f in enumerate([keys["L-10"][2],keys["L-10"][3],keys["K-06"][2]+3,keys["K-06"][4]]):
   sc.frame_set(f);sc.render.filepath=str(P/f'Walk0{i+1}.png');bpy.ops.render.render(write_still=True)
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

