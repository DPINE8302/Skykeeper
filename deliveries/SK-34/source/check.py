"""Fresh glTF re-import, physical passage probes, support and vertex checks."""
from pathlib import Path
import bpy,bmesh,sys,math,struct,numpy as np,json,hashlib
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parent.parent
key=sys.argv[sys.argv.index('--')+1];assert key in ('BRG-04','BRG-07')
flume=key=='BRG-04'
dims=[3.,1.,2.]if flume else [3.,.4,.5]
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
    hh=dims[2]*.5
    assert np.allclose(a.min(0),[-dims[0]/2,0,-hh],atol=1e-4) and np.allclose(a.max(0),[dims[0]/2,dims[1],hh],atol=1e-4),(suf,a.min(0),a.max(0))
    measure=dict(file=f.name,sha256=hashlib.sha256(d).hexdigest(),XYZ=neat(a.max(0)-a.min(0)),limits=[neat(a.min(0)),neat(a.max(0))],triangles=sum(len(o.data.polygons)for o in meshes))
    if suf=='_Collision':
        assert len(meshes)==1 and measure['triangles']==(36 if flume else 12) and not info.get('animations')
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
out={'id':key,'editor':bpy.app.version_string,'units':'RH glTF +Y up +Z toward terminal, metres','purpose':'Rigid geometry reimport, not Unity, fluid simulation or placement.'}
for level,suffix in enumerate(['','_LOD1','_LOD2']):
    r=read(suffix);assert r['triangles']<=[12000,5000,1000][level]
    sc=bpy.context.scene
    if not level:r['sockets']={q.name:neat(xyz(q.matrix_world.translation))for q in sc.objects if q.name.startswith('SOCKET_')}
    obj=next(q for q in sc.objects if q.type=='MESH')
    G=BVH(geometry(obj),obj.matrix_world)
    rows=[];d=.9999 if flume else .2499
    for x in np.linspace(-.895,.895,61):
        for y in np.linspace(-d,d,61):
            h=G.ray_cast((x,y,1.2),(0,0,-1),1.)[0]
            assert h and h.z>.3975 and h.z<.40001,(x,y,h)
            rows.append(h.z)
    r['invert']=dict(vertical_rays=len(rows),min_y=round(min(rows),6),max_y=round(max(rows),6))
    n=0
    for sign in (-1,1):
        for x in np.linspace(1.02,1.425,19):
            for y in np.linspace(-d+.025,d-.025,21):
                h=G.ray_cast((x*sign,y,-.05),(0,0,1),.12)[0]
                assert h and abs(h.z)<1e-5,(x,y,h);n+=1
    r['bearing_contacts']=n
    if flume:
        n=0
        for side in (-1,1):
            for y in np.linspace(-.993,.993,61):
                for h in np.linspace(.419,.979,45):
                    q=G.ray_cast((0,y,h),(side,0,0),1.6)[0]
                    assert q and .924<abs(q.x)<1.126,(y,h,q);n+=1
        r['bank_stops']=n
    out[f'LOD{level}']=r
out['collider']=read('_Collision')
(base/'qa'/f'{key}.json').write_text(json.dumps(out,indent=2)+'\n')
print('AUDIT',key,[out['LOD'+str(i)]['triangles']for i in range(3)],out['LOD0']['invert'])
