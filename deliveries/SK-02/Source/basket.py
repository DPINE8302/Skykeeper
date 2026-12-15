"""Optional cross-check. Supply the peer's real AGR-02 GLB; not part of this order."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
def load(path):
    bpy.ops.object.select_all(action='DESELECT');bpy.ops.import_scene.gltf(filepath=str(path))
    items=list(bpy.context.selected_objects)
    return [o for o in items if o.type=='MESH'],[o for o in items if o.parent is None]
def geom(objects):
    vs=[];fs=[]
    for obj in objects:
        base=len(vs);vs.extend([obj.matrix_world@v.co for v in obj.data.vertices])
        fs.extend([tuple(i+base for i in face.vertices) for face in obj.data.polygons])
    return vs,fs
bpy.ops.wm.read_factory_settings(use_empty=True)
W,wr=load(P/'Models'/'WAL-02_LOD0.glb');D,dr=load(P/'Models'/'DOR-01_LOD0.glb')
dr[0].location=(.667,-.248,0)
bpy.data.objects['Latch_X'].location.x-=.133
bpy.data.objects['Hinge_Y'].rotation_mode='XYZ'
bpy.data.objects['Hinge_Y'].rotation_euler.z=-math.radians(100)
bpy.context.view_layer.update()
V,F=geom(W+D)
base=BVHTree.FromPolygons(V,F)
path=Path(sys.argv[sys.argv.index('--')+1]);T,tr=load(path)
bpy.context.view_layer.update()
v,f=geom(T)
lo=Vector([min(p[i] for p in v) for i in range(3)]);hi=Vector([max(p[i] for p in v) for i in range(3)])
D=hi-lo
assert abs(D.x-.5)<.001 and D.z<.401 and D.y<.401,D
centre=(lo+hi)*.5
sweep=[i/20 for i in range(-50,51)]
for pos in sweep+sweep[::-1]:
    move=Vector((1.5,pos,1.1))-centre
    t=BVHTree.FromPolygons([p+move for p in v],f)
    assert not t.overlap(base),pos
result={'file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'actualSizeXYZ':[D.x,D.z,D.y],'test':'Triangle BVH vs open WAL-02 and DOR-01 at 100 degrees. Centred x=1.5 at y=1.1 m, two directions, z=-2.5 to +2.5 m, step .05 m.','samples':len(sweep)*2,'triangle_overlaps':0}
print(result)
(P/'Tests'/'basket.json').write_text(json.dumps(result,indent=2))
