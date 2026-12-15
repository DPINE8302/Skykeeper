"""Close views of real details, not additional exports."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
if 'chest' in sys.argv:
 clean();r=import_model('FUR-06');lid=bpy.data.objects['HingedLid'];lid.rotation_mode="XYZ";lid.rotation_euler.x=-radians(104)
 sc=stage_lights();sc.cycles.samples=14
 render("Open",(0,.038,.475),1.71,20,34,806,622)
 lid.rotation_euler.x=-radians(53);render("Half",(0,.048,.433),1.57,-30,22,806,622)
if 'pitcher' in sys.argv:
 clean();r=import_model('KIT-05');sc=stage_lights();sc.cycles.samples=18
 bpy.data.objects['Stopper'].location.x+=.177;bpy.data.objects['Stopper'].location.z=.006
 render("Mouth",(0,0,.16),.575,-24,56,710,615)

