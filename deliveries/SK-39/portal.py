"""Resample the K-06 walk looking through Supply to Ration bins. QA-only fill lights, same camera path."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from room import *
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'out/Proof-Orchard.blend'))
sc=bpy.context.scene
key=json.loads((P/'proof.json').read_text())['results']['walks']['K-06']['waypoints']['2']
sc.frame_set(key+44)
assert sc.camera.name=='Walk K-06'
print('FIT portal',sc.frame_current,tuple(sc.camera.location),flush=True)
light((37.8,-17.11,3.31),(37,-14.56,1.18),276,(.89,.92,1.),2)
light((36.5,-11.94,3.31),(37,-10.42,1.36),575,(1.,.83,.62),3)
sc.render.resolution_x=546;sc.render.resolution_y=387;sc.cycles.samples=9
sc.render.filepath=str(P/'Walk03.png');bpy.ops.render.render(write_still=True)

