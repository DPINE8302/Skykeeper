"""Dry bearing and local sheet transforms. No support members or span assertions."""
from pathlib import Path
import sys,math,json,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assembly import build,B,E,A,P
def tree(oo):
    V=[];F=[]
    for o in oo:
        n=len(V);V.extend([o.matrix_world@v.co for v in o.data.vertices])
        F.extend([tuple(n+i for i in p.vertices) for p in o.data.polygons])
    return BVHTree.FromPolygons(V,F,all_triangles=True)
def y(t,x,z,above):
    p=t.ray_cast(B((x,E+(2.1 if above else -.25),z)),B((0,-1 if above else 1,0)),3.)[0]
    assert p is not None,(x,z,above)
    return p.z
def summary(v):
    return dict(samples=len(v),minimum_mm=round(min(v)*1000,4),maximum_mm=round(max(v)*1000,4))
records=[]
for lod in range(3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    group,manifest=build(lod)
    def comp(prefix):return tree([o for k,items in group.items() if k.startswith(prefix) for o in items])
    crest,run,end,verge=[comp(x) for x in ('ridge','run','gable','verge')]
    contacts=[];shoe=[];heights=[]
    for k in range(300):
        x=(k+.5)*.01
        for u in [.007,.014,.021,.028]:
            for z in [2.8+u,3.2-u]:
                contacts.append(y(run,x,z,True)-y(crest,x,z,False))
        heights.append(y(crest,x,3.,True))
    for i in range(260):
        z=.20+i*.01
        for x in [-.25,-.15,-.05]:
            for z1 in [z,6-z]:
                shoe.append(y(end,x,z1,True)-y(verge,x,z1,False))
    r={'lod':lod,'ridge_onto_field':summary(contacts),'verge_onto_gable':summary(shoe),'peak_m':round(max(heights),5)}
    print('SEAT',r,flush=True)
    assert min(shoe)>-.00001 and max(shoe)<.00001
    assert min(contacts)>-.00001 and max(contacts)<.0062
    assert abs(max(heights)-(E+1.565))<.00001
    records.append(r)
(P/'Tests'/'seat.json').write_text(json.dumps(dict(method='positive overlap / negative floating, in vertical section. Ridge shoes intentionally overlap the field. Verge seats coincide on the sloping gable rebate.',levels=records),indent=2))

