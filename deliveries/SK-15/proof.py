"""Editable 24fps proof. All models are imported and the two cut cameras follow their real placement."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from room import *
roots=setup();sc=stage_lights()
sc.frame_start=1;sc.frame_end=180;sc.render.fps=24
sc.render.resolution_x=960;sc.render.resolution_y=680;sc.render.resolution_percentage=100
for o in sc.objects:
 if o.type=='LIGHT':o.hide_render=True
light((15.17,10.24,3.19),(16.32,11.8,.53),341,(1.,.845,.64),2.2)
light((17.43,12.94,2.53),(16.32,12.3,.35),193,(.68,.87,1),1.6)
light((14.37,.73,2.41),(12.25,2.4,.984),156,(1.,.84,.64),1.43)
light((13.73,3.44,2.45),(12.25,2.4,.984),83,(.6,.81,1.),1.12)
def cut(frame,name,eye,target,lens):
 c=bpy.data.objects.new(name,bpy.data.cameras.new(name));bpy.context.collection.objects.link(c)
 c.data.lens=lens;c.location=eye;c.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
 sc.timeline_markers.new(name,frame=frame).camera=c;sc.camera=c
cut(1,'Chest',(15.36,9.97,1.43),(16.32,11.82,.472),46)
cut(85,'Cupboard',(13.93,3.25,1.474),(12.72,2.4,1.154),48)
lid=bpy.data.objects['HingedLid'];lid.rotation_mode='XYZ'
for f,a in [(1,0),(8,0),(38,-104),(58,-104),(83,0)]:
 lid.rotation_euler.x=radians(a);lid.keyframe_insert(data_path='rotation_euler',index=0,frame=f)
j=roots['KIT-05'];base=j.location.copy()
for f,x,h in [(1,0,0),(90,0,0),(96,0,.009),(112,.5,.009),(118,.5,.141),(152,.5,.141),(157,.5,.009),(173,0,.009),(180,0,0)]:
 j.location=base+V((x,0,h));j.keyframe_insert(data_path='location',frame=f)
st=bpy.data.objects['Stopper'];z=st.location.z
for f,h in [(1,0),(118,0),(132,.09),(140,.09),(151,0)]:
 st.location.z=z+h;st.keyframe_insert(data_path='location',index=2,frame=f)
for obj in (j,st,lid):
 for curve in obj.animation_data.action.fcurves:
  for k in curve.keyframe_points:k.interpolation='LINEAR'
sc.frame_set(39)
bpy.ops.file.pack_all()
path=ROOT/'out/Proof-Cottage.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
files=[]
for fn in sorted((ROOT/'out').glob('*.blend')):
 bpy.ops.wm.open_mainfile(filepath=str(fn))
 maps=[im for im in bpy.data.images if im.users and im.source=='FILE'];assert maps and all(im.packed_file for im in maps)
 files.append(dict(file=fn.name,imagesPacked=len(maps),meshes=len([o for o in bpy.context.scene.objects if o.type=='MESH'])))
bpy.ops.wm.open_mainfile(filepath=str(path))
sc=bpy.context.scene;rows=[]
for f in range(1,181):
 sc.frame_set(f)
 dx,_,dz=bpy.data.objects['KIT-05_LOD0'].location-base
 a=math.degrees(bpy.data.objects['HingedLid'].rotation_euler.x)
 lift=bpy.data.objects['Stopper'].location.z-z
 assert -.0001<=dx<=.5001 and -.0001<=dz<=.1411 and -104.001<=a<=.001
 if f==38:assert abs(a+104)<.0001
 if lift>.0001:assert dx>.499 and dz>.140
 if f in (1,38,83,85,96,112,118,132,151,173,180):rows.append(dict(frame=f,angle=round(a,4),withdraw=round(dx,4),heightChange=round(dz,4),stopperLift=round(lift,4),camera=sc.camera.name))
assert math.isclose(dx,0,abs_tol=.0001) and abs(a)<1e-5 and abs(dz)<1e-5
assert len(files)==13
(P/'proof.json').write_text(json.dumps(dict(reopened=files,frames=180,timing=rows),indent=2))

