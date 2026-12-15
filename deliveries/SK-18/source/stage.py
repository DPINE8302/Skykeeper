"""Inspect actual poses on the isolated display and a proposed approach. Not the M-06 layout."""
from pathlib import Path
import bpy,json,math
from mathutils import Vector
D=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(D/'source'/'Still-Pool-Review.blend'),load_ui=False,use_scripts=False)
bpy.context.view_layer.update()
def xyz(p):return (p.x,p.z,-p.y)
data={};width=.64*.5;zstop=.610
for tag in ['AST-05','AST-10']:
 o=bpy.data.objects[tag+'_LOD0'];vals=[xyz(v.matrix_world@q.co) for v in o.children_recursive if v.type=='MESH' for q in v.data.vertices]
 socket=next(k for k in o.children_recursive if k.name.startswith('Socket_Use'))
 s=xyz(socket.matrix_world.translation)
 lo=[min(q) for q in zip(*vals)];hi=[max(q) for q in zip(*vals)]
 data[tag]=dict(centre=xyz(o.location),bounds=[lo,hi],use=s,same_height_horizontal_reach=zstop-s[2],body_rest_margin=zstop-width-hi[2])
 assert 0<zstop-s[2]<.60 and zstop-width>hi[2]
flat=[]
for ob in bpy.context.scene.objects:
 if ob.type!='MESH' or ob.parent:continue
 fb=[xyz(ob.matrix_world@Vector(c)) for c in ob.bound_box]
 if max(y for x,y,z in fb)>0 and min(y for x,y,z in fb)<1.80:flat.append(max(z for x,y,z in fb))
front=max(flat);assert abs(front-.249)<.001
margin=zstop-width-front;assert margin>.04
cam=xyz(bpy.context.scene.camera.matrix_world.translation)
r=dict(camera=cam,instruments=data,assumed_height_m=1.80,assumed_radius_m=width,proposed_stopping_z_m=zstop,counter_face_z_m=front,counter_clearance_m=margin,proposal='Reserve 1.20 m walking aisle in front of the counter. Same-height socket reaches only. No actual pose, hand sweep or native scene test.')
print(r)
(D/'qa'/'stage.json').write_text(json.dumps(r,indent=1))
