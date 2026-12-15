"""Civilian cargo bench. Measure the reimported crane travel, walk envelopes and tie support, not a certification."""
import bpy, math, json
from pathlib import Path
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parents[1]
def X(v):return np.array([v.x,v.z,-v.y])
def P(q):return V((q[0],-q[2],q[1]))
def m(q):return np.round(q,6).tolist()
def take(k,sfx):
    bpy.ops.import_scene.gltf(filepath=str(base/'models'/(k+sfx+'.glb')))
    return bpy.data.objects[k]
def pts(o):return np.array([X(o.matrix_world@v.co) for v in o.data.vertices])
def tr(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[list(p.vertices)for p in o.data.polygons],all_triangles=True)
post=np.array([4.10,.0,.78])
lip=1.50
report=dict(basis='Metres. +X along shore rail. +Z outboard, +Y up. Neutral dock and test parcel only.',
            crane=[0.,0.,0.],mast=m(post),deck=dict(x=[-5.4,5.4],y=.70,z=[-4.7,lip]),
            payload=dict(unrotated_center=[0,2.83,2.406],dimensions=[1.02,.50,.65]),levels={})
for i,suffix in enumerate(['','_LOD1','_LOD2']):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=24
    crane=take('QUA-05',suffix);mast=take('QUA-10',suffix)
    mast.location=P(post)
    scene.frame_set(1)
    S=next(o for o in crane.children_recursive if o.name.startswith('Support_') and o.type=='MESH')
    H=next(o for o in crane.children_recursive if o.name.startswith('Slew_') and o.type=='MESH')
    T=next(o for o in mast.children_recursive if o.type=='MESH')
    deck=pts(S);tower=pts(T);bottoms=[]
    for vertices in [deck,tower]:
        feet=vertices[np.abs(vertices[:,1]-.70)<.00001]
        assert len(feet)>6
        delta=min(abs(feet[:,0]).max()*(-1)+5.4,lip-feet[:,2].max(),feet[:,2].min()+4.70)
        assert delta>.095,delta
        bottoms.append(dict(contact_vertices=len(feet),min_dock_edge_m=round(delta,6)))
    eye=bpy.data.objects['SOCKET_LOAD_'+str(i)]
    joint=bpy.data.objects['SOCKET_BEARING']
    assert abs(X(joint.matrix_world.translation)[1]-4.015)<1.e-5
    fixed_top=deck[:,1].max();assert fixed_top<4.018
    # Heads are rigid: verify orientation against the actual reimported LOAD animation.
    E=[];barrel=[];trajectory=[];contact=0
    raw=np.array([X(v.co)for v in H.data.vertices])
    # Partition all triangles, not just their vertices. A whole moving triangle must
    # clear the fixed top, lie toward open water, or be in the bearing interface.
    faces=np.array([t.vertices[:]for t in H.data.polygons],dtype='i')
    low_faces=faces[raw[faces,1].min(1)<=fixed_top+.001]
    rel=np.linalg.norm(raw[low_faces][:,:,[0,2]],axis=2)
    at_joint=(rel.max(1)<1.018)&(raw[low_faces,1].min(1)>=4.0129)
    distal=low_faces[~at_joint];assert len(distal)>0
    bearing_count=int(at_joint.sum());assert bearing_count>0
    gap_faces=[]
    for frame in range(1,194):
        scene.frame_set(frame)
        pos=X(eye.matrix_world.translation);a=math.atan2(pos[0],pos[2]);c=math.cos(a);s=math.sin(a)
        rot=np.array([[c,0,s],[0,1,0],[-s,0,c]])
        assert np.linalg.norm(rot@[0,3.983,2.406]-pos)<2e-5
        assert abs(a)<=math.radians(26.0001)
        w=raw@rot.T
        if frame in (1,49,97,145,193):
            err=np.linalg.norm(w-pts(H),axis=1).max();assert err<1.e-5
        # The cap is the only interface to static timber. A 4 mm intentional overlap seats it.
        v=w[(w[:,1]<=fixed_top+.001)&(w[:,2]<=lip)];radius=np.linalg.norm(v[:,[0,2]],axis=1)
        assert radius.max()<1.018 and v[:,1].min()>=4.0129,(radius.max(),v[:,1].min())
        # The connected tackle and lower eye also reach this elevation; they must stay outboard.
        fixed_gap=w[distal,2].min()-deck[:,2].max()
        assert fixed_gap>.45,(i,frame,fixed_gap)
        gap_faces.append(fixed_gap)
        xyz=w[w[:,1]<4.0129];assert len(xyz)>0 and min(xyz[:,2])>lip
        cargo=np.array([[x,y,2.406+z] for x in [-.51,.51]for y in [2.58,3.08]for z in [-.325,.325]])@rot.T
        cargo_min=cargo[:,2].min();reserve=cargo_min-lip
        assert reserve>.13
        # Minimum X gap to conservative west face of the separate mast.
        head_sep=3.60-w[:,0].max();box_sep=3.60-cargo[:,0].max()
        assert min(head_sep,box_sep)>1.5
        trajectory.append(dict(frame=frame,load=m(pos),yaw_deg=round(math.degrees(a),5),parcel_z_min=round(float(cargo_min),6)))
        E.append([reserve,head_sep,box_sep,w[:,1].min()-.7,w[:,2].min(),w[:,2].max(),cargo[:,0].max()])
        barrel.append([w.min(0),w.max(0)])
    limits=np.asarray(E)
    outcome=dict(bearing_faces=bearing_count,low_hanging_faces=len(distal),min_low_faces_to_frame_z=round(min(gap_faces),6),frames=len(trajectory),support=bottoms,head_bounds=[m(np.min(np.asarray(barrel)[:,0],axis=0)),m(np.max(np.asarray(barrel)[:,1],axis=0))],
                 moving_min_above_deck=round(limits[:,3].min(),6),cargo_edge_reserve=round(limits[:,0].min(),6),
                 head_to_post_x_min=round(limits[:,1].min(),6),cargo_to_post_x_min=round(limits[:,2].min(),6))
    if not i:
        report['motion']=trajectory
        target=X(bpy.data.objects['SOCKET_BITT'].matrix_world.translation)
        sight=np.array([3.05,2.30,.88])
        D=tr(T);q=D.ray_cast(P(sight),P(target-sight),1.2)[0]
        assert q is not None
        report['bitt_view']=dict(eye=m(sight),target=m(target),first_contact=m(X(q)))
    report['levels']['LOD'+str(i)]=outcome
# Verify the static guard boxes in independent, reimported files.
bpy.ops.wm.read_factory_settings(use_empty=True)
root=take('QUA-05','_Collision');post_obj=take('QUA-10','_Collision');post_obj.location=P(post)
bpy.context.view_layer.update()
boxes=[]
for b in bpy.context.scene.objects:
    if b.type!='MESH':continue
    verts=pts(b)
    if verts[:,1].min()<2.50:boxes.append([m(verts.min(0)),m(verts.max(0))])
assert len(boxes)==2
def clearance(x,z):
    r=.30
    edge=min(5.40-abs(x),z+4.7,lip-z)-r
    gap=min(math.hypot(max(a[0]-x,0,x-b[0]),max(a[2]-z,0,z-b[2]))for a,b in boxes)-r
    return gap,edge
paths=[]
for a,b,count in [((-4.9,-2.3),(4.9,-2.3),981),((-4.9,-3.40),(4.9,-3.40),981),((3.05,-2.30),(3.05,.88),319)]:
    rows=np.array([clearance(*p)for p in np.linspace(a,b,count)])
    assert rows.min()>.19
    paths.append(dict(start=a,end=b,samples=count,assembly_gap=round(rows[:,0].min(),6),edge_gap=round(rows[:,1].min(),6)))
report['pedestrian']=dict(width=.60,height=1.80,boxes=boxes,paths=paths,passing_gap=.50,mode='Static guard boxes and horizontal body clearance only. No actual controller or crossing-time test.')
(base/'qa/Fit.json').write_text(json.dumps(report,indent=2)+'\n')
print('AUDIT',report['levels']['LOD0'],paths)
