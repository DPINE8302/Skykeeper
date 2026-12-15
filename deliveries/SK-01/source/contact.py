"""Check original SHP hull and Kai's B5 segment without modifying either source."""
import bpy,sys,os,json,hashlib
from mathutils.bvhtree import BVHTree as BVH
from pathlib import Path
import numpy as np
pier=Path(sys.argv[sys.argv.index('--')+1]).resolve()
base=Path(__file__).resolve().parents[1];os.chdir(base)
result={'hashes':{},'basis':'pier local X,Y,Z -> ship 3.75-Z, Y, .90+X. Waterline 0.00; level berth +.70.'}
def capture(path,quay=False):
    result['hashes'][path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    vs=[];fs=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        if quay and ('Surface1' in o.name or 'Surface2' in o.name):continue
        ix=len(vs)
        for v in o.data.vertices:
            x,b,y=o.matrix_world@v.co
            vs.append((3.75+b,y,.90+x) if quay else (x,y,-b))
        fs.extend([[ix+k for k in p.vertices] for p in o.data.polygons])
    return BVH.FromPolygons(vs,fs,all_triangles=True)
ship=capture(base/'exports/SK-01_LOD0.glb')
rail=capture(pier/'QUA-03.glb',True)
# Inside the outer shoe and the fender respectively: nearest outward and inward faces.
result['contacts']=[]
for z in [.23,.50,.90,1.35,1.55]:
    x=ship.ray_cast((2.1,.53,z),(-1,0,0))[0].x
    y=rail.ray_cast((1.96,.53,z),(1,0,0))[0].x
    result['contacts'].append(dict(z=z,hull=x,fender=y,offset=y-x))
rays=[capture(base/'exports/SK-01_Collision.glb'),capture(pier/'QUA-01_Collision.glb',True),capture(pier/'QUA-03_Collision.glb',True)]
bad=[]; n=0
for x in np.linspace(1.62,3.26,83):
    for z in np.linspace(.40,1.40,51):
        n+=1
        hits=[t.ray_cast((x,2.7,z),(0,-1,0))[0] for t in rays]
        floor=max((p.y for p in hits if p is not None),default=-9.0)
        if abs(floor-.70)>.003:bad.append((x,z,floor))
result.update(total=n,unexpected=len(bad),examples=bad[:3],test='0.02m step, Y 2.70 downward; top collider ±3mm')
print(json.dumps(result))
with open('qa/B5-contact.json','w') as f:json.dump(result,f,indent=2)
assert not bad and max(abs(c['offset']) for c in result['contacts'])<1e-5

