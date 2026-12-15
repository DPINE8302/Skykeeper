"""Perspective on the measured tabletop cluster, after reimport. Mannequin and stage are review-only."""
from pathlib import Path
import sys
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

if __name__=='__main__':
 fast='quick' in sys.argv
 def photo(key,eye,aim,focal,w,h,sm):
  camera(sc,key+('-early' if fast else ''),eye,aim,focal,w//2 if fast else w,h//2 if fast else h,4 if fast else sm)
 t,c,d=setup();sc=stage_lights()
 photo('Service',(2.34,-3.85,2.44),(0,-.29,.52),56,1200,858,44)
 photo('Slip',(-.251,-.373,1.39),(-.108,-.172,.877),45,844,674,24)
 c.location.y=-1.35
 photo('Weave',(-.852,-.783,1.114),(-.108,-1.35,.565),38,872,782,26)
 person((1.52,-.054,0))
 photo('Scale',(2.62,-4.61,2.19),(.29,-.31,.719),42,1100,804,22)
