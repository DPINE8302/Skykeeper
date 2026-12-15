"""Orchard transfer perspective studies from true imported geometry, daylight only."""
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
 light((1.55,-1.85,1.066),(1.65,-.25,.84),24,(1.,.83,.63),1.6)
 light((-.265,-.758,2.115),(-.226,-.4,.97),13,(.89,.91,1.),.66)
 sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.48
 sc.view_settings.exposure=-.93
 return sc
if __name__=='__main__':
 fast='quick' in sys.argv
 def photo(key,eye,aim,focal,w,h,sm):
  camera(sc,key+('-early' if fast else ''),eye,aim,focal,w//2 if fast else w,h//2 if fast else h,4 if fast else sm)
 t,c=setup_pair(0);sc=lights()
 bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.435,1.80))
 wall=bpy.context.object;wall.dimensions=(30,.2,3.6);wall.data.materials.append(mat('QA plaster',(.176,.294,.301)))
 bpy.data.objects['Slide_High'].location.y=-.29
 bpy.data.objects['Slide_West3'].location.y=-.298
 photo('Orchard',(2.671,-4.323,2.399),(.973,-.114,.584),46,1092,722,28)
 photo('Rings',(1.108,-1.882,1.661),(1.594,-.352,.86),45,942,644,22)
 photo('Archive',(-.253,-1.753,1.643),(-.180,-.334,.94),53,870,679,22)
 person((-.974,-.24,0))
 photo('Scale',(2.084,-5.81,2.009),(.580,-.124,.86),48,1056,706,18)
