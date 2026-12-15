"""SK-21 • scrub 1–144 for chair/dish and 145–end for the full proxy walk. Cameras never exported to the asset GLBs."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from room import *
t,c,d=setup();sc=stage_lights()
sc.frame_start=1;sc.render.fps=24
sc.render.resolution_x=960;sc.render.resolution_y=680;sc.render.resolution_percentage=100
sc.cycles.samples=12
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
def cut(frame,name,eye,target,lens):
 cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));bpy.context.collection.objects.link(cam)
 cam.data.lens=lens;cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
 sc.timeline_markers.new(name,frame=frame).camera=cam;sc.camera=cam
 return cam
cut(1,'Service',(2.44,-4.02,2.53),(0,-.41,.49),49)
cut(52,'Slip',(-.66,-.715,1.449),(-.108,-.172,.951),52)
cut(110,'Reed',(2.44,-4.02,2.53),(0,-.41,.49),49)
walk=cut(145,'Proxy walk',(4.5,-13,1.6),(4.5,-12,1.55),21)
for f,h in [(1,0),(10,0),(41,.60),(102,.60),(121,0),(141,.60)]:
 c.location.y=-.75-h;c.keyframe_insert(data_path='location',index=1,frame=f)
for f,h in [(1,0),(54,0),(74,.24),(88,.24),(107,0)]:
 d.location.z=.794+h;d.keyframe_insert(data_path='location',index=2,frame=f)
# Only proxy solids, not proposed architecture. Open doors held. Non-catalogue evidence objects.
colors=[mat('Gypsum',(.48,.41,.31)),mat('Exit proxy',(.117,.193,.201)),mat('Press reserve',(.223,.255,.262))]
def proxy(name,box,h,col):
 a,b,x,y=box
 bpy.ops.mesh.primitive_cube_add(size=1,location=plan_to_blender((a+x)/2,(b+y)/2,h*.5))
 o=bpy.context.object;o.dimensions=(x-a,y-b,h);o.name='REFERENCE ONLY • '+name;o.data.materials.append(colors[col])
segments=[]
for a,b,x,y in plan['segments']:
 if segments and [a,b]==segments[-1][2:] and ((segments[-1][0]==a==x) or (segments[-1][1]==b==y)):
  segments[-1][2:]=[x,y]
 else:segments.append([a,b,x,y])
for a,b,x,y in segments:
 if b==y:
  # End crosswalls and T-junctions on the interior plane; reserve the audited clearance unchanged.
  lo=a+(.10 if a==0 else -.10);hi=x+(-.10 if x==24 else .10)
  proxy('partition',[lo,b-.10,hi,b+.10],3.6,0)
 else:
  side=a in (0,24)
  proxy('partition',[a-.10,b-.1 if side or b>0 else .1,a+.10,y+.1 if side or y<6 else 5.9],3.6,0)
for box in leaves:proxy('held leaf',box,2.4,1)
proxy('press keep-out',press,.73,2)
# Follow the exact straight segments of the checked route, smooth only the direction of gaze.
keys={};f=145;prev=0.;trace={};pitch=0.;yaw=0.
for i,(start,end) in enumerate(zip(order,order[1:])):
 count=math.ceil(24*math.dist(start,end)/1.65)
 for j in range(count+int(i==len(order)-2)):
  factor=j/count
  px,pz=(1-factor)*np.array(start)+factor*np.array(end)
  loc=plan_to_blender(px,pz,1.6);walk.location=loc
  aim=V((0,-.35,.53))
  if i==0:
   alpha=min(1.,max(0.,(pz-6.1)/2.15));aim=V((4.5,-2,1.46)).lerp(aim,alpha)
  if i>=12:
   alpha=min(1.,max(0.,(9.57-pz)/1.32));aim=aim.lerp(V((4.5,-6,1.44)),alpha)
  if i==14:aim=V((4.5,-17.,1.54))
  dx,dy,dz=aim-loc
  a=math.atan2(-dx,dy)
  while a-prev>pi:a-=2*pi
  while a-prev< -pi:a+=2*pi
  prev=a
  walk.rotation_euler=(math.atan2(math.hypot(dx,dy),-dz),0,a)
  walk.keyframe_insert(data_path='location',frame=f);walk.keyframe_insert(data_path='rotation_euler',frame=f)
  if j==0:keys[i]=f
  trace[f]=loc.copy();f+=1
for obj in (c,d,walk):
 for curve in obj.animation_data.action.fcurves:
  for k in curve.keyframe_points:k.interpolation='LINEAR'
sc.frame_end=f-1;sc.frame_set(1)
bpy.ops.file.pack_all()
path=ROOT/'out/Proof-Service.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
files=[]
for fn in sorted((ROOT/'out').glob('*.blend')):
 bpy.ops.wm.open_mainfile(filepath=str(fn))
 maps=[im for im in bpy.data.images if im.users and im.source=='FILE'];assert maps and all(im.packed_file for im in maps)
 files.append(dict(file=fn.name,imagesPacked=len(maps),meshes=len([o for o in bpy.context.scene.objects if o.type=='MESH'])))
bpy.ops.wm.open_mainfile(filepath=str(path))
sc=bpy.context.scene;rows=[]
for f in range(1,sc.frame_end+1):
 sc.frame_set(f)
 h=-bpy.data.objects['FUR-02_LOD0'].location.y-.75
 z=bpy.data.objects['KIT-04_LOD0'].location.z-.794
 assert -.0001<=h<=.6001 and -.0001<=z<=.2401
 if f in trace:
  assert sc.camera.name=='Proxy walk' and abs(h-.60)<.0001 and abs(z)<.0001
  assert (sc.camera.location-trace[f]).length<1e-5
 if f in (1,41,52,74,88,107,121,141,144,sc.frame_end) or f in keys.values():
  rows.append(dict(frame=f,pull=round(h,4),lift=round(z,4),camera=sc.camera.name,position=rounded(sc.camera.location)))
assert len(files)==10
(P/'proof.json').write_text(json.dumps(dict(reopened=files,frames=sc.frame_end,walkFrames=len(trace),timing=rows),indent=2))
print('FIT proof',sc.frame_end,len(trace),flush=True)
if 'render' in sys.argv:
 sc.render.resolution_x=650;sc.render.resolution_y=458;sc.cycles.samples=12
 for i,k in enumerate([3,5,8,11]):
  sc.frame_set(keys[k]);sc.render.filepath=str(P/f'Walk0{i+1}.png')
  bpy.ops.render.render(write_still=True)
