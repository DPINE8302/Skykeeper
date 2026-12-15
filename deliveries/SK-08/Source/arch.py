"""Measure wall and frame arch contact at each level. Positive gap = sky leak, negative = clash."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
def read(k,l):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(P/'Models'/(k+'_LOD%d.glb'%l)))
    if k=='WIN-01':bpy.data.objects[k].location=Vector((1.5,0,.85))
    bpy.context.view_layer.update()
    V=[];F=[]
    for o in bpy.data.objects:
        if o.type!='MESH' or (k=='WIN-01' and not o.name.startswith('Muntins_')):continue
        n=len(V);V.extend([o.matrix_world@v.co for v in o.data.vertices])
        F.extend([tuple(n+i for i in p.vertices) for p in o.data.polygons])
    return BVHTree.FromPolygons(V,F,all_triangles=True)
def profile(id,l):
    tree=read(id,l);v=[]
    rise=id=='WAL-03'
    for j in range(1,1500):
        r=tree.ray_cast((.75+.001*j,.058,1.85 if rise else 3.),(0,0,1 if rise else -1),1.3)[0]
        assert r is not None,(id,l,j)
        v.append(r.z)
    return v
w=[profile('WAL-03',l) for l in range(3)]
u=[profile('WIN-01',l) for l in range(3)]
rows=[]
for i in range(3):
    for j in range(3):
        delta=[a-b for a,b in zip(w[i],u[j])]
        value=max(abs(v) for v in delta)
        assert max(delta)<.00001 and min(delta)>-.002,(i,j,min(delta),max(delta))
        row={'wall_lod':i,'window_lod':j,'height_samples':1499,'min_gap_m':round(min(delta),7),'max_gap_m':round(max(delta),7),'no_gap_at_0_01_mm':max(delta)<.00001,'within_2mm_rebate':min(delta)>-.002}
        print(row);rows.append(row)
bpy.ops.wm.open_mainfile(filepath=str(P/'Source'/'SK-08-Fit.blend'),load_ui=False)
assert all(i.size[0]>0 and i.packed_file and i.has_data for i in bpy.data.images if i.type=='IMAGE')
assert all(bpy.data.objects.get(x) for x in ['WIN-01','FLR-01','WAL-03'])
for n in ['COL_L','COL_R']:
    o=bpy.data.objects[n];assert abs(o['size_xyz'][2]-.031)<1e-5 and abs(o.location.y+.0015)<1e-5,n
def allowed(k):return not k.name.startswith(('DOR-01','WAL-02','AGR-02','TRE-02','FLR2'))
assert all(allowed(o) for o in bpy.data.objects)
(P/'Tests'/'arch.json').write_text(json.dumps({'method':'Vertical rays, X .751 to 2.249 at 1mm, glTF Z -.058, positive = through-gap and negative = overbuild, vertical distance','fit_packed':True,'paired_colliders_verified':True,'checks':rows},indent=2))

