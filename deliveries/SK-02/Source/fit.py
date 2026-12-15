"""Blender 4.3.2. Optional private mechanism preview, not a world scene or Unity implementation."""
import bpy,sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import reset,row,studio,camera,B,P
s=reset();row(0,0);studio()
s.render.fps=24;s.frame_start=1;s.frame_end=144
s.render.resolution_x=1280;s.render.resolution_y=720
camera((4.80,2.38,5.60),(1.29,1.44,.22),7.15,35,False)
h=bpy.data.objects['Hinge_Y'];h.rotation_mode='XYZ'
a=bpy.data.objects['Latch_X'];a0=a.location.x
for f,x,t in [(1,0,0),(11,0,0),(20,-.133,0),(28,-.133,0),(61,-.133,100),(91,-.133,100),(124,-.133,0),(131,-.133,0),(142,0,0),(144,0,0)]:
    a.location.x=a0+x;a.keyframe_insert(data_path='location',index=0,frame=f)
    h.rotation_euler.z=-math.radians(t);h.keyframe_insert(data_path='rotation_euler',index=2,frame=f)
for ob in (a,h):
    for fc in ob.animation_data.action.fcurves:
        for p in fc.keyframe_points:p.interpolation='BEZIER';p.handle_left_type='AUTO_CLAMPED';p.handle_right_type='AUTO_CLAMPED'
for f,label in [(1,'SHUT'),(20,'UNLATCHED'),(61,'CLEAR'),(91,'CLOSING'),(124,'STOP'),(142,'LATCHED')]:s.timeline_markers.new(label,frame=f)
C=bpy.data.collections.new('QA • collider boxes (toggle to inspect)');s.collection.children.link(C)
for ob in list(bpy.data.objects):
    if ob.type!='EMPTY':continue
    ob.hide_set(True)
    if not ob.name.startswith(('COL_','TRG_')):continue
    size=ob['size_xyz']
    bpy.ops.mesh.primitive_cube_add(size=1)
    box=bpy.context.object;box.name='QA_'+ob.name
    for co in list(box.users_collection):co.objects.unlink(box)
    C.objects.link(box);box.parent=ob.parent;box.location=ob.location.copy()
    box.scale.x=size[0];box.scale.y=size[2];box.scale.z=size[1]
    box.hide_render=True;box.display_type='WIRE'
    box.color=(.3,.8,1.,1.)
C.hide_viewport=True;C.hide_render=True
s.frame_set(1);bpy.ops.object.select_all(action='DESELECT')
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(P/'Source'/'SK-02-Fit.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(P/'Source'/'SK-02-Fit.blend'),load_ui=False)
s=bpy.context.scene
fchecks=[]
for f in range(1,145):
    s.frame_set(f)
    angle=round(-math.degrees(bpy.data.objects['Hinge_Y'].rotation_euler.z),3)
    latch=round(bpy.data.objects['Latch_X'].location.x-a0,5)
    assert 0<=angle<=100 and -.133<=latch<=0,(f,angle,latch)
    if angle>0:assert latch==-.133
    if f in (1,20,61,91,124,142):fchecks.append([f,angle,latch])
(P/'Tests'/'mechanism.json').write_text(json.dumps({'fps':24,'frames_checked':144,'keyframes_frame_degrees_slideX':fchecks},indent=2))
print('FIT OK',fchecks)
