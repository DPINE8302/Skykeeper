"""Independent import: Blender 4.3, native geometry + binary accessors, no scene state."""
import bpy, pathlib, json, sys, math, struct
from mathutils import Vector as V
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parent.parent
K=sys.argv[sys.argv.index('--')+1]
DIM={"QUA-05":(5.,7.,4.),"QUA-10":(1.,8.,1.)}
def xyz(p):return np.array([p[0],p[2],-p[1]])
def rnd(p):return [round(float(v),5)for v in p]
def corners(o):return np.array([xyz(o.matrix_world@v.co)for v in o.data.vertices])
def limits(o):
    a=corners(o)
    return a.min(axis=0),a.max(axis=0)
proof={'id':K,'Blender':bpy.app.version_string,'units':'metre, Y up','environment':'Cloud / clean Blender import (not Unity)'}
from hashlib import sha256
from mathutils.bvhtree import BVHTree
crane=K=='QUA-05'
def read(suffix,lod=None):
    f=ROOT/'models'/f'{K}{suffix}.glb'
    b=f.read_bytes()
    assert struct.unpack_from('<4sII',b,0)==(b'glTF',2,len(b))
    l=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+l])
    assert all('uri' not in v for v in d.get('images',[])+d.get('buffers',[]))
    assert 'extensionsRequired' not in d
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=str(f));sc.frame_set(1)
    assert (bpy.data.objects[K].location.length<1e-5 and all(abs(a-1)<1e-5 for a in bpy.data.objects[K].scale))
    meshes=[o for o in sc.objects if o.type=='MESH']
    assert all(abs(o.scale[i]-1)<1e-4 for o in meshes for i in range(3))
    lo=np.min([limits(o)[0] for o in meshes],axis=0);hi=np.max([limits(o)[1] for o in meshes],axis=0)
    tri=sum(len(o.data.polygons)for o in meshes)
    meta=dict(file=f.name,sha256=sha256(b).hexdigest(),triangles=tri,bounds=[rnd(lo),rnd(hi)],XYZ=rnd(hi-lo))
    print('SIZES',suffix,tri,lo,hi,hi-lo,flush=True)
    if suffix=='_Collision':
        assert len(meshes)==2 and all(o.name.startswith('UCX_') and len(o.data.polygons)==12 for o in meshes) and not d.get('animations')
        meta['boxes']={o.name:[rnd(q)for q in limits(o)]for o in meshes}
        return meta
    attrs=set.intersection(*[set(p['attributes'].keys())for m in d['meshes'] for p in m['primitives']])
    assert {'POSITION','NORMAL','TANGENT','TEXCOORD_0','COLOR_0'}<=attrs
    assert len(d['images'])==4 and all(im.size[0]>0 for im in bpy.data.images)
    assert len(meshes)==int(crane)+1 and np.allclose(hi-lo,DIM[K],rtol=0,atol=.0001),[len(meshes),lo,hi,hi-lo]
    assert abs(lo[1]-.70)<.00001
    assert tri<=[12000,5000,1000][lod]
    densities=[];area=[]
    for o in meshes:
        uv=o.data.uv_layers.active.data
        for p in o.data.polygons:
            assert abs(p.normal.length-1)<1e-4 and p.area>1e-11
            a,b,c=[uv[i].uv for i in p.loop_indices]
            uva=abs((b-a).cross(c-a))*.5;assert uva>1.e-12,(o.name,p.index,uva)
            mat=o.data.materials[p.material_index].name
            if mat.startswith('MAT-05'):
                px=1024 if mat.endswith('Long') else 512
                densities.append((uva/p.area)**.5*px);area.append(p.area)
    density=sum(a*v for a,v in zip(area,densities))/sum(area)
    assert abs(density-512)<22,density
    meta.update(texels_per_m_wood_area_mean=round(density,2),degenerate_faces=0,degenerate_uv_triangles=0,images=4,external_files=0,attributes=sorted(attrs),
                sockets={e.name:rnd(xyz(e.matrix_world.translation))for e in sc.objects if e.name.startswith('SOCKET_')},
                materials=[k['name']for k in d['materials']])
    support=next(o for o in meshes if o.name.startswith('Support_'))
    tree=BVHTree.FromPolygons([support.matrix_world@v.co for v in support.data.vertices],[list(q.vertices)for q in support.data.polygons],all_triangles=True)
    probes=0
    for x in np.linspace(-2.415 if crane else -.45,2.415 if crane else .45,65):
        for z in (np.hstack([np.linspace(-1.363,-1.,9),np.linspace(1.,1.363,9)])if crane else np.linspace(-.453,.453,23)):
            p=tree.ray_cast((x,-z,.66),(0,0,1),.10)[0];assert p is not None and abs(p.z-.7)<1.e-5,(x,z,p);probes+=1
    meta['bearing_samples']=probes
    if crane:
        assert len(d['animations'])==1
        eye=bpy.data.objects['SOCKET_LOAD_'+str(lod)];trace=[]
        for frame,yaw in [(1,0),(49,-26),(97,0),(145,26),(193,0)]:
            sc.frame_set(frame);u=xyz(eye.matrix_world.translation);trace.append(dict(frame=frame,XYZ=rnd(u)))
            a=math.radians(yaw)
            assert np.linalg.norm(u-np.array([2.406*math.sin(a),3.983,2.406*math.cos(a)]))<.0001,(frame,yaw,u)
        meta['slew']=trace;sc.frame_set(1)
    else:assert not d.get('animations')
    return meta
for i,s in enumerate(['','_LOD1','_LOD2','_Collision']):
    proof['LOD'+str(i)if i<3 else 'collider']=read(s,i)
(ROOT/'qa'/(K+'.json')).write_text(json.dumps(proof,indent=2)+'\n')
print('AUDIT',K,[proof['LOD'+str(i)]['triangles']for i in range(3)])
