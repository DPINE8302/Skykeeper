"""Blender space sanity check of the procedural bench against fresh production imports."""
import json,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
from mount import BAYS,WINDOW
def bvh(objects):
    pts=[];ids=[];labels=[]
    for o in objects:
        old=len(pts);pts.extend([o.matrix_world@v.co for v in o.data.vertices])
        ids.extend([tuple(old+i for i in f.vertices) for f in o.data.polygons])
        labels.extend([o.name]*len(o.data.polygons))
    return BVHTree.FromPolygons(pts,ids),labels
def run(plants,beds,walls):
    bed,_=bvh(beds);wall,ids=bvh(walls);allT,_=bvh(plants+walls)
    contacts={}
    for ob in plants:
        grounded=[];pads=[]
        for v in ob.data.vertices:
            p=ob.matrix_world@v.co
            if abs(p.y)<1e-6:
                pt,n,idx,t=wall.ray_cast(p-Vector((0,.01,0)),Vector((0,1,0)),.04)
                assert idx is not None and ids[idx].startswith('Mortar bed')
                pads.append(abs(t-.01))
            if abs(v.co.z)<.079:
                pos,n,idx,h=bed.ray_cast(p+Vector((0,0,.21)),Vector((0,0,-1)),.74)
                if idx is not None and abs(h-.21)<.00001:grounded.append(abs(h-.21))
        assert pads and grounded
        contacts[ob.name]=dict(padRays=len(pads),baseRays=len(grounded),maxGroutError_m=max(pads),maxBedError_m=max(grounded))
    apertures=[]
    for lod,origin,angle in BAYS:
        for kind,u,z,w,h in [('Entry',0,0,1.5,2.4),('Left',-WINDOW,1,1.2,1.2),('Right',WINDOW,1,1.2,1.2)]:
            rays=0
            for i in range(13):
                for j in range(13):
                    x=origin+u+(i-6)*(w-.01)/12
                    y=z+.005+(h-.01)*j/12
                    hit=allT.ray_cast(Vector((x,-2.,y)),Vector((0,1,0)),3.)[2]
                    assert hit is None,(kind,x,y)
                    rays+=1
            apertures.append(dict(LOD=lod,opening=kind,width=w,height=h,clearRays=rays))
    out=dict(contact=contacts,apertures=apertures,method='Blender world-space BVH, whole triangles, static, masks counted opaque. 13 x 13 opening rays trimmed 5 mm per side. Ground and rear contact by ray distance. Non-Unity.')
    Path('Tests/contacts.json').write_text(json.dumps(out,indent=2))
    print('Ground rays',sum(k['baseRays'] for k in contacts.values()),'mortar rays',sum(k['padRays'] for k in contacts.values()),'open',sum(k['clearRays'] for k in apertures))

