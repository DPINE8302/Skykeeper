"""Fresh glTF re-import, physical passage probes, support and vertex checks."""
from pathlib import Path
import bpy,bmesh,sys,math,struct,numpy as np,json,hashlib
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parent.parent
key=sys.argv[sys.argv.index('--')+1];assert key in ('AGR-09','AGR-10')
fence=key=='AGR-09'
dims=[3.,1.,.1]if fence else [2.,.6,.7]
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
    assert np.allclose(a.min(0),[-dims[0]/2,0,-dims[2]/2],atol=1e-4) and np.allclose(a.max(0),[dims[0]/2,dims[1],dims[2]/2],atol=1e-4),(suf,a.min(0),a.max(0))
    measure=dict(file=f.name,sha256=hashlib.sha256(d).hexdigest(),XYZ=neat(a.max(0)-a.min(0)),limits=[neat(a.min(0)),neat(a.max(0))],triangles=sum(len(o.data.polygons)for o in meshes))
    if suf=='_Collision':
        assert len(meshes)==1 and measure['triangles']==12 and not info.get('animations')
        return measure
    assert len(meshes)==1
    attrs=set.intersection(*[set(p['attributes'])for m in info['meshes'] for p in m['primitives']])
    assert {'POSITION','NORMAL','TANGENT','TEXCOORD_0','COLOR_0'}<=attrs
    assert len(info['materials'])==1 and len(info['images'])==3 and all(im.size[0]==1024 for im in bpy.data.images)
    assert not info.get('animations')
    uvcount=area=density=0.
    for o in meshes:
        uv=o.data.uv_layers.active.data
        for face in o.data.polygons:
            x,y,z=[uv[i].uv for i in face.loop_indices]
            uva=abs((y-x).cross(z-x))*.5
            assert face.area>1e-12 and uva>1e-12 and abs(1-face.normal.length)<1e-4
            assert all(0<=v<=1 for w in (x,y,z)for v in w)
            density+=math.sqrt(uva/face.area)*1024*face.area;area+=face.area
    print("density",density/area,area,flush=True)
    assert abs(density/area-256)<5
    measure.update(images=3,materials=1,attributes=sorted(attrs),uv0_texels_per_m_mean=round(density/area,3),zero_area_faces=0,zero_area_uv=0,external_files=0)
    return measure
def geometry(o):
    return [v.co.copy()for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons]
def BVH(data,xform):
    return BVHTree.FromPolygons([xform@p for p in data[0]],data[1],all_triangles=True)
out={'id':key,'editor':bpy.app.version_string,'units':'RH glTF +Y up +Z toward lane, metres','purpose':'Rigid geometry reimport, not Unity, fluid simulation or placement.'}
for level,suffix in enumerate(['','_LOD1','_LOD2']):
    r=read(suffix);assert r['triangles']<=[3000,1000,250][level]
    sc=bpy.context.scene
    if not level:r['sockets']={q.name:neat(xyz(q.matrix_world.translation))for q in sc.objects if q.name.startswith('SOCKET_')}
    obj=next(q for q in sc.objects if q.type=='MESH')
    G=BVH(geometry(obj),obj.matrix_world)
    # Rigid 2% grade projection in the installation coordinate system.
    from mathutils import Matrix
    m=Matrix.Rotation(-math.atan(.02),4,'Y')
    pts=[m@obj.matrix_world@v.co for v in obj.data.vertices];gaps=np.array([p.z-.02*p.x for p in pts])
    assert np.min(gaps)>-1e-5
    ground=[p for p,h in zip(pts,gaps)if abs(h)<1e-5]
    assert min(p.x for p in ground)<-.50 and max(p.x for p in ground)>.50
    r['grade02']=dict(error_at_contacts_m=round(max(abs(p.z-.02*p.x) for p in ground),8),min_signed_delta=round(float(np.min(gaps)),8),contact_points=len(ground))
    if fence:
        # Probe all horizontal rails adjacent to the fitted stile and three individual planks at each upright.
        feet=0;rails=0
        for side in (-1,1):
            for y in (-.023,0,.023):
                hit=G.ray_cast((1.4375*side,y,-.04),(0,0,1),.1)[0];assert hit and abs(hit.z)<1e-5
                feet+=1
            for x in np.linspace(.012,1.44,76):
                for z in (.17,.696+.09*x):
                    hit=G.ray_cast((x*side,-.11,z),(0,1,0),.22)[0];assert hit,(x,z)
                    rails+=1
        r.update(foot_hits=feet,rail_hits=rails)
    else:
        # 3 mm from the centre seam; every 10 mm longitudinally, including the jamb and chute.
        def invert(x,y):return .24-.08*x+.19*abs(y)
        def probe(x,y):
            exp=invert(x,y)
            hit=G.ray_cast((x,y,exp+.054),(0,0,-1),.060)[0]
            assert hit and abs(hit.z-exp)<1e-5,(x,y,hit,exp)
            return hit.z
        err=[];lo=1;trans=[]
        for y in (-.057,-.027,-.003,.003,.027,.057):
            vals=[]
            for x in np.linspace(-.921,.999,193):
                z=probe(x,y);err.append(z-invert(x,y));vals.append(z+.02*x)
            lo=min(lo,min(a-b for a,b in zip(vals,vals[1:])))
        assert lo>.00059
        for x in np.linspace(-.916,.721,83):
            for s in (-1,1):
                heights=[probe(x,y*s)for y in np.linspace(.003,.239,25)]
                trans.append(min(b-a for a,b in zip(heights,heights[1:])))
        assert min(trans)>.0018
        lines=0
        for y in np.linspace(-.056,.056,17):
            for h in np.linspace(.003,.065,7):
                p0=V((.690,y,invert(.690,y)+h));p1=V((1.007,y,invert(1.007,y)+h))
                assert G.ray_cast(p0,p1-p0,(p1-p0).length)[0] is None,(p0,p1)
                lines+=1
        banks=0
        # Test side and end containment ABOVE the passing floor and BELOW the lip.
        for side in (-1,1):
            for x in np.linspace(-.92,.721,83):
                for height in np.linspace(.003,.193,13):
                    assert G.ray_cast((x,side*.239,invert(x,.250)+height),(0,side,0),.15)[0] is not None,(x,height)
                    banks+=1
            for d in np.linspace(.071,.245,35):
                y=side*d
                for x,direction in [(-.928,-1),(.728,1)]:
                    for h in [.003,.024,.060,.102,.172,.217]:
                        z=invert(x,y)+h
                        assert G.ray_cast((x-direction*.013,y,z),(direction,0,0),.11)[0] is not None,(x,y,z)
                        banks+=1
        r['bank_hits']=banks
        # Centreline aperture height, lowest point downstream, device only. Not a hydraulic result.
        q=G.ray_cast((.762,.0001,.198),(0,0,1),.402)[0]
        assert abs(q.z-.273)<1e-5
        r.update(drain=dict(axial_bed_probes=len(err),crossfall_probes=len(trans)*25,axial_max_error_m=round(max(map(abs,err)),8),axial_fall_mm_per_10mm_plus2pct=round(lo*1e3,4),min_crossfall_step_mm=round(min(trans)*1e3,4),open_lines=lines,slot_width=.128,slot_soffit=round(q.z,4),outlet_heel_m=.16))
    out[f'LOD{level}']=r
out['collider']=read('_Collision')
(base/'qa'/f'{key}.json').write_text(json.dumps(out,indent=2)+'\n')
print('AUDIT',key,[out['LOD'+str(i)]['triangles']for i in range(3)],out['LOD0'].get('drain'))
