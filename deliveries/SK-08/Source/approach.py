"""No approved world or packaging of external files. Private SK-02 path required as first positional argument."""
import bpy,sys,hashlib,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from itertools import product
P=Path(__file__).resolve().parents[1]
old=Path(sys.argv[sys.argv.index('--')+1])
ref={};checks=[]
def load(f,pt):
    ref[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
    bpy.ops.object.select_all(action='DESELECT');bpy.ops.import_scene.gltf(filepath=str(f))
    obs=list(bpy.context.selected_objects);r=next(o for o in obs if not o.parent)
    r.location=(pt[0],-pt[2],pt[1])
    return [o for o in obs if o.type=='MESH'],r
def tree(oo):
    V=[];F=[]
    for o in oo:
        n=len(V);V.extend([o.matrix_world@v.co for v in o.data.vertices])
        F.extend([tuple(n+i for i in p.vertices) for p in o.data.polygons])
    return BVHTree.FromPolygons(V,F,all_triangles=True)
for l in range(3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    suffix='_LOD%d.glb'%l
    M=P/'Models'
    arch,_=load(old/('WAL-02'+suffix),(3.,0.,0.))
    h=bpy.data.objects['SOCKET_Hinge'].location
    leaf,_=load(old/('DOR-01'+suffix),(3.+h.x,h.z,-h.y))
    bpy.data.objects['Latch_X'].location.x-=.133
    hinge=bpy.data.objects['Hinge_Y'];hinge.rotation_mode='XYZ';hinge.rotation_euler.z=-math.radians(100.)
    visual=arch+leaf;flags=[]
    for x,angle in [(0.,142),(6.,0)]:
        unit,_=load(M/('WAL-03'+suffix),(x,0,0))
        pane,root=load(M/('WIN-01'+suffix),(x+1.5,.85,0))
        for child in root.children:
            if child.name.startswith('Pivot'):
                child.rotation_mode='XYZ';child.rotation_euler.z=math.radians(angle*(1 if child.name.startswith('Pivot_L') else -1))
        visual+=unit+pane
    for z in (-3.,0.):flags+=load(M/('FLR-01'+suffix),(3.,0,z))[0]
    bpy.context.view_layer.update()
    block=tree(visual);field=tree(flags);probes=0;depth=0.;primary=0
    F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    for xc in [4.25,4.50,4.75]:
        for i in list(range(-100,101))+list(range(100,-101,-1)):
            z=i/40
            vs=[(xc+dx,-z+dz,h) for dx,dz,h in product((-.35,.35),(-.35,.35),(0,1.83))]
            assert not block.overlap(BVHTree.FromPolygons(vs,F)),(l,xc,z)
            for dx in [-.25,.25]:
                v,_,_,_=field.ray_cast((xc+dx,-z,.35),(0,0,-1),.5)
                assert v is not None and -.0041<v.z<.0001,(l,xc,z,v)
                depth=max(-v.z,depth);probes+=1
            primary+=1
    checks.append({'lod':l,'proxy_x_height_depth':[.70,1.83,.70],'door_open_deg':100,'shutter_angles_magnitude_deg':[142,0],'lanes_x':[4.25,4.50,4.75],'Z_range_m':[-2.5,2.5],'both_directions_step_m':.025,'proxy_positions':primary,'obstacle_triangle_BVH_hits':0,'support_rays':probes,'support_missing':0,'max_grout_m':round(depth,6)})
    print('WALK',checks[-1])
(P/'Tests'/'approach.json').write_text(json.dumps({'models_read':ref,'checks':checks},indent=2))

