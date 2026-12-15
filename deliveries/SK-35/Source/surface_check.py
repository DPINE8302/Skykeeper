"""Fresh Blender BVH raycast against the same two bank meshes used in the render.
Run from the delivery root: blender -b -P Source/surface_check.py -- .
"""
import sys,json,bpy,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path.cwd()/'Source'))
from field import sc,ANGLE,BREAK
from bank import placements
banks=[o for o in sc.objects if o.type=='MESH' and any(m and m.name=='Guide • bank' for m in o.data.materials)]
assert len(banks)==2
trees={}
for o in banks:
    data=o.data
    trees[o.location.x>0]=BVHTree.FromPolygons([o.matrix_world@v.co for v in data.vertices],[tuple(p.vertices) for p in data.polygons])
out={}
for o in sc.objects:
    if not o.name.startswith('TRE-'):continue
    v0=Vector(o.matrix_world.translation)
    key=o.name.split('.')[0]
    m=o.data
    R=trees[v0.x>0]
    indices=set(o['contactRows'])
    assert len(indices)>=4
    assert all(m.uv_layers[1].data[i].uv.x==0 for i,p in enumerate(m.loops) if p.vertex_index in indices)
    peak=0
    for p in [v0]+[o.matrix_world@m.vertices[i].co for i in indices]:
        q,n,j,d=R.ray_cast(p+Vector((0,0,.125)),Vector((0,0,-1)),.25)
        assert j is not None,(o.name,v0,p)
        peak=max(peak,abs(.125-d))
    assert peak<.00001,(o.name,peak)
    r=out.setdefault(key,dict(placements=0,rootAndContactRays=0,maximumHeightError_m=0))
    r['placements']+=1;r['rootAndContactRays']+=1+len(indices)
    r['maximumHeightError_m']=max(r['maximumHeightError_m'],round(peak,9))
assert sum(i['placements'] for i in out.values())==len(list(placements()))
Path('Tests/raycasts.json').write_text(json.dumps(out,indent=2))
print('CONTACT',out)
# Conservative directional-light aperture: count every triangle as opaque, even cutouts.
mesh=[]
for o in sc.objects:
    if not o.name.startswith('TRE-'):continue
    m=o.data;mesh.append(BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]))
assert len(mesh)==12
rows=[]
for key,u in [('vertical',(0,0,1)),('warm key',(-3,-4,5)),('rim',(2,3,3)),('grazing',(4,.6,2))]:
    for z in (.05,1.62):
        count=0;total=0
        for i in range(73):
            y=i*.50-18
            for x in (-.72,0,.72):
                total+=1
                count+=int(any(b.ray_cast(Vector((x,y,z)),Vector(u).normalized(),56)[2] is not None for b in mesh))
        assert key!='vertical' or count==0
        rows.append(dict(label=key,dir=u,height_m=z,tests=total,occluded=count,clear=total-count))
print('GAPS',rows)
Path('Tests/aperture.json').write_text(json.dumps(dict(frame='Blender XYZ',scope='rest geometry; all triangles opaque including cutouts, no indirect lighting; not engine shadows or daylight simulation',rows=rows),indent=2))
