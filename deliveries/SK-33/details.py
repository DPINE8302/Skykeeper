"""Oven-room perspective studies from true imported geometry, daylight only."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from service import *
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
 sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.48
 sc.view_settings.exposure=-.93
 return sc
if __name__=='__main__':
 fast='quick' in sys.argv
 def photo(key,eye,aim,focal,w,h,sm):
  camera(sc,key+('-early' if fast else ''),eye,aim,focal,w//2 if fast else w,h//2 if fast else h,4 if fast else sm)
 o,c=setup();sc=lights()
 bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.12,1.80))
 wall=bpy.context.object;wall.dimensions=(30,.20,3.6);wall.data.materials.append(mat('Oven room limewash',(.25,.331,.344)))
 photo('Bakery',(2.57,-6.13,2.976),(0,-.885,1.003),53,1076,892,20)
 photo('Seal',(1.125,-2.32,1.41),(.770,-1.555,1.068),51,810,642,18)
 lid=bpy.data.objects['BreadLid'];lid.location+=V((-.462,0,-.166))
 photo('Crumb',(.836,-2.719,1.954),(.539,-1.55,1.018),44,914,646,18)
 person((1.77,-1.32,0))
 photo('Scale',(2.43,-6.751,2.277),(.342,-.773,1.034),47,1024,768,16)
