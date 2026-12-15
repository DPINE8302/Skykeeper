"""Per-part functional and cross-kit geometry samples. No game-controller or optical software."""
from pathlib import Path
import numpy as np, os,sys,math,bpy,json,hashlib
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as BVH
base=Path(__file__).resolve().parents[1];os.chdir(base)
ref=Path(sys.argv[sys.argv.index('--')+1]).resolve()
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
def stage(stem):
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=30
    boat=read(ref/('SK-01_'+stem+'.glb'))
    wheel=read(base/'exports'/('SHP-09_'+stem+'.glb'))
    lamp=read(base/'exports'/('SHP-12_'+stem+'.glb'))
    mount=next((o for o in boat if o.name=='SKT_Helm'),None)
    if mount:root(wheel).parent=mount
    else:
        w=root(wheel);w.parent=root(boat);w.location=(.41,-1.61,.70)
    b=root(lamp);b.parent=root(boat);b.location=(.160,5.359,1.433)
    sc.frame_set(1);bpy.context.view_layer.update()
    return meshset(boat),meshset(wheel),meshset(lamp)
route=[(1.99,.9),(1.392,.9),(1.392,-2.36),(1.21,-2.826),(-1.21,-2.826),(-1.392,-2.36),(-1.392,1.324),(0,1.324),(0,-1.6),(0,1.324),(1.392,1.324),(1.392,.9),(1.99,.9)]
samples=[tuple(a+(b-a)*t for a,b in zip(A,B)) for A,B in zip(route,route[1:]) for t in np.linspace(0,1,math.ceil(math.dist(A,B)*40)+1)]
out['proxy']={'height':1.80,'diameter':.60,'axis_samples':61,'soleY':.70,'path_xz':route,'positions':len(samples)}
for stem in ['LOD0','LOD1','LOD2','Collision']:
    boat,wheel,lamp=stage(stem)
    deck=tree(boat,'floor');runner=tree(boat+wheel+lamp,'above')
    gaps=[];unsupported=0
    for x,z in samples:
        h=deck.ray_cast((x,.732,z),(0,-1,0),.10)[0]
        unsupported+=int(h is None or not .666<h.y<.725)
        gaps.append(min(runner.find_nearest((x,1+i*.02,z))[3] for i in range(61))-.3)
    out['static'][stem]={'SHP-09':box(wheel),'SHP-12':box(lamp),'route_min_m':min(gaps),'obstructions':sum(g<0 for g in gaps),'unsupported':unsupported,'worst_xz':samples[gaps.index(min(gaps))]}
    print('ROUTE',stem,min(gaps),unsupported)
    if stem=='LOD0':
        b=tree(boat);aas=[]
        for i in range(-7,8):
            # Sightline from a ring of exterior cameras around the stern.
            phi=math.radians(10*i);p=V((.16,1.600,-5.359));q=V((6*math.sin(phi),.25,-6*math.cos(phi)))
            cam=p+q;ray=-q.normalized()
            hit=b.ray_cast(cam,ray,q.length)[0]
            lamp_hit=tree(lamp).ray_cast(cam,ray,q.length)[0]
            aas.append([i*10,hit is None and lamp_hit is not None])
        out['aft_azimuth_deg_unoccluded']=aas
        out['lamp_contact']=[b.ray_cast((x,1.540,z),(0,-1,0),.2)[0].y for x in [.073,.160,.247] for z in [-5.390,-5.363,-5.340]]
        out['deck_support']=[b.ray_cast((x,.731,z),(0,-1,0),.1)[0].y for x in [.02,.41,.80] for z in [1.760,1.815,1.865]]
        print('SIGHT',aas,'SUPPORT',out['lamp_contact'],out['deck_support'])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=30
boat=read(ref/'SK-01_LOD0.glb')
wheel=read(base/'exports/SHP-09_Motion.glb');lamp=read(base/'exports/SHP-12_Motion.glb')
root(wheel).parent=next(o for o in boat if o.name=='SKT_Helm')
b=root(lamp);b.parent=root(boat);b.location=(.160,5.359,1.433)
sc.frame_set(1);bpy.context.view_layer.update()
assert len([o for o in sc.objects if o.parent==None])==1
ship=tree(meshset(boat));out['pose']['single_root']=root(boat).name
for obs,tag,sign in [(wheel,'Wheel','SHP-09'),(lamp,'Loop','SHP-12')]:
    parts=meshset(obs);moving=next(m for m in parts if tag in m[0].name)
    fixed=tree([m for m in parts if tag not in m[0].name])
    world=[];internal=[];gaps=[];reach=[];end=[]
    for frame in range(1,62):
        sc.frame_set(frame);t=tree([moving]);internal.append(len(t.overlap(fixed)));world.append(len(t.overlap(ship)))
        if frame in [1,16,31,46,61]:end.append({'frame':frame,**box(parts)})
        if sign=='SHP-09':
            # Rig orientation expressed in vessel coordinates: X-right, Y-up, +Z bow.
            q=moving[0].matrix_world.to_quaternion()
            v=q@V((1,0,0));theta=math.atan2(v.z,v.x)
            assert abs(theta-math.radians(70)*math.sin(math.tau*(frame-1)/60))<1e-5
            grips=[V((.41+.391*math.cos(theta+j*math.pi/4),1.18+.391*math.sin(theta+j*math.pi/4),1.751)) for j in range(8)]
            reach.append(min((p-V((x,2.11,1.324))).length for x in [.26,.56] for p in grips))
            gaps.append(min(t.find_nearest((.41,1+i*.02,1.324))[3] for i in range(61))-.30)
        else:
            q=moving[0].matrix_world.to_quaternion();v=q@V((0,0,1));theta=math.atan2(-v.y,v.z)
            assert abs(theta-math.radians(55)*math.sin(math.pi*(frame-1)/60)**2)<1e-5
    out['pose'][sign]={'sample_count':61,'internal_contacts':sum(internal),'contact_frames':sum(bool(v) for v in internal),'moving_vs_ship':sum(world),'states':end}
    if reach:out['pose'][sign].update(stanceXZ=[.41,1.324],radius=.30,shoulderX=[.26,.56],shoulderY=2.11,worst_nearest_grip_m=max(reach),closest_available_m=min(reach),rotating_gap_m=min(gaps))
    print('POSE',sign,sum(internal),sum(world),max(reach or [0]),min(gaps or [0]))
Path('qa/fit.json').write_text(json.dumps(out,indent=2))

