"""Isolated SK-20 vertical stack tests, millimetres. Not a structural calculation."""
from pathlib import Path
import sys,math,json,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from section import build,B,E,A,P
def tree(oo):
    V=[];F=[]
    for o in oo:
        n=len(V);V.extend([o.matrix_world@v.co for v in o.data.vertices])
        F.extend([tuple(n+i for i in p.vertices) for p in o.data.polygons])
    return BVHTree.FromPolygons(V,F,all_triangles=True)

def y(t,x,z,at,sign):
    p=t.ray_cast(B((x,at,z)),B((0,sign,0)),7.)[0]
    assert p is not None,(x,z,at,sign)
    return p.z
def summary(v):
    return dict(samples=len(v),minimum_mm=round(min(v)*1000,4),maximum_mm=round(max(v)*1000,4))
records=[];args=[Path(a).resolve() for a in sys.argv[sys.argv.index('--')+1:]]
for lod in range(3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    group,manifest=build(lod,args)
    def comp(*prefix):return tree([o for k,items in group.items() if k in prefix or k.split('.')[0] in prefix for o in items])
    roof,truss,wall,foot,floor=[comp(*x) for x in [('run',),('truss',),('entry','rear'),('front_foot','rear_foot'),('floor',)]]
    seats=[];shoes=[];flag=[];stone=[];posts=[];joints=[]
    for k in range(270):
        for x in [1.44,1.50,1.56]:
            for z in [.218+k*.01,6-(.218+k*.01)]:
                seats.append(y(truss,x,z,5.8,-1)-y(roof,x,z,3.,1))
    for k in range(14):
        for x in [1.416,1.46,1.54,1.584]:
            for z in [.007+k*.01,6-(.007+k*.01)]:
                shoes.append(y(wall,x,z,4.,-1)-y(truss,x,z,3.1,1))
    for k in range(280):
        x=.107+k*.01
        for z in [.104,5.896]:
            flag.append(y(foot,x,z,.1,-1)-y(floor,x,z,-.65,1))
        for z in [-.052,6.052]:
            if z<0 and .74<x<2.26:continue
            stone.append(y(foot,x,z,.1,-1)-y(wall,x,z,-.7,1))
        for z in [0,6]:
            posts.append(y(foot,x,z,-.65,1))
    print('CHECK',[(name,summary(values),[(i,round(y,6)) for i,y in enumerate(values) if abs(y)>.00001][:12]) for name,values in zip(('seats','flag','stone','shoes'),[seats,flag,stone,shoes])],flush=True)
    assert max(abs(v) for v in seats+flag+stone+shoes)<.00001
    # At the middle of the two capstones a 2 mm decorative reveal is not a bearing surface.
    for z in [.050,.120,5.95,5.88]:
        top=wall.ray_cast(B((1.5,4.,z)),B((0,-1,0)),.5)[0]
        joints.append(top.z-y(truss,1.50,z,3.10,1) if top else -1.)

    r={'lod':lod,'former_E3_5999_wall_heel_conflict':summary([a+.0121 for a in shoes]),'centre_cap_seam_not_load_surface':{'rays':len(joints),'below_3_59m_or_miss':sum(v<-.01 for v in joints),'remaining_hits':summary([v for v in joints if v>=-.01])},'roof_principals':summary(seats),'wall_heel_at_E3_612':summary(shoes),'floor_slab':summary(flag),'masonry':summary(stone),'underside_datum':summary(posts),'tie_low_m':round(y(truss,1.50,3.0,2.,1),5),'section':manifest}
    print('SEAT',dict(list(r.items())[:-1]),flush=True);records.append(r)
(P/'Tests'/'seat.json').write_text(json.dumps(dict(method='Positive is overlap, negative is air gap. Sole readings are height relative to Y=0. Upper assembly is lifted 12.1 mm off the earlier E3.5999 dry datum to seat steel on 3.6 m cap without a housing. The central 2 mm cap bevel/reveal is excluded; four centreline topmost-hit differences are reported separately. One 6 m span, not an 18 x 15 m roof.',levels=records),indent=2))

