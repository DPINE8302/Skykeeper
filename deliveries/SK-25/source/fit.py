"""Per-part functional and cross-kit geometry samples. No game-controller or optical software."""
from pathlib import Path
import numpy as np, os,sys,math,bpy,json,hashlib
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as BVH
base=Path(__file__).resolve().parents[1];os.chdir(base)
ref=Path(sys.argv[sys.argv.index('--')+1]).resolve()
lampbase=Path(sys.argv[sys.argv.index('--')+2]).resolve()
out={'dependencies':{},'pose':{},'static':{}}
def read(path):
    out['dependencies'][path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    old=set(sc.objects);bpy.ops.import_scene.gltf(filepath=str(path));return [o for o in sc.objects if o not in old]
def meshset(objs):
    mesh=[]
    for o in objs:
        if o.type!='MESH':continue
        mesh.append((o,np.array([(*v.co[:],1) for v in o.data.vertices]),np.array([list(f.vertices) for f in o.data.polygons],int)))
    return mesh
def points(obj):
    pos=(obj[1]@np.array(obj[0].matrix_world).T)[:,[0,2,1]];pos[:,2]*=-1
    return pos
def tree(meshes,mode='all',cut=.728):
    vs=[];fs=[]
    for m in meshes:
        p=points(m);t=m[2]
        if mode!='all':
            floor=p[t,1].max(axis=1)<cut
            t=t[floor if mode=='floor' else ~floor]
        fs.extend((t+len(vs)).tolist());vs.extend(p.tolist())
    return BVH.FromPolygons(vs,fs,all_triangles=True)
def box(meshes):
    p=np.vstack([points(m) for m in meshes])
    return dict(min=p.min(0).round(6).tolist(),max=p.max(0).round(6).tolist(),size=np.ptp(p,axis=0).round(6).tolist())
def root(objs):return next(o for o in objs if o.parent==None)
def fresh():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=30
def obj(name):return next(o for o in sc.objects if o.name==name)
def get(stem,level):return read(base/'exports'/f'{stem}_{level}.glb')
def source(asset,names):
    fresh();items=get(asset,'Motion')
    frames=[]
    for f in range(1,62):
        sc.frame_set(f);frames.append([obj(n).matrix_local.copy() for n in names])
    return frames
def getbearing(stem,motion=False):
    fresh();boat=read(ref/('SK-01_'+stem+'.glb'));lamp=read(lampbase/('SHP-12_'+stem+'.glb'))
    p=root(lamp);p.parent=root(boat);p.location=(.16,5.359,1.433)
    a=get('SHP-08','Motion' if motion else stem)
    q=root(a);p=next((o for o in boat if o.name=='SKT_Rudder'),None)
    if p:q.parent=p
    else:
        assert stem=='Collision'
        q.parent=root(boat);q.location=(0,5.45,.44)
    sc.frame_set(1);bpy.context.view_layer.update()
    assert len([o for o in sc.objects if o.parent==None])==1
    return meshset(boat),meshset(lamp),meshset(a)
motion=source('SHP-08',['Rudder_Bearing'])
out['scope']='Geometric trials only. Boat and harness are separate scenes. No game or physics.'
out['SHP-08']={}
for level in ['Motion','LOD0','LOD1','LOD2','Collision']:
    h,l,a=getbearing('LOD0' if level=='Motion' else level,level=='Motion')
    hull=tree(h);light=tree(l)
    fixed=[m for m in a if 'Carrier' in m[0].name]
    pin=tree(fixed) if fixed else None
    b=[m for m in a if 'Carrier' not in m[0].name]
    qa=out['SHP-08'][level]={'neutral_world':box(a),'frames':61,'states':[]}
    bearing=obj('Rudder_Bearing')
    if pin:
        contacts=[]
        for y in [1.24,1.272,1.312,1.34]:
            for x in [-.050,0,.05]:
                v=hull.ray_cast((x,y,-5.66),(0,0,1),.366)[0]
                t=pin.ray_cast((x,y,-5.475),(0,0,-1),.208)[0]
                contacts.append(round(abs(v.z-t.z),7) if v and t else None)
        qa['upper_shoe_gaps_m']=contacts
    roll=[];pairs=[];sample=[];states=[];err=[]
    for j,(tr,) in enumerate(motion):
        if level=='Motion':sc.frame_set(j+1)
        else:bearing.matrix_local=tr
        bpy.context.view_layer.update()
        v=bearing.matrix_world.to_quaternion()@V((0,1,0))
        q=math.atan2(-v.x,v.y)
        err.append(abs(q-math.radians(37)*math.sin(j*math.tau/60)))
        blade=tree(b)
        pairs.append([len(blade.overlap(hull)),len(blade.overlap(light)),len(blade.overlap(pin)) if pin else 0])
        if j in [0,15,30,45,60]:
            qa['states'].append({'frame':j+1,'yaw':round(math.degrees(q),4),**box(a)})
            xyz=np.vstack([points(k) for k in b]);sample.append(min(hull.find_nearest(x)[3] for x in xyz))
        roll.append(box(b))
    qa['max_yaw_error_rad']=max(err)
    qa['min_moving_vertex_hull_m_at_5_poses']=min(sample)
    qa['envelope']=[np.asarray([q[k] for q in roll]).min(axis=0).tolist() if k=='min' else np.asarray([q[k] for q in roll]).max(axis=0).tolist() for k in ['min','max']]
    qa['moving_triangle_contacts_hull_lamp_carrier']=np.sum(pairs,axis=0).tolist()
    print('SHAFT',level,qa['neutral_world']['size'],max(err),min(sample),qa['moving_triangle_contacts_hull_lamp_carrier'],qa.get('upper_shoe_gaps_m'))
def body():
    # Actual wearer reference is a field of solid primitives on the 1.80 m study gauge, not a character model.
    def vec(p):return V((p[0],-p[2],p[1]))
    obs=[]
    def tube(a,b,r):
        u,v=vec(a),vec(b);bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=(v-u).length,location=(v+u)*.5)
        o=bpy.context.object;o.rotation_euler=(v-u).to_track_quat('Z','Y').to_euler();obs.append(o)
    def joint(a,s):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1,location=vec(a));o=bpy.context.object;o.scale=(s[0],s[2],s[1]);obs.append(o)
    joint((0,2.340,0),(.124,.16,.118));tube((0,2.135,0),(0,2.24,0),.058)
    joint((0,1.913,0),(.196,.291,.129));joint((0,1.652,0),(.159,.143,.119))
    for s in [-1,1]:
        hip=(s*.090,1.65,0);knee=(s*.104,1.16,.027);foot=(s*.116,.787,0)
        tube(hip,knee,.075);joint(knee,(.069,.066,.070));tube(knee,foot,.055);joint((s*.116,.748,.033),(.063,.048,.128))
        shoulder=(s*.15,2.11,0);elbow=(s*.240,1.79,.027);p=(s*.216,1.515,.161)
        joint(shoulder,(.061,.061,.061));joint(elbow,(.044,.044,.044));joint(p,(.040,.041,.050))
        tube(shoulder,elbow,.049);tube(elbow,p,.036)
    for o in obs:
        bpy.context.view_layer.objects.active=o
        bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.quads_convert_to_tris();bpy.ops.object.mode_set(mode='OBJECT')
        # Triangulate cylinder caps as well.
        import bmesh
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bm.to_mesh(o.data);bm.free()
    bpy.context.view_layer.update()
    return meshset(obs)
motion=source('GLD-10',['Fan_L','Fan_R'])
out['GLD-10']={}
for level in ['Motion','LOD0','LOD1','LOD2','Collision']:
    fresh();items=get('GLD-10',level);root(items).location=(0,.145,1.902);sc.frame_set(1);bpy.context.view_layer.update()
    parts=meshset(items)
    gauge=body();man=tree(gauge)
    qa=out['GLD-10'][level]={'neutral':box(parts),'wearer_size':box(gauge),'states':[]}
    if level=='Collision':
        qa['folded_guard_vs_wearer']=len(tree(parts).overlap(man));continue
    left,right=[obj(k) for k in ['Fan_L','Fan_R']]
    L=[k for k in parts if 'Port' in k[0].name];R=[k for k in parts if 'Starboard' in k[0].name]
    S=[k for k in parts if 'Saddle' in k[0].name]
    saddle=tree(S)
    gaps=[];err=[];contacts=[];envelope=[]
    for i,(ql,qr) in enumerate(motion):
        if level=='Motion':sc.frame_set(i+1)
        else:left.matrix_local=ql;right.matrix_local=qr
        bpy.context.view_layer.update()
        for s,o in zip([-1,1],[left,right]):
            v=o.matrix_world.to_quaternion()@V((1,0,0));angle=math.atan2(v.z,v.x)
            err.append(abs(angle+s*math.radians(24)*math.sin(i*math.pi/60)**2))
        TL=tree(L);TR=tree(R)
        contacts.append([len(TL.overlap(TR)),len(TL.overlap(saddle))+len(TR.overlap(saddle)),len(TL.overlap(man))+len(TR.overlap(man))])
        gaps.append(min(points(R[0])[:,0])-max(points(L[0])[:,0]))
        envelope.append(box(parts))
        if i in [0,15,30,45,60]:qa['states'].append({'frame':i+1,'degrees_per_side':round(abs(math.degrees(angle)),5),**box(parts)})
    qa.update(frames=61,max_angle_error_rad=max(err),min_center_gap_m=min(gaps),saddle_vs_wearer=len(saddle.overlap(man)),contacts_leftRight_saddle_wearer=np.sum(contacts,axis=0).tolist(),swept_min=np.min([v['min'] for v in envelope],axis=0).tolist(),swept_max=np.max([v['max'] for v in envelope],axis=0).tolist())
    print('PACK',level,qa['neutral']['size'],max(err),min(gaps),qa['saddle_vs_wearer'],qa['contacts_leftRight_saddle_wearer'])
Path('qa/fit.json').write_text(json.dumps(out,indent=2))

