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
from mathutils import Matrix
def place(spine,left,right,pack,depth,offset=.030):
    root=lambda obs:next(o for o in obs if o.parent not in obs)
    swivel=Matrix.Rotation(-math.pi/2,4,'X')@Matrix.Translation((0,offset,0))
    for obs,side in [(spine,0),(left,-1),(right,1)]:
        r=root(obs)
        if side:
            fan=next(o for o in pack if o.name==('Fan_L' if side<0 else 'Fan_R'))
            r.parent=fan
            r.matrix_local=Matrix.Translation((0,depth-.175,0))@swivel
        else:
            r.parent=root(pack)
            r.matrix_local=Matrix.Translation((0,depth,-.366))@swivel
    bpy.context.view_layer.update()
out['scope']='S5 geometric bench only. Siblings are replays of measured GLB channels. No attachment release, no dynamics, no aerodynamics.'
stems=['GLD-01','GLD-02']
def slideobs(obs):
    return [next(o for o in obs if o.name.split('.')[0].endswith(name)) for name in ['_Reach','_Tongue']]
def setpose(obs,frames):
    for o,v in zip(slideobs(obs),frames):o.matrix_local=v
def xyz(o):
    x,y,z=o.matrix_world.translation
    return [x,z,-y]
times={}
for stem in stems:
    samples=times[stem]=source(stem,[stem+'_Reach',stem+'_Tongue'])
    out[stem]={}
    for mode in ['Motion','LOD0','LOD1','LOD2','Collision']:
        fresh();obs=get(stem,mode);parts=meshset(obs)
        collisions=[];gaps=[];errors=[];states=[]
        for i,keys in enumerate(samples):
            if mode=='Motion':sc.frame_set(i+1)
            else:setpose(obs,keys)
            bpy.context.view_layer.update()
            vals=[xyz(o)[2] for o in slideobs(obs)]
            end=(.626,1.258) if stem=='GLD-01' else (.469,.936)
            near=(.030,.057);t=i/60;t=t*t*(3-2*t)
            errors.append(max(abs(a*(1-t)+b*t-c) for a,b,c in zip(end,near,vals)))
            if mode!='Collision':
                F,R,T=[[m for m in parts if s in m[0].name] for s in ['FootBody','ReachBody','TongueBody']]
                A,B,C=tree(F),tree(R),tree(T)
                collisions.append([len(A.overlap(B)),len(B.overlap(C)),len(A.overlap(C))])
            if i in [0,15,30,45,60]:
                states.append({'frame':i+1,'translations':vals,**box(parts)})
                if mode!='Collision':
                    for a,b in [(A,R),(B,T)]:
                        gaps.append(min(a.find_nearest(p)[3] for p in points(b[0])[::3]))
        report={'poses':61,'max_slide_error_m':max(errors),'states':states}
        if mode!='Collision':
            report['intersections_by_pair']=np.sum(collisions,axis=0).tolist()
            report['five_pose_min_sampled_vertex_gap_m']=min(gaps)
            report['interfering_poses']=[i+1 for i,t in enumerate(collisions) if any(t)]
        out[stem][mode]=report
        print('SLIDE',stem,mode,states[0]['size'],states[-1]['size'],report.get('intersections_by_pair'),min(gaps or [0]))
# The full staged pack is a measurement dependency, never included in our kit.
out['pack_study']={}
for level in ['LOD0','LOD1','LOD2']:
    fresh()
    pack=read(ref/'GLD-10_Motion.glb')
    spine=get('GLD-01',level);L=get('GLD-02',level);R=get('GLD-02',level)
    sc.frame_set(1)
    setpose(spine,times['GLD-01'][-1])
    for obs in [L,R]:setpose(obs,times['GLD-02'][-1])
    M,A,B,C=map(meshset,(pack,spine,L,R))
    place(spine,L,R,pack,.175)
    inside=tree(M)
    internal=[len(tree(obs).overlap(inside)) for obs in [A,B,C]]
    result={'pack':'GLD-10_Motion.glb','bench_parts_tier':level,'direct_pin_depth_m':.175,'direct_pin_triangle_contacts':internal,'candidate_external_depth_m':.362,'extra_axis_offset_m':.187}
    result['direct_pin_fits']=not any(internal)
    place(spine,L,R,pack,.362)
    assert len([o for o in sc.objects if o.parent==None])==1
    hits=[];guards=[];gaps=[];samples=[];offset_errors=[]
    for i in range(61):
        sc.frame_set(i+1);bpy.context.view_layer.update()
        # Conservative separating planes: rods outside the deepest pack; central rail and ribs separated by X.
        P,Q,U,W=[np.vstack([points(m) for m in group]) for group in (M,A,B,C)]
        g=min(P[:,2])-max(max(p[:,2]) for p in (Q,U,W))
        spare=min(min(Q[:,0])-max(U[:,0]),min(W[:,0])-max(Q[:,0]))
        guards.append(g);gaps.append(spare)
        if g<=0 or spare<=0:hits.append(i+1)
        errors=[]
        for obs,tag,s in [(spine,'GLD-01',0),(L,'GLD-02',-1),(R,'GLD-02',1)]:
            o=next(o for o in obs if o.name.startswith('SKT_'+tag+'_Heel'))
            errors.append(math.dist(xyz(o),(.098*s,-.366,-.362)))
        offset_errors.extend(errors)
        if i in [0,15,30,45,60]:
            samples.append({'frame':i+1,'pack_and_three_rails':box(M+A+B+C),'rails_only':box(A+B+C),'axis_error_m':max(errors)})
    result.update(samples=samples,poses=61,minimum_pack_Z_clearance_m=min(guards),minimum_sibling_X_clearance_m=min(gaps),failed_separation_poses=hits,largest_axis_error_m=max(offset_errors))
    print('PACK',level,internal,samples[0]['pack_and_three_rails']['size'],min(guards),min(gaps),len(hits),max(offset_errors))
    out['pack_study'][level]=result
Path('qa/fit.json').write_text(json.dumps(out,indent=2))

