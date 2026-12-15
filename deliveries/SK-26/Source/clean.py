"""Blender fresh-read audit; export one temporary axis witness, delete it immediately."""
from pathlib import Path
import bpy,math,sys,json,hashlib,tempfile
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
def blank():bpy.ops.wm.read_factory_settings(use_empty=True)
def import_part(file):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(file))
    objects=list(bpy.context.selected_objects)
    return objects,[o for o in objects if o.type=='MESH']
def y(v):return [round(v.x,6),round(v.z,6),round(-v.y,6)]
def geometry(oo):
    V=[];F=[]
    for o in oo:
        n=len(V);V.extend([o.matrix_world@v.co for v in o.data.vertices])
        F.extend([tuple(n+i for i in p.vertices) for p in o.data.polygons])
    return V,F
blank()
with tempfile.TemporaryDirectory() as td:
    file=Path(td)/'axis.glb'
    bpy.ops.mesh.primitive_cube_add(size=.1,location=(.271,-.653,1.129));o=bpy.context.object;o.name='Witness_xyz'
    bpy.ops.export_scene.gltf(filepath=str(file),export_yup=True,export_format='GLB')
    blank();obs,ms=import_part(file)
    assert y(ms[0].matrix_world.translation)==[.271,1.129,.653]
report={'app':bpy.app.version_string,'axis_witness_xyz':[.271,1.129,.653],'axis_witness_roundtrip':True,'models':{},'seamChecks':[]}
R=math.hypot(2.888,1.35);H=R-.0005*R/2.888
parts={'TRM-02':[[0,3],[-.065,.235],[-.300,.15]],'TRS-02':[[-.1,.1],[-.28,0],[H-3.6,H]]}
limits=[12000,5000,1000]
for id,expect in parts.items():
    for l in range(3):
        blank();f=P/'Models'/(id+'_LOD'+str(l)+'.glb')
        obs,ms=import_part(f);root=bpy.data.objects[id]
        assert root.parent is None and root.location.length<1e-6
        assert all('Witness' not in o.name for o in obs)
        assert all((o.scale-Vector((1,1,1))).length<1e-6 for o in obs)
        assert all(len(o.data.uv_layers)>=1 for o in ms)
        assert all(i.size[0]>0 and i.has_data and i.packed_file for i in bpy.data.images if i.type=='IMAGE')
        assert all(o.data.materials and all(m.name.startswith('MAT-') for m in o.data.materials) for o in ms)
        if id=='TRS-02':
            stock=bpy.data.objects['Grain_X']
            assert stock.parent==root and all(o.parent==stock for o in ms)
            assert (stock.matrix_world.to_3x3()@Vector((1,0,0))-Vector((0,-1,0))).length<1e-5
        V,F=geometry(ms)
        assert len(F)<=limits[l]
        assert all(len(poly)==3 for poly in F)
        xyz=[y(v) for v in V]
        bounds=[[min(a),max(a)] for a in zip(*xyz)]
        item={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size,'xyz':bounds,'pivot':y(root.location),'triangles':len(F),'budget':limits[l],'renderMeshes':len(ms),'materials':sorted([m.name for m in bpy.data.materials]),'embedded_images':[i.name for i in bpy.data.images if i.type=='IMAGE'],'collider_nodes':[o.name for o in obs if o.name.startswith(('COL_','TRG_'))]}
        report['models'][f.name]=item
        for c in obs:
            if not c.name.startswith('COL_'):continue
            assert c['role']=='static' and (c.parent==root or c.parent.name=='OPT_BlindSlots')
            if c['shape']=='box':assert len(c['size_xyz'])==3
            else:assert c['shape']=='convex' and len(c['xyz'])>=24
        assert len(item['collider_nodes'])==(9 if id=='TRM-02' else 2)
        assert all(abs(x-y)<.00001 for A,C in zip(bounds,expect) for x,y in zip(A,C)),(id,bounds)
        print('IMPORTED',f.name,len(F),bounds)
for id in parts:
    bpy.ops.wm.open_mainfile(filepath=str(P/'Source'/(id+'.blend')),load_ui=False)
    assert bpy.data.objects.get(id) and all(i.size[0]>0 and i.packed_file and i.has_data for i in bpy.data.images if i.type=='IMAGE')
    print('REOPEN',id)
report['editable_blends_reopened']=2
report.pop('seamChecks')
(P/'Tests'/'reimport.json').write_text(json.dumps(report,indent=2))

