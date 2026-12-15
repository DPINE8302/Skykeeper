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
from mathutils import Matrix
report['shutterChecks']=[]
for id,limits in [('WAL-03',[12000,5000,1000]),('WIN-01',[12000,5000,1000]),('FLR-01',[12000,5000,1000])]:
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
        if id=='WIN-01':
            assert bounds==[[-.75,.75],[0,1.8],[-.166,-.026]],bounds
            for side in 'LR':
                assert bpy.data.objects['Pivot_'+side].parent==root
                assert bpy.data.objects['COL_'+side].parent.name=='Pivot_'+side
        if id=='FLR-01':
            assert bounds==[[0,3],[-.18,0],[0,3]],bounds
        print('IMPORTED',f.name,len(F),bounds)
def tree(meshes):return BVHTree.FromPolygons(*geometry(meshes),all_triangles=True)
def mesh(id,l):return import_part(P/'Models'/(id+'_LOD'+str(l)+'.glb'))
for l in range(3):
    blank()
    _,wall=mesh('WAL-03',l)
    obs,unit=mesh('WIN-01',l)
    socket=bpy.data.objects['SOCKET_Window']
    bpy.data.objects['WIN-01'].location=socket.location
    bpy.context.view_layer.update()
    assert y(socket.location)==[1.50,.85,.0]
    t=tree(wall)
    pane=[o for o in unit if o.name.startswith('Pane_')]
    glazed=tree(pane)
    front=min(y(v)[2] for v in geometry(pane)[0])
    outer=min(y(v)[2] for v in geometry(wall)[0])
    assert round(front-outer,6)==.12
    frames=tree([o for o in unit if o.name.startswith('Muntins_')])
    sets=[geometry([o for o in unit if o.parent.name=='Pivot_'+s]) for s in 'LR']
    assert all(V and F for V,F in sets)
    pivots=[bpy.data.objects['Pivot_'+s].matrix_world.translation.copy() for s in 'LR']
    print('AXES',list(map(y,pivots)),flush=True)
    assert list(map(y,pivots))==[[.786,.85,-.144],[2.214,.85,-.144]]
    projection=0.;clear=1.;lo=10.;hi=-10.
    for step in range(143):
        pair=[]
        for (V,F),h,d in zip(sets,pivots,[1,-1]):
            mat=Matrix.Rotation(math.radians(step*d),3,"Z")
            v=[h+mat@(p-h) for p in V]
            bt=BVHTree.FromPolygons(v,F,all_triangles=True)
            assert not bt.overlap(t),('jamb',l,d,step)
            assert not bt.overlap(glazed),('glass',l,d,step)
            assert not bt.overlap(frames),('muntins',l,d,step)
            projection=max(projection,max(p.y for p in v)-.15)
            clear=min(clear,min(p.y for p in v)-.03)
            lo=min(lo,min(p.x for p in v));hi=max(hi,max(p.x for p in v))
            pair.append(bt)
        assert not pair[0].overlap(pair[1]),('pair',l,step)
    assert lo>0 and hi<3
    q={'lod':l,'front_pane_z':front,'front_stone_z':outer,'recess_m':round(front-outer,5),'pivots_xyz':list(map(y,pivots)),'degrees_L_R':[142,-142],'samples_inclusive':143,'sample_spacing_deg':1,'moving_pair_vs_wall_glass_muntins_each_other_BVH_hits':0,'fixed_knuckle_contacts_tested':False,'max_projection_beyond_stone_m':round(projection,6),'min_glass_separation_m':round(clear,6),'dynamic_xz_x_range':[round(lo,6),round(hi,6)]}
    report['shutterChecks'].append(q)
    print('SHUTTER',q,flush=True)
    blank()
    tiles=[];cols=[]
    for x in [0,3]:
        for z in [0,3]:
            obs,unit=mesh('FLR-01',l)
            root=next(o for o in obs if not o.parent);root.location=Vector((x,-z,0))
            bpy.context.view_layer.update()
            tiles.extend(unit)
            col=next(o for o in obs if o.name.startswith('COL_Courtyard'))
            size=list(col['size_xyz']);ctr=y(col.matrix_world.translation)
            b=[[round(c-s/2,6),round(c+s/2,6)] for c,s in zip(ctr,size)]
            assert b==[[x,x+3],[-.18,0],[z,z+3]],b
            cols.append(b)
    fld=tree(tiles);count=0;depth=0.
    for u in range(1,600):
        for d in [-.011,-.005,-.0025,-.0001,.0001,.0025,.005,.011]:
            for x,z in [(3+d,u*.01),(u*.01,3+d)]:
                hit,normal,i,distance=fld.ray_cast((x,-z,.5),(0.,0.,-1.),1.)
                assert hit is not None,(l,x,z)
                assert abs(hit.z)<.0041,(l,x,z,hit.z)
                depth=max(depth,-hit.z);count+=1
    q={'lod':l,'2x2_grid_xz':cols,'seam_rays_XZ':count,'collision_gap_m':0,'collision_step_m':0,'visual_grout_depth_max_m':round(depth,6),'missing':0}
    report['seamChecks'].append(q)
    print('SEAM',q,flush=True)
for id in ['WAL-03','WIN-01','FLR-01']:
    bpy.ops.wm.open_mainfile(filepath=str(P/'Source'/(id+'.blend')),load_ui=False)
    assert bpy.data.objects.get(id) and all(i.size[0]>0 and i.packed_file and i.has_data for i in bpy.data.images if i.type=='IMAGE')
    print('REOPEN',id)
report['editable_blends_reopened']=3
(P/'Tests'/'reimport.json').write_text(json.dumps(report,indent=2))

