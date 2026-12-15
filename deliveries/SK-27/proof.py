"""Review-only stove use passes and continuous approaches in separate isolated, measured studies."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from room import *
from details import lights
def proof(k):
 t,d=setup();sc=lights();sc.view_settings.exposure=-.94
 plan,leaves,swings,reserve,baseX,baseD,route=layout(k)
 sc.render.resolution_x=960;sc.render.resolution_y=680;sc.render.resolution_percentage=100
 sc.cycles.samples=12;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 sc.frame_start=1;sc.render.fps=24
 def loc(x,y,z):return V((baseX-x,y-baseD,z))
 def cut(frame,name,eye,target,lens):
  cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));bpy.context.collection.objects.link(cam)
  cam.data.lens=lens;cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
  sc.timeline_markers.new(name,frame=frame).camera=cam;sc.camera=cam
  return cam
 cut(1,'Remove only the lid',(-.46,-2.047,.865),(0,-.705,.726),48)
 cut(66,'Withdraw then open',(.545,-2.095,1.063),(0,-.785,.765),49)
 walk=cut(136,'Walk',(0,-2,1.5),(0,-.4,.75),21)
 lid=bpy.data.objects['Lid']
 for f,y,z in [(1,0,0),(67,0,0),(73,0,.032),(88,.54,.032),(113,.54,.032),(129,0,.032),(135,0,0)]:
  d.location=(0,-.494-y,.56+z);d.keyframe_insert(data_path='location',frame=f)
 for f,y,z in [(1,0,0),(6,0,0),(13,0,.042),(29,.54,.042),(43,.54,.042),(59,0,.042),(65,0,0),(89,0,0),(99,0,.21),(105,0,.21),(112,0,0)]:
  lid.location=(0,-y,.182+z);lid.keyframe_insert(data_path='location',frame=f)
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
 trace={};f=136;prev=0.;keys={};poses={}
 for i,(a,b) in enumerate(zip(route,route[1:])):
  n=math.ceil(math.dist(a,b)*24/(1.66 if i not in [3,4] else .54))
  for j in range(n+int(i==len(route)-2)):
   fraction=j/n;px,pd=np.array(a)*(1-fraction)+np.array(b)*fraction
   # Backstep by .54 as the pot comes forward. Both hands would be occupied.
   q=(fraction if i==3 else 1-fraction if i==4 else 0.)
   rise=.032 if i in [3,4] else .032*max(0.,(fraction-.86)/.14) if i==2 else .032*max(0.,1-fraction/.14) if i==5 else 0.
   d.location=(0,-.494-.54*q,.56+rise);d.keyframe_insert(data_path='location',frame=f)
   lower=1 if i in [3,4] else min(1.,max(0.,(pd-15.1)/1.42))
   eye=loc(px,pd,1.58-.648*lower)
   aim=V((0,-.494-.54*q,.694))
   if i==0:
    blend=min(1.,max(0.,(pd-12.1)/2.34));aim=loc(13.5,18,1.42).lerp(aim,blend)
   if i>=5:
    blend=min(1.,max(0.,(16.618-pd)/2.178));aim=aim.lerp(loc(13.5,10.1,1.42),blend)
   if i==7:aim=loc(13.5,-6.,1.45)
   dx,dy,dz=aim-eye;yaw=math.atan2(-dx,dy)
   while yaw-prev>pi:yaw-=2*pi
   while yaw-prev< -pi:yaw+=2*pi
   prev=yaw;walk.location=eye
   walk.rotation_euler=(math.atan2(math.hypot(dx,dy),-dz),0,yaw)
   walk.keyframe_insert(data_path='location',frame=f);walk.keyframe_insert(data_path='rotation_euler',frame=f)
   trace[f]=eye.copy();poses[f]=d.location.copy()
   if j==0:keys[i]=f
   f+=1
 for obj in [walk,lid,d]:
  for curve in obj.animation_data.action.fcurves:
   for kp in curve.keyframe_points:kp.interpolation='LINEAR'
 sc.frame_end=f-1;sc.frame_set(1);bpy.ops.file.pack_all()
 path=ROOT/f'out/Proof-{k}.blend'
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(path))
 sc=bpy.context.scene;rows=[]
 for f in range(1,sc.frame_end+1):
  sc.frame_set(f)
  now=bpy.data.objects['KIT-03_LOD0'].location
  lid=bpy.data.objects['Lid'];knob=bpy.data.objects['SOCKET_Lid']
  assert (knob.matrix_world.translation-lid.matrix_world.translation-V((0,0,.07))).length<.00001
  assert -.0001<=-now.y-.494<=.5401 and -.0001<=now.z-.56<=.0321
  if f in trace:
   assert sc.camera.name=='Walk' and (sc.camera.location-trace[f]).length<1e-5
   assert (now-poses[f]).length<1e-5
  if f in [1,13,29,59,65,73,88,99,112,129,135,sc.frame_end] or f in keys.values():
   rows.append(dict(frame=f,pot=rounded(now),lidLocal=rounded(lid.location),camera=sc.camera.name,eye=rounded(sc.camera.location)))
 print('FIT proof',k,sc.frame_end,len(trace),flush=True)
 info=dict(frames=sc.frame_end,walkFrames=len(trace),timing=rows)
 if 'render' in sys.argv:
  sc.render.resolution_x=566;sc.render.resolution_y=400;sc.cycles.samples=9
  for frame,i in zip([keys[2],keys[4]],([1,2] if k=='L-03' else [3,4])):
   sc.frame_set(frame);sc.render.filepath=str(P/f'Walk0{i}.png');bpy.ops.render.render(write_still=True)
 return info
if __name__=='__main__':
 proofdata={k:proof(k) for k in ['L-03','L-04']}
 files=[]
 for fn in sorted((ROOT/'out').glob('*.blend')):
  bpy.ops.wm.open_mainfile(filepath=str(fn))
  maps=[im for im in bpy.data.images if im.users and im.source=='FILE'];assert maps and all(im.packed_file for im in maps)
  files.append(dict(file=fn.name,imagesPacked=len(maps),meshes=len([o for o in bpy.context.scene.objects if o.type=='MESH'])))
 assert len(files)==8
 (P/'proof.json').write_text(json.dumps(dict(reopened=files,results=proofdata),indent=2))
