"""Static, independent stair route and orbit probes on actual reloaded geometry."""
import math,bpy,json,sys
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assembly import *
def bvh(oo):
    v=[];faces=[]
    for o in oo:
        n=len(v);v.extend(o.matrix_world@i.co for i in o.data.vertices)
        faces.extend(tuple(n+i for i in f.vertices) for f in o.data.polygons)
    return BVHTree.FromPolygons(v,faces,all_triangles=True)
def shoot(t,pt,d,reach):
    v=t.ray_cast(B(pt),B(d),reach)
    return None if v[0] is None else Y(v[0])
def floor(t,x,z):
    q=shoot(t,(x,5.,z),(0,-1,0),7.0)
    return q[1] if q is not None else None
def first_contact(lo,hi,a,v,expand=.16):
    # Vectorized closed-segment slab test against conservatively expanded boxes.
    # a [N,3], v[N,3]. Parallel rays are treated as inside/outside the slab.
    orig=np.asarray(a)[:,None,:];d=np.asarray(v)[:,None,:]
    flat=np.abs(d)<1.e-9
    gap=((orig<lo-expand)|(orig>hi+expand))&flat
    q=np.where(flat,1.,d)
    h0=(lo-expand-orig)/q;h1=(hi+expand-orig)/q
    entry=np.maximum(0,np.max(np.where(flat,-1.e4,np.minimum(h0,h1)),axis=2))
    leave=np.minimum(1,np.min(np.where(flat,1.e4,np.maximum(h0,h1)),axis=2))
    return np.min(np.where((entry<=leave)&~np.any(gap,axis=2),entry,1.),axis=1)
def audit(l):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups,roots,meta=dry(l)
    allmesh=bvh([o for v in groups.values() for o in v])
    ground=bvh([o for k,v in groups.items() if not k.startswith('guard.') for o in v])
    data=meta['collision_AABBs']
    # Virtual floor continuations are analytical endpoints, never shipped in the catalogue files.
    pads={'entry':[[0,-.18,-1.75],[3,0,0]],'exit':[[3,3.42,-1.75],[6,3.60,0]]}
    case={**data,**pads};tags=list(case)
    boxes=np.array(list(case.values()));lo=boxes[:,0,:];hi=boxes[:,1,:]
    mask=np.array([not n.startswith('guard') for n in tags]);guards=~mask
    rises=[];went=[]
    for phase in range(2):
        for i in range(12):
            x=1.5+phase*3;z=.275*(i+.5);z=3.3-z if phase else z
            height=1.8*phase+.15*(i+1)
            # Offset witnesses avoid sampling a joint by design. Centreline seam probes are recorded below.
            probes=[floor(ground,x+u,z) for u in [-.86,-.22,.09,.42,.95]]
            assert all(v is not None and abs(v-height)<1.e-5 for v in probes),(l,i,z,height,probes)
            box=case[('rise.B' if phase else 'rise.A')+'/COL_Tread_%02d'%(i+1)]
            assert abs(box[1][1]-height)<1e-5
            rises.append(dict(index=phase*12+i+1,centre_xz=[x,round(z,6)],top_m=round(height,6),actual=probes))
            went.append(box[1][2]-box[0][2])
    assert max(abs(d-.275) for d in went)<1e-5
    assert max(abs(a['top_m']-b['top_m']-.15) for b,a in zip(rises,rises[1:]))<1.e-5
    # Transverse upper/deck gap over a true seam measured on both sides.
    checks=[]
    for z in np.linspace(3.31,4.94,134):
        for x in (2.999,3.,3.001):
            y=floor(ground,x,z)
            assert y is not None and abs(y-1.80)<=.0061,(x,z,y)
            checks.append(y)
    route0=route();reverse=[(x,z,-dx,-dz) for x,z,dx,dz in route0[::-1]]
    samples=np.asarray(route0+reverse,dtype=float)
    X=samples[:,0];Z=samples[:,1]
    pts=samples[:,:2]
    # Lower hemisphere tangent height for every obstacle within a 350 mm radius.
    R=.35
    closest=np.clip(pts[:,None,:],lo[:,[0,2]],hi[:,[0,2]])
    d=np.linalg.norm(pts[:,None,:]-closest,axis=2)
    fractions=np.where(d<=R,hi[:,1]-R+np.sqrt(np.maximum(0.,R*R-d*d)),-1.e6)
    support=np.max(fractions[:,mask],axis=1);assert np.min(support)>=-1e-5
    ideal=np.max(np.where(d<1.e-6,hi[:,1],-1.e6)[:,mask],axis=1)
    # Strictly compare against a naively centre-snapped version of exactly this sampled route.
    naive=np.count_nonzero(support>ideal+.0001)
    capsule=support+.002
    y1=capsule+R;y2=capsule+1.83-R
    dy=np.maximum(0.,np.maximum(lo[:,1]-y2[:,None],y1[:,None]-hi[:,1]))
    clearance=np.hypot(d,dy)-R
    assert np.min(clearance)>-.00001
    side=float(np.min(d[:,guards]))-R
    assert side>.20,side
    eye=np.column_stack((X,capsule+1.60,Z));look=np.column_stack((samples[:,2],X*0,samples[:,3]))
    focus=np.column_stack((X,capsule+1.40,Z))
    offsets=-look*2.35;offsets[:,1]=.54
    camera=first_contact(lo,hi,focus,offsets,.16)
    short=np.minimum(camera,1.)
    assert np.min(short)>0.
    ray_hits=0;ray_count=0;eye_hits=0
    for pt,v,eyept in zip(focus,offsets,eye):
        delta=np.linalg.norm(v)
        for w in ((0,0,0),(.16,0,0),(-.16,0,0),(0,.16,0),(0,-.16,0),(0,0,.16),(0,0,-.16)):
            ray_count+=1
            if shoot(allmesh,pt+w,v/delta,float(delta)) is not None:ray_hits+=1
        if allmesh.find_nearest(B(eyept),.09)[0] is not None:eye_hits+=1
    # Stress: orbit a 160 mm camera around every eighth path sample at constant shoulder level.
    stress=focus[::8];blocked=0;tests=0;safe=0;shortest=3.;first=None
    for n in range(24):
        t=n*math.pi/12
        v=np.tile(np.array([math.cos(t)*2.35,0.,math.sin(t)*2.35]),(len(stress),1))
        depth=first_contact(lo,hi,stress,v)
        repair=np.where(depth<1.,np.maximum(0.,depth-.035/2.35),1.)
        assert np.min(repair)>0
        if np.any(depth<1.) and first is None:
            i=int(np.argmin(depth));first=dict(station=i*8,focus=stress[i].tolist(),yaw_deg=n*15,unclamped=(stress[i]+v[i]).tolist(),clamped=(stress[i]+v[i]*repair[i]).tolist())
        shortest=min(shortest,np.min(repair)*2.35)
        tests+=len(depth);blocked+=np.count_nonzero(depth<1.)
        safe+=np.count_nonzero(first_contact(lo,hi,stress,repair[:,None]*v)>=1.-1.e-6)
    assert tests==safe
    render_floor=[]
    for p in route0:
        x,z=p[:2]
        if z>.00001:
            h=floor(ground,x,z)
            assert h is not None,(x,z)
            render_floor.append(float(h))
    total=sum(math.dist(a[:2],b[:2]) for a,b in zip(route0,route0[1:]))
    meta.update(treads=rises,simulated_pad_boxes=pads,deck_seam=dict(samples=len(checks),min_top_m=min(checks),max_top_m=max(checks)),
        navigation=dict(one_way_plan_m=round(total,5),samples_each_way=len(route0),max_sample_spacing_m=round(max(math.dist(a[:2],b[:2]) for a,b in zip(route0,route0[1:])),6),
        camera_eye_height_m=1.6,diameter_m=.70,height_m=1.83,naive_centres_intersecting=naive,
        minimum_box_separation_m=round(float(np.min(clearance)),6),headroom='open air only',
        worst_lift_over_centre_m=round(float((capsule-ideal).max()),6),min_horizontal_rail_margin_m=round(side,6),
        route_floor_hits_in_one_direction=len(render_floor),nominal_box_camera_hits=int(np.count_nonzero(short<1.)),eye_near_mesh_hits=eye_hits,nominal_mesh_rays=ray_count,nominal_mesh_hits=ray_hits,
        orbit_tests=int(tests),orbit_obstructed=int(blocked),orbit_clear_after_retract=int(safe),shortest_clamped_m=round(float(shortest),6),example=first))
    print('PROBE',l,meta['navigation'],flush=True)
    if not l:
        trace=dict(xz_dir=np.round(samples,6).tolist(),foot_m=np.round(capsule,6).tolist(),box_top_m=np.round(ideal,6).tolist(),camera_contact_fraction=np.round(camera,6).tolist())
        (P/'Tests/trace.json').write_text(json.dumps(trace,separators=(',',':')))
    return meta
records=[audit(i) for i in range(3)]
(P/'Tests/motion.json').write_text(json.dumps(dict(method='Stepped static AABBs, swept-foot samples via lower hemisphere tangent height plus 2 mm. Camera: nominal 2.35 m chase from 1.4 m pivot rising .54 m, 7 segment rays vs triangles + 160 mm expanded box. Orbit is 24 horizontal directions at 15 degrees, every eighth sample against expanded boxes. Retract 35 mm before first contact. No Unity or dynamic motor.',levels=records),indent=2))

