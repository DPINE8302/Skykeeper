"""Continuous clearance bounds for the imported motion alongside sampled poses.
The imported clip keeps the axis vertical. A fixed bore is smaller between
two polygon corners than at a corner, so use its minimum edge radius.
"""
import bpy,math,json
from pathlib import Path
from mathutils import Vector as V
base=Path(__file__).resolve().parent.parent
bpy.ops.wm.open_mainfile(filepath=str(base/'source'/'AGR-12.blend'),load_ui=False)
sc=bpy.context.scene;sc.frame_set(1)
def verts(n):
    o=bpy.data.objects[n];return [o.matrix_world@v.co for v in o.data.vertices]
def at_axis(p):return V((p.x,p.y+.063))
def radius(n):return max(at_axis(p).length for p in verts(n))
def bore(n):
    v=list(map(at_axis,verts(n)))
    def edge(x,y):
        d=y-x
        a=0. if d.length_squared<1e-11 else max(0,min(1,-x.dot(d)/d.length_squared))
        return (x+a*d).length
    return min(edge(v[a],v[b])for e in bpy.data.objects[n].data.edges for a,b in [e.vertices])
def low(n):return min(p.z for p in verts(n))
def high(n):return max(p.z for p in verts(n))
r=max(radius('Spindle'),radius('Lead.13x50'))
w=max(radius('Wheel rim'),radius('Knob'),radius('Spoke.0'))
gaps={'nut_minimum_around_lead':bore('Nut')-r,'bearing_minimum_around_lead':bore('Bearing')-r,
      'wheel_to_depth_limit':.225-.063-w,'wheel_hub_above_lintel':low('Hub')-high('Lintel'),
      'travel_nut_to_stationary_bearing_open':low('Bearing')-(high('Nut')+.50),
      'shutter_to_stationary_bearing_open_vertical':low('Bearing')-(high('Panel.4')+.50),
      'drive_to_bolster_depth':min(p.y for p in verts('Lift bolster'))+.063-r}
assert min(gaps.values())>.001,gaps
assert min(abs(p.x)for p in verts('East Post'))>w
out=dict(check='Reopened authoring mesh conservative radial and axial limits, metres. Applies to the near level, not a gear-load or fluid test. Radius is measured perpendicular to shaft, including the projecting thread. Aperture uses the minimum distance to any bore edge, not its nominal polygon radius.', lead_radius_m=round(r,6),wheel_radius_m=round(w,6),gap_mm={n:round(d*1000,3)for n,d in gaps.items()})
(base/'qa'/'Gauges.json').write_text(json.dumps(out,indent=2)+'\n')
print('GAUGES',out)
