"""SK-27 • camera studies of the actual imported models. Review illumination is not an authored fire effect."""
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
 scene=stage_lights()
 light((.34,-1.6,.559),(0,-.56,.578),21,(1.,.72,.49),.74)
 light((-.23,-1.035,.36),(.03,-.4,.26),7,(1.,.51,.24),.42)
 light((0,-.476,.371),(0,-.298,.176),2.8,(1.,.48,.12),.31)
 return scene
if __name__=='__main__':
 fast='quick' in sys.argv
 def photo(key,eye,aim,focal,w,h,sm):
  camera(sc,key+('-early' if fast else ''),eye,aim,focal,w//2 if fast else w,h//2 if fast else h,4 if fast else sm)
 t,p=setup();sc=lights()
 if 'wall' not in sys.argv:
  photo('Bearing',(-.224,-1.62,.742),(0,-.545,.68),59,956,652,22)
  p.location+=V((0,-.54,.032));bpy.data.objects['Lid'].location.z+=.21
  photo('Lift',(.28,-1.927,1.21),(0,-1.005,.783),53,866,845,24)
  p.location-=V((0,-.54,.032));bpy.data.objects['Lid'].location.z-=.21
 # Review-only back wall on the measured interior plane.
 bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.12,1.80))
 wall=bpy.context.object;wall.dimensions=(30,.20,3.6);wall.data.materials.append(mat('Kitchen limewash',(.326,.41,.395)))
 sc.view_settings.exposure=-.95
 photo('Hearth',(1.58,-3.92,1.38),(0,-.401,.796),56,1060,990,32)
 person((1.19,-.48,0))
 photo('Scale',(1.799,-4.299,1.714),(.342,-.339,.821),49,999,815,20)
