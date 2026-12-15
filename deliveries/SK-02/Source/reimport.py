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
for id,limits in [('WAL-02',[12000,5000,1000]),('DOR-01',[18000,7000,2000]),('WAL-01',[12000,5000,1000])]:
    for l in range(3):
        blank();f=P/'Models'/(id+'_LOD'+str(l)+'.glb')
        obs,ms=import_part(f);root=bpy.data.objects[id]
        assert root.parent is None and root.location.length<1e-6
        assert all('Witness' not in o.name for o in obs)
        assert all((o.scale-Vector((1,1,1))).length<1e-6 for o in obs)
        assert all(len(o.data.uv_layers)>=1 for o in ms)
        assert all(i.size[0]>0 and i.has_data and i.packed_file for i in bpy.data.images if i.type=='IMAGE')
        assert all(o.data.materials and all(m.name.startswith('MAT-') for m in o.data.materials) for o in ms)
        V,F=geometry(ms)
        assert len(F)<=limits[l]
        assert all(len(poly)==3 for poly in F)
        xyz=[y(v) for v in V]
        bounds=[[min(a),max(a)] for a in zip(*xyz)]
        item={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size,'xyz':bounds,'pivot':y(root.location),'triangles':len(F),'budget':limits[l],'renderMeshes':len(ms),'materials':sorted([m.name for m in bpy.data.materials]),'embedded_images':[i.name for i in bpy.data.images if i.type=='IMAGE'],'collider_nodes':[o.name for o in obs if o.name.startswith(('COL_','TRG_'))]}
        report['models'][f.name]=item
        if id.startswith('WAL-'):
            assert bounds==[[0,3.0],[0,3.6],[-.15,.15]],bounds
        if id=='DOR-01':
            assert bpy.data.objects['Hinge_Y'].parent==root and bpy.data.objects['Latch_X'].parent.name=='Hinge_Y'
            assert bpy.data.objects['COL_Leaf'].parent.name=='Hinge_Y'
        print('IMPORTED',f.name,len(F),bounds)
for l in range(3):
    blank();allmesh=[];cols=[]
    for id,x in [('WAL-01',-3),('WAL-02',0),('WAL-01',3)]:
        obs,ms=import_part(P/'Models'/(id+'_LOD'+str(l)+'.glb'))
        root=next(o for o in obs if not o.parent);root.location.x=x
        bpy.context.view_layer.update()
        for o in obs:
            if not o.name.startswith("COL_"):continue
            size=o['size_xyz'];ctr=y(o.matrix_world.translation)
            cols.append([round(ctr[0]-size[0]/2,6),round(ctr[0]+size[0]/2,6),round(ctr[1]-size[1]/2,6),round(ctr[1]+size[1]/2,6),round(ctr[2]-size[2]/2,6),round(ctr[2]+size[2]/2,6)])
        allmesh+=ms
    V,F=geometry(allmesh);scan=BVHTree.FromPolygons(V,F)
    count=0
    for c in (0,3):
        for dx in [-.014,-.006,-.003,-.0001,.0001,.003,.006,.014]:
            for h in range(1,360):
                for sign in (-1,1):
                    hit,n,i,d=scan.ray_cast((c+dx,1.5*sign,h*.01),(0.,-sign,0.),2.0)
                    assert hit is not None,(l,c,dx,h,sign)
                    count+=1
    assert sorted([c[:2] for c in cols if c[2]==0])==[[-3.,0.],[0.,.75],[2.25,3.],[3.,6.]]
    assert all(c[4:]==[-.15,.15] for c in cols)
    report['seamChecks'].append({'lod':l,'rays':count,'missing':0,'joints_x':[0,3],'wall_compound_bounds':cols})
    print('SEAM',l,count)
for id in ['WAL-01','WAL-02','DOR-01']:
    bpy.ops.wm.open_mainfile(filepath=str(P/'Source'/(id+'.blend')),load_ui=False)
    assert bpy.data.objects.get(id) and all(i.size[0]>0 and i.packed_file and i.has_data for i in bpy.data.images if i.type=='IMAGE')
    print('REOPEN',id)
report['editable_blends_reopened']=3
(P/'Tests'/'reimport.json').write_text(json.dumps(report,indent=2))
