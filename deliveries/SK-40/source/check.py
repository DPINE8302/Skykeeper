"""Fresh glTF re-import, physical passage probes, support and vertex checks."""
from pathlib import Path
import bpy,bmesh,sys,math,struct,numpy as np,json,hashlib
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parent.parent
key=sys.argv[sys.argv.index('--')+1];assert key in ('BRG-11','BRG-12')
lip=key=='BRG-11'
dims=[3.,.4,.6]if lip else [3.,1.5,.3]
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
        assert len(meshes)==1 and measure['triangles']==(112 if lip else 12) and not info.get('animations')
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
for level,suffix in enumerate(['','_LOD1','_LOD2','_Collision']):
    r=read(suffix)
    sc=bpy.context.scene
    r['sockets']={o.name:neat(xyz(o.matrix_world.translation))for o in sc.objects if o.name.startswith("SOCKET_")}
    if level==0:assert len(r['sockets'])==7
    obj=next(q for q in sc.objects if q.type=='MESH')
    G=BVH(geometry(obj),obj.matrix_world)
    n=0
    for x in (np.hstack([np.linspace(-1.44,-.96,23),np.linspace(.96,1.44,23)])if lip else np.linspace(-1.491,1.491,85)):
        for z in (np.linspace(-.27,.125,25)if lip else np.hstack([np.linspace(-.136,-.079,9),np.linspace(.079,.136,9)])):
            p=G.ray_cast((x,-z,-.05),(0,0,1),.12)[0]
            assert p and abs(p.z)<1.e-5,(level,p,x,z);n+=1
    r['bearing_contacts']=n
    if lip:
        vals=[]
        for x in np.linspace(-.889,.889,107):
            seq=[]
            for z in np.linspace(-.2999,.2999,121):
                h=G.ray_cast((x,-z,.55),(0,0,-1),.43)[0]
                assert h,(x,z)
                seq.append(h.z)
            assert .277<seq[0]<.281 and .186<seq[-1]<.191 and .35999<=max(seq)<.36001,(x,seq[0],seq[-1],max(seq))
            vals.append(seq)
        arr=np.array(vals)
        r['lip_probe']=dict(traces=len(vals),rays=arr.size,approach=neat([arr[:,0].min(),arr[:,0].max()]),exit=neat([arr[:,-1].min(),arr[:,-1].max()]),crest=neat([arr.max(1).min(),arr.max(1).max()]),median_line=neat(arr[len(vals)//2]))
    else:
        if level<3:
            centre=[G.ray_cast((x,0.,-.03),(0,0,1),.1)[0].z for x in np.linspace(-1.499,1.499,301)]
            assert min(centre)>.012 and .0369<max(centre)<.03701
            r['underside_reveal']=dict(probes=len(centre),low_m=round(min(centre),6),high_m=round(max(centre),6))
        depth=[]
        for x in np.linspace(-1.499,1.499,131):
            for h in np.linspace(.001,1.498,107):
                p=G.ray_cast((x,-.19,h),(0,1,0),.13)[0]
                assert p and .087<abs(p.y)<.15002,(x,h,p)
                if h<.539:assert abs(p.y+.15)<1e-5
                depth.append(-p.y)
        r['lined_face']=dict(rays=len(depth),low_face=.15,min_z=round(min(depth),5),max_z=round(max(depth),5))
    out['LOD'+str(level)if level<3 else 'collider']=r
(base/'qa'/f'{key}.json').write_text(json.dumps(out,indent=2)+'\n')
print('AUDIT',key,[out['LOD'+str(i)]['triangles']for i in range(3)],out['LOD0']['bearing_contacts'])
