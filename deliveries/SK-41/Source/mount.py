"""SK-41. Neutral mounting rig only; all formulas in Blender author space, +Y into wall."""
import math
POS={'FLR2-07':(-4.7,.083),'FLR2-08':(4.2,.156)}
BAYS=[(0,0.,18),(1,-15.,9),(2,15.,0)]
WINDOW=2.5
BED=3.30
def foot(y,z,slope):
    # Keep wall parallel. Only the foot may move along the vertical axis.
    return z+y*math.tan(math.radians(slope))*max(0,min(1,(.445-z)/.325))
def placements():
    for lod,origin,slope in BAYS:
        for name,(x,back) in POS.items():yield name,lod,origin+x,-back,slope

