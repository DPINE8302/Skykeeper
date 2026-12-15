"""Fresh glTF re-import, physical passage probes, support and vertex checks."""
from pathlib import Path
import bpy,bmesh,sys,math,struct,numpy as np,json,hashlib
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parent.parent
key=sys.argv[sys.argv.index('--')+1];assert key in ('BRG-02','BRG-06')
arch=key=='BRG-02'
dims=[9.,3.,3.]if arch else [3.,.4,3.]
def xyz(p):return (p.x,p.z,-p.y)
def neat(a):return [round(float(x),6)for x in a]
def read(suf):
    f=base/'models'/(key+suf+'.glb')
    d=f.read_bytes();assert struct.unpack_from('<4sII',d,0)==(b'glTF',2,len(d))
    info=json.loads(d[20:20+struct.unpack_from('<I',d,12)[0]])
    assert all('uri' not in a for a in info.get('images',[])+info['buffers'])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=str(f))
    assert bpy.data.objects[key].location.length<1e-6
    sc.frame_set(1)
    meshes=[o for o in sc.objects if o.type=='MESH']
    a=np.asarray([xyz(o.matrix_world@v.co) for o in meshes for v in o.data.vertices])
    hh=1.3 if arch and suf=="_Collision" else 1.5
    assert np.allclose(a.min(0),[-dims[0]/2,0,-hh],atol=1e-4) and np.allclose(a.max(0),[dims[0]/2,dims[1],hh],atol=1e-4),(suf,a.min(0),a.max(0))
    measure=dict(file=f.name,sha256=hashlib.sha256(d).hexdigest(),XYZ=neat(a.max(0)-a.min(0)),limits=[neat(a.min(0)),neat(a.max(0))],triangles=sum(len(o.data.polygons)for o in meshes))
    if suf=='_Collision':
        assert len(meshes)==1 and measure['triangles']==(100 if arch else 12) and not info.get('animations')
        return measure
    assert len(meshes)==1
    attrs=set.intersection(*[set(p['attributes'])for m in info['meshes'] for p in m['primitives']])
    assert {'POSITION','NORMAL','TANGENT','TEXCOORD_0','COLOR_0'}<=attrs
    assert len(info['materials'])==1 and len(info['images'])==3 and all(im.size[0]==2048 for im in bpy.data.images)
    assert not info.get('animations')
    uvcount=area=density=0.
    for o in meshes:
        uv=o.data.uv_layers.active.data
        for face in o.data.polygons:
            x,y,z=[uv[i].uv for i in face.loop_indices]
            uva=abs((y-x).cross(z-x))*.5
            assert face.area>1e-12 and uva>1e-12 and abs(1-face.normal.length)<1e-4,(face.area,uva,face.index)
            assert all(0<=v<=1 for w in (x,y,z)for v in w)
            density+=math.sqrt(uva/face.area)*2048*face.area;area+=face.area
    print("density",density/area,area,flush=True)
    assert abs(density/area-512)<5
    measure.update(images=3,materials=1,attributes=sorted(attrs),uv0_texels_per_m_mean=round(density/area,3),zero_area_faces=0,zero_area_uv=0,external_files=0)
    return measure
def geometry(o):
    return [v.co.copy()for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons]
def BVH(data,xform):
    return BVHTree.FromPolygons([xform@p for p in data[0]],data[1],all_triangles=True)
out={'id':key,'editor':bpy.app.version_string,'units':'RH glTF +Y up +Z toward bank, metres','purpose':'Rigid geometry reimport, not Unity, fluid simulation or placement.'}
for level,suffix in enumerate(['','_LOD1','_LOD2']):
    r=read(suffix);assert r['triangles']<=[12000,5000,1000][level]
    sc=bpy.context.scene
    if not level:r['sockets']={q.name:neat(xyz(q.matrix_world.translation))for q in sc.objects if q.name.startswith('SOCKET_')}
    obj=next(q for q in sc.objects if q.type=='MESH')
    G=BVH(geometry(obj),obj.matrix_world)
    if arch:
        # Direct umbra through the entire arch/opening, not a bounding box.
        heights=[]
        for x in np.linspace(-2.9191,2.9191,153):
            paths=[]
            for y in np.linspace(-1.266,1.266,19):
                hit=G.ray_cast((x,y,-.1),(0,0,1),3.50)[0];assert hit,(x,y)
                paths.append(float(hit.z))
            heights.append((x,min(paths),max(paths)))
        z=np.array(heights)[:,1];delta=np.array(heights)[:,2]-z
        assert z.max()>2.51 and z.min()>.66,(z.min(),z.max())
        r['intrados']=dict(probes=153*19,minimum_under_sampled_core_m=round(z.min(),6),maximum_m=round(z.max(),6),max_depth_deviation_m=round(delta.max(),6))
    else:
        vals=[]
        for x in np.linspace(-1.4983,1.4983,166):
            for y in np.linspace(-1.38,1.38,41):
                h=G.ray_cast((x,y,.80),(0,0,-1),.6)[0]
                assert h,(x,y);vals.append(h.z)
        assert min(vals)>.37,min(vals)
        r['walk_surface']=dict(probes=len(vals),lowest_m=round(min(vals),5),highest_m=round(max(vals),5))
    out[f'LOD{level}']=r
out['collider']=read('_Collision')
(base/'qa'/f'{key}.json').write_text(json.dumps(out,indent=2)+'\n')
print('AUDIT',key,[out['LOD'+str(i)]['triangles']for i in range(3)],out['LOD0'].get('intrados',out['LOD0'].get('walk_surface')))
