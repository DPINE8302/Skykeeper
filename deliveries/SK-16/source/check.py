"""Fresh glTF re-import, physical passage probes, actuator and vertex checks."""
from pathlib import Path
import bpy,bmesh,sys,math,struct,numpy as np,json,hashlib
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parent.parent
key='AGR-12'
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
    assert np.allclose(a.min(0),[-1,0,-.225],atol=1e-4) and np.allclose(a.max(0),[1,1.6,.225],atol=1e-4),(suf,a.min(0),a.max(0))
    measure=dict(file=f.name,sha256=hashlib.sha256(d).hexdigest(),XYZ=neat(a.max(0)-a.min(0)),limits=[neat(a.min(0)),neat(a.max(0))],triangles=sum(len(o.data.polygons)for o in meshes))
    if suf=='_Collision':
        assert len(meshes)==1 and measure['triangles']==12 and not info.get('animations')
        return measure
    assert len(meshes)==3
    attrs=set.intersection(*[set(p['attributes'])for m in info['meshes'] for p in m['primitives']])
    assert {'POSITION','NORMAL','TANGENT','TEXCOORD_0','COLOR_0'}<=attrs
    assert len(info['materials'])==1 and len(info['images'])==3 and all(im.size[0]==1024 for im in bpy.data.images)
    assert len(info['animations'])==1 and len(info['animations'][0]['channels'])==2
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
def expected(f):
    if f<=25:return 0.
    if f<=121:return (f-25)/96.
    if f<=145:return 1.
    return (241-f)/96.
out={'id':key,'editor':bpy.app.version_string,'units':'right handed glTF +Y up, +Z outflow, metres, settings at 24 fps','purpose':'Original game prop only. Geometry and pose checks, not a fluid simulation or native integration.'}
for level,suffix in enumerate(['','_LOD1','_LOD2']):
    r=read(suffix);assert r['triangles']<=[3000,1000,250][level]
    sc=bpy.context.scene
    fixed,leaf,ax=[bpy.data.objects[f'{k}_{level}']for k in ['Fixed','Shutter','Drive']]
    oF,oL,oA=[o.children[0]for o in [fixed,leaf,ax]]
    mf,ml,ma=map(geometry,[oF,oL,oA])
    static=BVH(mf,oF.matrix_world)
    points=[];flow_probes=flow_misses=0;max_lift_error=max_drive_error=0;clashes=[]
    last=turn=0;bounds=[]
    if not level:r['sockets']={q.name:neat(xyz(q.matrix_world.translation))for q in sc.objects if q.name.startswith('SOCKET_')}
    for f in range(1,242):
        sc.frame_set(f)
        actual=leaf.matrix_world.translation.z-.112
        theta=(ax.matrix_world.to_quaternion()@V((1,0,0)))
        now=math.atan2(theta.y,theta.x)
        turn+=math.remainder(now-last,math.tau);last=now
        err=abs(actual-.5*expected(f));e2=abs(turn+10*math.tau*expected(f))
        max_lift_error=max(max_lift_error,err);max_drive_error=max(max_drive_error,e2)
        if err>.00001 or e2>.0001:raise ValueError((level,f,actual,turn,expected(f)))
        moving=BVH(ml,oL.matrix_world);rotating=BVH(ma,oA.matrix_world)
        for label,x,y in [('shutter × fixed',moving,static),('wheel × fixed',rotating,static),('wheel × shutter',rotating,moving)]:
            count=len(x.overlap(y))
            if count:
                # Only exact seat tangency is permitted when fully closed.
                if expected(f)==0 and label=='shutter × fixed':
                    for i,j in x.overlap(y):
                        lower=min((oL.matrix_world@ml[0][k]).z for k in ml[1][i])
                        upper=max((oF.matrix_world@mf[0][k]).z for k in mf[1][j])
                        if abs(lower-.112)<1e-5 and abs(upper-.112)<1e-5:continue
                        clashes.append((f,label,i,j,lower,upper))
                else:clashes.append((f,label,count))
        if f in (1,25,37,49,61,73,85,97,109,121,145,157,169,181,193,205,217,229,241):
            flow_open=0
            for col in range(21):
                x=-.49+col*.049
                for vert in range(40):
                    h=.112+(vert+.5)*.0125
                    org=V((x,.30,h));direction=V((0,-1,0))
                    is_open=not any(t.ray_cast(org,direction,.6)[0]is not None for t in [static,moving,rotating])
                    flow_probes+=1;flow_open+=is_open
                    flow_misses+=is_open!=(h<.112+.5*expected(f))
            points.append({'frame':f,'time_s':round((f-1)/24,3),'rise_m':round(actual,5),'wheel_turns':round(turn/math.tau,6),'pass_rays':flow_open,'total_rays':840,'aperture_m2':round(1.*actual,4)})
    print('TRAVEL',level,max_lift_error,max_drive_error,'overlaps',len(clashes),clashes[:4],'flow errors',flow_misses,flush=True)
    assert not clashes and not flow_misses
    r.update(frames=241,wheel_lift_max_error_rad_m=[max_drive_error,max_lift_error],interference_excluding_seat=0,flow_rays=flow_probes,wrong_flow_rays=flow_misses,samples=points)
    out['LOD'+str(level)]=r
out['collision']=read('_Collision')
# The gate remains a physical blocker, not a crawl-through. Test the operator
# beside a walkway, not in the moving water. Actual remapped collider bounds.
bounds=out['collision']['limits'];zone=out['LOD0']['sockets']['SOCKET_USE']

radius=.30;path_x=-1.72
seps=[math.hypot(max(abs(path_x)-1,0),max(abs(z)-bounds[1][2],0))-radius for z in np.linspace(-2,2,401)]
edge=zone[2]-bounds[1][2]-radius
between=abs(path_x-zone[0])-2*radius
# Dry top of the separate local rig is 0.492. The route and use socket
# lie outside the water trough. Top covers +Z .225..3.625, X -2.4..-.35.
assert min(seps)>0 and edge>.06 and between>.3 and abs(zone[1]-.492)<.0001
assert zone[0]+radius<-.35 and zone[2]-radius>.225
reach=math.hypot(zone[0],zone[2]-.063)-.158
out['player']={'nominal_height':1.8,'radius':radius,'use_socket':zone,'operator_to_blocker_m':round(edge,4),'route_Z':[-2,2],'route_X':path_x,'samples':len(seps),'walker_to_blocker_m':round(min(seps),4),'walker_to_operator_m':round(between,4),'plan_distance_to_wheel_rim_m':round(reach,4),'note':'Dry bank and approach envelope in isolated local coordinates only. No Atlas path, actual reach, water or controller test.'}
(base/'qa'/f'{key}.json').write_text(json.dumps(out,indent=2)+'\n')
print('AUDIT',out['player'])
