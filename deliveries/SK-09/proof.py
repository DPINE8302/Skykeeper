"""Animation guide from the two round-tripped assets, not a game prefab. Reopen before approval."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from context import *
setup();sc=stage_lights()
drawer=bpy.data.objects['Drawer'];base=drawer.location.y
flame=bpy.data.objects['Flame']
wheel=bpy.data.objects['Wheel'];wheel.rotation_mode='XYZ'
sc.render.fps=24;sc.frame_start=1;sc.frame_end=96
sc.render.resolution_x=1250;sc.render.resolution_y=820;sc.render.resolution_percentage=100
for frame,value in [(1,0),(24,0),(48,-.294),(72,-.294),(96,0)]:
 drawer.location.y=base+value;drawer.keyframe_insert(data_path='location',index=1,frame=frame)
for frame,a in [(1,0),(22,75),(87,75),(96,0)]:
 wheel.rotation_euler.y=radians(a);wheel.keyframe_insert(data_path='rotation_euler',index=1,frame=frame)
data=bpy.data.lights.new('Practical study','POINT');data.color=(1,.43,.09);data.shadow_soft_size=.036
p=bpy.data.objects.new('Practical study',data);bpy.context.collection.objects.link(p);p.location=(.488,.114,1.01)
for frame,unlit in [(1,True),(16,True),(17,False),(91,False),(92,True),(96,True)]:
 flame.hide_render=unlit;flame.hide_viewport=unlit
 for key in ['hide_render','hide_viewport']:flame.keyframe_insert(data_path=key,frame=frame)
 data.energy=0 if unlit else 6;data.keyframe_insert(data_path='energy',frame=frame)
for frame,name in [(1,'Turn wick'),(17,'Light'),(24,'Pull'),(48,'Inspect'),(72,'Return'),(92,'Extinguish')]:sc.timeline_markers.new(name,frame=frame)
o=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'));bpy.context.collection.objects.link(o);sc.camera=o
o.location=(1.28,-2.88,1.89);o.rotation_euler=(V((0,-.02,.571))-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=52
sc.frame_set(48);bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'out/Proof-Bench.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'out/Proof-Bench.blend'))
sc=bpy.context.scene;drawer=bpy.data.objects['Drawer'];flame=bpy.data.objects['Flame']
rows=[]
for i in range(1,97):
 sc.frame_set(i)
 travel=base-drawer.location.y;off=flame.hide_render
 assert -.0001<travel<.2941
 if i==48: assert abs(travel-.294)<.0001
 if i in (1,96):assert abs(travel)<.0001
 assert off==(i<17 or i>=92)
 if i in (1,17,24,48,72,92,96):rows.append(dict(frame=i,drawer_m=round(travel,5),lit=not off))
(ROOT/'review/animation.json').write_text(json.dumps(dict(file='out/Proof-Bench.blend',verifiedFrames=96,markers=rows),indent=2))
