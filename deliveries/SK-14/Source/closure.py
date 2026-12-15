"""Measured rays on the actual imported roof, plus a separate restricted SK-02 / SK-08 consumer fit."""
from pathlib import Path
import sys,math,json,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from itertools import product
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assembly import build,B,E,A,P
def tree(oo):
    V=[];F=[]
    for o in oo:
        n=len(V);V.extend([o.matrix_world@v.co for v in o.data.vertices])
        F.extend([tuple(n+i for i in p.vertices) for p in o.data.polygons])
    return BVHTree.FromPolygons(V,F,all_triangles=True)
peers=[Path(s) for s in sys.argv[sys.argv.index('--')+1:][:2]]
rows=[]
for l in range(3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups,record=build(l,peers,True)
    def objects(names):return [o for key,oo in groups.items() if key.startswith(names) for o in oo]
    roof=tree(objects(('run','ridge','gable','verge')))
    field=tree(objects('run'))
    end=tree(objects('gable'))
    bearing=tree(objects(('entry','window','rear')))
    complete=tree(objects(('run','ridge','gable','verge','entry','leaf','rear','window','unit')))
    floor=tree(objects('floor'))
    r={'level':l};counts={}
    def probe(t,kind,from_xyz,dir_xyz,dist):
        hit,_,_,_=t.ray_cast(B(from_xyz),B(dir_xyz),dist)
        if hit is None:raise AssertionError((kind,l,from_xyz))
        counts[kind]=counts.get(kind,0)+1
        return hit.z
    def rain(t,label,x,z):
        return probe(t,label,(x,E+2.2,z),(0,-1,0),2.21)
    for i in range(-30,300):
        for j in range(300):rain(roof,'skin_grid',(i+.5)*.01,(j+.5)*.02)
    for x in [-.0001,.0001,2.9999,.0005,2.9995]:
        for z in [(j+.5)*.01 for j in range(600)]:
            rain(roof,'joint_edges',x,z)
    for i in range(300):
        x=(i+.5)*.01
        for z in [.0001,.005,.111,.199,.2001,2.799,2.801,2.985,2.9999]:
            for d in [z,6-z]:
                rain(roof,'eave_ridge_bands',x,d);rain(field,'underlay',x,d)
    for j in range(600):
        z=(j+.5)*.01
        for q in [.001,.024,.076,.121,.145]:
            probe(end,'gable_rebate',(-.50,E+.45*min(z,6-z)+q,z),(1,0,0),.54)
    # Free rays across the entire top edge and service strip verify the previous wall seats.
    joint=[];minimum=999.;maximum=0.
    for i in range(300):
        x=(i+.5)*.01
        for z,d in [(-.3,1),(6.3,-1)]:
            for dy in [-.002,-.00005,.00005,.002]:
                probe(complete,'wall_eave_closure',(x,E+dy,z),(0,0,d),.45)
        for z in [.024,.055,5.976,5.945]:
            cap=probe(bearing,'bearing_top',(x,4.,z),(0,-1,0),.45)
            bed=probe(field,'heel_bottom',(x,3.50,z),(0,1,0),.45)
            joint.append(cap-bed)
    assert min(joint)>-.000015 and max(joint)<.00015,(min(joint),max(joint))
    r['wall_heel_contact_mm']=[round(min(joint)*1e3,4),round(max(joint)*1e3,4)]
    for j in range(300):
        z=(j+.5)*.02
        for dy in [-.00005,.00005]:
            probe(complete,'wall_gable_closure',(-.47,E+dy,z),(1,0,0),.50)
    # Open leaf and actual earlier wall/flags. Mannequin enclosed in a 0.70 × 1.83 × 0.70 m prism.
    F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    steps=0
    for x in [1.25,1.5,1.75]:
        for j in list(range(-20,221))+list(range(220,-21,-1)):
            z=j*.025
            vs=[(x+dx,-z+dz,h) for dx,dz,h in product((-.35,.35),(-.35,.35),(0,1.83))]
            assert not complete.overlap(BVHTree.FromPolygons(vs,F)),('collision',x,j)
            if z>.01:
                hit=probe(floor,'floor',(x,.1,z),(0,-1,0),.12)
                assert -.0041<hit<.0001
                y=probe(roof,'headroom',(x,1.83,z),(0,1,0),4.)
                minimum=min(y,minimum);maximum=max(y,maximum)
            steps+=1
    r.update(counts=counts,missing=0,clear_prism_positions=steps,min_max_underside_m=[round(minimum,5),round(maximum,5)],minimum_extra_above_183cm=round(minimum-1.83,5))
    assert minimum>3.59
    print(r,flush=True)
    rows.append(r)
    if l==0:(P/'Tests'/'placements.json').write_text(json.dumps(record,indent=2))
(P/'Tests'/'closure.json').write_text(json.dumps(dict(method='Ray coverage and imported-mesh contacts only. Not a rain simulation, code certification, native engine test or span calculation.',eave=E,pitch_deg=A,levels=rows),indent=2))
