"""Continuous route exclusion against tilted GLB bounds; no game-engine simulation."""
from bank import *
from test_geometry import read
import numpy as np
def audit():
    data={}
    for p in sorted(Path('Models').glob('*.glb')):
        primitives=read(p)
        v=np.vstack([a['POSITION'][:,[0,2,1]]*[1,-1,1] for m,t,a,ind in primitives])
        w=max(float(a['TEXCOORD_1'][:,0].max()) for m,t,a,ind in read(p))
        data[p.stem]=(v,w*(.057 if '09_' in p.name else .012))
    a=radians(ANGLE)
    bounds=[]
    for name,lod,x,y in placements():
        k=name+'_LOD'+str(lod)
        v,pad=data[k]
        sign=1 if x>0 else -1
        h=(abs(x)-BREAK)*tan(a)
        u=np.column_stack([x+sign*(cos(a)*v[:,1]-sin(a)*v[:,2]),y-sign*v[:,0],h+sin(a)*v[:,1]+cos(a)*v[:,2]])
        bounds.append((k,u.min(0)-pad,u.max(0)+pad))
    rows=[]
    for x in [-.64,0.,.64]:
        for radius,zmin,zmax,label in [(.32,0,1.8,'capsule'),(.075,1.545,1.695,'eye')]:
            # Swept over the *entire* 15.2 m length; enclosing box is conservative, including both ends.
            lower=np.array([x-radius,-7.6-radius,zmin])
            upper=np.array([x+radius, 7.6+radius,zmax])
            def d(lo,hi):return np.linalg.norm(np.maximum(np.maximum(lower-hi,lo-upper),0))
            distance,nearest=min((float(d(lo,hi)),k) for k,lo,hi in bounds)
            assert distance>0
            rows.append(dict(laneX=x,volume=label,nearest=nearest,minClearanceLowerBound_m=round(distance,5)))
    report=dict(frame='Blender Z-up proof only',instances=len(bounds),pathLength_m=15.2,pathWidth_m=2.0,method='swept AABB vs GLB bounds padded at full TEXCOORD_1.x wind amplitude, no phase sampling',capsuleHeight_m=1.8,capsuleRadius_m=.32,eyeHeight_m=1.62,eyeRadius_m=.075,occupiedSweeps=0,sweeps=rows,unity='not tested')
    Path('Tests/traversal.json').write_text(json.dumps(report,indent=2))
    print(rows)
if __name__=='__main__':audit()
