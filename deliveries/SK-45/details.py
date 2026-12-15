"""Wash-house perspective studies from true imported geometry, daylight only."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from room import *
from gallery import person
def camera(sc,name,eye,target,focal,w,h,samples):
 if not sc.camera:
  c=bpy.data.cameras.new('Study lens');o=bpy.data.objects.new('Study lens',c);bpy.context.collection.objects.link(o);sc.camera=o
 cam=sc.camera;cam.data.type='PERSP';cam.data.lens=focal;cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
 sc.cycles.samples=samples;sc.render.filepath=str(P/f'{name}.png');sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 bpy.ops.render.render(write_still=True)

def lights():
 sc=stage_lights()
 light((-.20,-2.36,1.22),(-.18,-.55,1.19),13,(1.0,.807,.577),.72)
 light((1.84,-2.54,2.517),(.70,-1.43,1.108),31,(.72,.85,1.),.85)
 light((-1.92,-1.95,.80),(-1.32,-.47,.21),48,(.96,.85,.69),1.16)
 light((1.67,-1.64,2.44),(1.15,-.48,.75),37,(.72,.89,1.),1.15)
 sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.48
 sc.view_settings.exposure=-.93
 return sc
if __name__=='__main__':
 fast='quick' in sys.argv
 def photo(key,eye,aim,focal,w,h,sm):
  camera(sc,key+('-early' if fast else ''),eye,aim,focal,w//2 if fast else w,h//2 if fast else h,4 if fast else sm)
 t,b,c=arrange();sc=lights()
 bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.14,1.80))
 wall=bpy.context.object;wall.dimensions=(30,.2,3.6);wall.data.materials.append(mat('QA plaster',(.216,.331,.35)))
 bpy.ops.mesh.primitive_plane_add(size=1,location=(1.285,-.810,-.001))
 wetMat=bpy.context.object;wetMat.dimensions=(1.73,1.70,0);wetMat.data.materials.append(mat('QA wash zone',(.13,.228,.243)))
 photo('Entry',(1.38,-6.52,2.78),(-.497,-.385,.761),43,1056,644,19)
 photo('Basin',(1.993,-1.733,1.78),(1.23,-.361,.826),46,814,640,15)
 left=bpy.data.objects['Move_StormBoot_L'];left.location+=V((0,-.470,.008))
 photo('Boot',(-1.868,-1.763,.801),(-1.319,-.375,.266),47,829,672,15)
 left.location+=V((0,.470,-.008))
 photo('Hook',(-2.07,-1.573,1.66),(-2.575,-.431,1.284),44,788,837,16)
 person((.015,-.545,0))
 photo('Scale',(1.202,-6.948,2.459),(-.486,-.454,.81),45,1036,625,15)
