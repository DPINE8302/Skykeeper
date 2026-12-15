"""Companion to the conservative fixed-base reach check. A separate following-worker path."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from service import *
rows=[]
for item in setup():
 for slide in [o for o in item.children if o.name.startswith('Slide_')]:
  screen=slide.name in ('Slide_High','Slide_Low')
  distance=.29 if screen else .545
  label=slide.name[6:];fixed=bvh(*aggregate(item,[o.name for o in slide.children]))
  start=bpy.data.objects['SOCKET_'+label+'_pull'].matrix_world.translation
  crouch=.75 if start.z<.3 else .892 if start.z<.60 else 1.285
  shoulder=V((start.x,start.y-.329,crouch));delta=start-shoulder
  positions=np.linspace(0,distance,math.ceil(distance/.005)+1)
  assert delta.length<.65
  hits=rays=0
  for s in positions:
   elbow=shoulder-Y*s
   for a in np.linspace(0,tau,12,endpoint=False):
    p=elbow+.03*(X*cos(a)+X.cross(delta.normalized())*sin(a))
    # Probe the tool side of the moving arm through the air, outside the last 50 mm of grip.
    rays+=1
    if fixed.ray_cast(p,delta.normalized(),delta.length-.050)[0]:hits+=1
  print("FIT following worker",label,len(positions),hits,flush=True)
  assert not hits
  rows.append(dict(slide=label,shoulderZ=crouch,startBodyY=round(shoulder.y,4),endBodyY=round(shoulder.y-distance,4),reach=round(delta.length,4),rays=rays,airHits=hits))
(P/'stance.json').write_text(json.dumps(dict(method="Alternate moving shoulder stance on LOD0, one slide at a time, worker backs away with grip, straight radial probes 30 mm from axis excluding final 50 mm at grip. No hand IK or full human collision claim.",rows=rows),indent=2))
