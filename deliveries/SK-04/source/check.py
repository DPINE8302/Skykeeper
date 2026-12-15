"""Independent import: Blender 4.3, native geometry + binary accessors, no scene state."""
import bpy, pathlib, json, sys, math, struct
from mathutils import Vector as V
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parent.parent
K=sys.argv[sys.argv.index('--')+1]
DIM={'QUA-01':(3,.30,3),'QUA-02':(1.5,4,1.5),'QUA-03':(3,.25,.25)}
def xyz(p):return np.array([p[0],p[2],-p[1]])
def rnd(p):return [round(float(v),5)for v in p]
def corners(o):return np.array([xyz(o.matrix_world@v.co)for v in o.data.vertices])
def limits(o):
    a=corners(o)
    return a.min(axis=0),a.max(axis=0)
proof={'id':K,'Blender':bpy.app.version_string,'units':'metre, Y up','environment':'Cloud / clean Blender import (not Unity)'}
def read(suffix,lod=None):
    f=ROOT/'models'/f'{K}{suffix}.glb'
    b=f.read_bytes()
    assert struct.unpack_from('<4sII',b,0)==(b'glTF',2,len(b))
    l=struct.unpack_from('<I',b,12)[0]
    d=json.loads(b[20:20+l])
    assert all('uri' not in v for v in d.get('images',[])+d.get('buffers',[]))
    assert 'extensionsRequired' not in d
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(f))
    assert (bpy.data.objects[K].location.length<1e-5 and all(abs(a-1)<1e-5 for a in bpy.data.objects[K].scale))
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert all(abs(o.scale[i]-1)<1e-4 for o in meshes for i in range(3))
    lo=np.min([limits(o)[0] for o in meshes],axis=0);hi=np.max([limits(o)[1] for o in meshes],axis=0)
    if suffix=='_Collision':
        return {o.name: [rnd(q)for q in limits(o)] for o in meshes}
    attrs=set.intersection(*[set(p['attributes'].keys())for m in d['meshes'] for p in m['primitives']])
    assert {'POSITION','NORMAL','TANGENT','TEXCOORD_0','COLOR_0'}<=attrs
    assert len(d['images'])==4 and all(im.size[0]>0 for im in bpy.data.images)
    assert len(meshes)==1 and np.allclose(hi-lo,DIM[K],rtol=0,atol=.0001),[len(meshes),lo,hi,hi-lo]
    o=meshes[0]
    tri=len(o.data.polygons);assert tri<=[12000,5000,1000][lod]
    assert all(p.area>1e-11 for p in o.data.polygons)
    uv=o.data.uv_layers.active.data
    densities=[];area=[]
    for p in o.data.polygons:
        assert abs(p.normal.length-1)<1e-4
        a,b,c=[uv[i].uv for i in p.loop_indices]
        uva=abs((b-a).cross(c-a))*.5
        assert uva>1e-12,(p.index,uva)
        px=1024 if o.data.materials[p.material_index].name.endswith('Long') else 512
        densities.append((uva/p.area)**.5*px);area.append(p.area)
    density=sum(a*v for a,v in zip(area,densities))/sum(area)
    assert abs(density-512)<22
    res=dict(triangles=tri,bounds=[rnd(lo),rnd(hi)],XYZ=rnd(hi-lo),texels_per_m_area_mean=round(density,2),
        degenerate_faces=0,degenerate_uv_triangles=0,images=4,external_files=0,attributes=sorted(attrs))
    if not lod:
        res['sockets']={e.name:rnd(xyz(e.matrix_world.translation))for e in bpy.context.scene.objects if e.name.startswith('SOCKET_')}
        for e in d['nodes']:
            if e['name'].startswith('SOCKET_'):
                assert np.allclose(e.get('translation',[0]*3),res['sockets'][e['name']])
    return res
for lod,suf in enumerate(['','_LOD1','_LOD2']):proof[f'LOD{lod}']=read(suf,lod)
proof['boxes']=boxes=read('_Collision')
if K=='QUA-01':
    slots=proof['LOD0']['sockets']
    assert slots['SOCKET_RUB']==[0,.53,1.5] and slots['SOCKET_JOIN_R']==[1.5,.7,0]
    a,b=boxes['UCX_QUA-01_Tread']
    spans=[[i+a[0],i+b[0]] for i in [-3,0,3]]
    assert spans==[[-4.5,-1.5],[-1.5,1.5],[1.5,4.5]]
    assert all(bb[1]<=b[1] for aa,bb in boxes.values())
    n=0
    for z in [-1.49,-1.,-.5,0,.5,1.,1.49]:
        for x in np.linspace(-4.5,4.5,901):
            assert any(i<=x<=j and a[2]<=z<=b[2] for i,j in spans);n+=1
    proof['snap']={'coverage_tests':n,'walk_spans':spans,'collider_top':b[1],'step':0,'gap':0,'lake':364.0,'walk_world':364+b[1]}
print('AUDIT',json.dumps(proof))
(ROOT/'qa'/f'{K}.json').write_text(json.dumps(proof,indent=2)+'\n')
