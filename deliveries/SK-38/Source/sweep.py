"""Numerical contact and reach study. GLB coordinates in metres; standing envelopes, not a Unity motor."""
from verify import *
from pathlib import Path
import hashlib,math,itertools
P=Path(__file__).resolve().parents[1];T=P/'Tests'
W=Path(sys.argv[1]).resolve()
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
corners=np.array(list(itertools.product([-.5,.5],repeat=3)))
def at(n):return np.array(n.get('translation',[0,0,0]),float)
def cube(o):return at(o)+corners*np.array(o['extras']['size_xyz'])
def rng(A):return np.round([A.min(0),A.max(0)],6).tolist()
def yaw(a):
    a=math.radians(a);c=math.cos(a);s=math.sin(a)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def points(j,attr,name,unlock=False,exclude=None):
    V=[]
    def add(n,p):
        if exclude and n['name'].startswith(exclude):return
        assert 'rotation' not in n and 'scale' not in n and 'matrix' not in n
        p=p+at(n)
        if unlock and n['name']=='Latch_X':p[0]+=n['extras']['slide_x']
        if 'mesh' in n:
            for f in j['meshes'][n['mesh']]['primitives']:V.append(attr(f['attributes']['POSITION'])+p)
        for i in n.get('children',[]):add(j['nodes'][i],p)
    add(next(n for n in j['nodes'] if n['name']==name),np.zeros(3))
    return np.vstack(V)
def dist(box,pt):
    lo,hi=box.min(0),box.max(0)
    return np.linalg.norm(np.maximum(lo-pt, np.maximum(pt-hi,0)))
def probe(k,l):
    twin=k=='DOR-02';peer=json.loads((W.parent/'Tests/reimport.json').read_text())['models']
    wall=W/('WAL-02_LOD%d.glb'%l);tail=W/('WAL-01_LOD%d.glb'%l)
    f=P/'Models'/(k+'_LOD%d.glb'%l)
    files=[wall]+([] if twin else [tail])
    for q in files:assert digest(q)==peer[q.name]['sha256']
    w,aw=read(wall);t,ab=read(tail);j,a=read(f)
    D={n['name']:n for n in j['nodes']};A={n['name']:n for n in w['nodes']}
    anchor=at(A['SOCKET_Hinge']);threshold=at(A['SOCKET_Threshold'])
    assert np.allclose(anchor,[.667,0,.248]) and np.allclose(threshold,[1.5,0,0])
    assert np.allclose(at(D['SOCKET_Threshold'])+anchor,threshold)
    wallz=points(w,aw,'WAL-02')[:,2].max()
    if not twin:wallz=max(wallz,points(t,ab,'WAL-01')[:,2].max())
    assert abs(wallz-.15)<1.e-6
    boxes=[cube(A[n]) for n in ['COL_Left','COL_Right','COL_Head']]
    if not twin:boxes.append(corners*[3,3.6,.30]+[4.50,1.80,0])
    closed=points(j,a,k)+anchor
    fixed=[cube(n)+anchor for n in D.values() if n['name'].startswith('COL_') and n['extras']['role']=='static']
    boxes.extend(fixed)
    mesh=lambda n:points(j,a,n)
    slide=D['Latch_X']['extras']['slide_x']
    bolt=mesh('SlidingBolt_08');knob=mesh('SlidingBolt_04')
    assert bolt[:,2].min()>.008 and bolt[:,2].max()<.021
    # Measure positive capture across the receiving eye, then verify withdrawal before motion.
    keeper=(.891,.924) if twin else (.004,.038)
    assert bolt[:,0].min()<keeper[0] and bolt[:,0].max()>keeper[1]
    release=(keeper[0]-bolt[:,0].max()-slide) if twin else (bolt[:,0].min()+slide-keeper[1])
    assert release>.05
    bolt_check=[]
    for u in np.linspace(0,slide,101):
        kr=knob[:,0]+u;side=(.742-kr.max()) if twin else (kr.min()-.166)
        assert side>.045
        bolt_check.append(side)
    frame=json.loads((T/(k+'_motion.json')).read_text())['frames']
    assert len(frame)==168 and max(abs(v[1]) for v in frame)>.1
    wallboxes=list(boxes)
    reach=[];traveldepth=0.;zmin=1.;example=[]
    def access(label,start,end):
        d=float(np.linalg.norm(end-start));assert d<.735,(label,d)
        # Test the standing position with a .70 × 1.83 × .70 box; exclude the gripped part from a shoulder ray to its own handle.
        stand=corners*[.70,1.83,.70]+[start[0],.915,start[2]]
        obstacles=wallboxes+([cube(D[n])+anchor+at(D['Hinge_'+n[-1]+'_Y']) for n in ['COL_Leaf_L','COL_Leaf_R']] if twin else [cube(D['COL_Leaf'])+anchor])
        if label.startswith('Parked'):
            if twin:obstacles=wallboxes+[cube(D['COL_Leaf_'+n])@yaw(100 if n=='L' else -100)+anchor+at(D['Hinge_'+n+'_Y']) for n in ['L','R']]
            else:obstacles=wallboxes+[cube(D['COL_Leaf'])+anchor+[1.532,0,0]]
        sep=min(float(np.max(np.maximum(stand.min(0)-B.max(0),B.min(0)-stand.max(0)))) for B in obstacles)
        assert sep>0,(label,sep)
        line=np.linspace(start,end,101)
        minline=min(float(np.linalg.norm(np.maximum(0.,np.maximum(B.min(0)-line,line-B.max(0))),axis=1).min()) for B in wallboxes)
        assert minline>.02,(label,minline)
        reach.append(dict(tag=label,body_gap_m=round(sep,5),wall_ray_gap_m=round(minline,5),shoulder=np.round(start,5).tolist(),target=np.round(end,5).tolist(),distance_m=round(d,5)))
    def pull(s):return at(D['SOCKET_Pull_'+s])
    if twin:
        axis=at(D['Hinge_R_Y'])
        assert np.allclose(axis,[1.666,0,0])
        rows=[]
        for tag,s in [('L',1),('R',-1)]:
            J=at(D['Hinge_'+tag+'_Y'])
            assert D['Hinge_'+tag+'_Y']['extras']['angle_deg_y'][1]==-100*s
            V=points(j,a,'Hinge_'+tag+'_Y',True)-J
            C=cube(D['COL_Leaf_'+tag]);X=J+anchor
            rows.append((tag,s,X,V,C))
            access('Closed exterior '+tag,[1.50,1.24,-.44],pull(tag+'_Out')+X)
            access('Closed interior '+tag,[1.50,1.24,.705],pull(tag+'_In')+X)
            access('Parked return '+tag,[1.5-.277*s,1.24,.960],pull(tag+'_Out')@yaw(100*s)+X)
        loV=loC=999.;tightV=tightC=0
        for i,u in enumerate(np.linspace(0,100,401)):
            spans=[];hulls=[]
            for tag,s,X,V,C in rows:
                M=yaw(u*s);v=V@M+X;c=C@M+X
                zmin=min(zmin,float(v[:,2].min()),float(c[:,2].min()))
                traveldepth=max(traveldepth,float(v[:,2].max()),float(c[:,2].max()))
                spans.append(float(v[:,0].max() if s==1 else v[:,0].min()))
                hulls.append(float(c[:,0].max() if s==1 else c[:,0].min()))
                # Against the pivot box the moving panel corners stay beyond the jamb cylinder.
                pivot=fixed[0 if s==1 else 1]
                dc=(pivot-X)@M.T
                assert float(dc[:,0].max() if s==1 else -dc[:,0].min())<.087,(tag,u)
                if i==400:
                    boxes.append(c)
                    if s==1:assert spans[-1]<.75 and hulls[-1]<.75,(tag,spans,hulls)
                    else:assert spans[-1]>2.25 and hulls[-1]>2.25,(tag,spans,hulls)
            gap=spans[1]-spans[0];cg=hulls[1]-hulls[0]
            if gap<loV:loV=gap;tightV=float(u)
            if cg<loC:loC=cg;tightC=float(u)
            if i%40==0:example.append([float(u),*spans])
        assert min(loV,loC)>0,(loV,loC)
        # A radial bound covers any asynchronous angle, even between sampled positions.
        radial=min(1.666-2*float(np.linalg.norm(A[:,[0,2]],axis=1).max()) for tag,s,X,V,C in rows for A in (V,C))
        assert radial>0
        section=np.vstack([mesh('RebateL_03'),axis+mesh('RebateR_03')])
        result={'swing_degrees':100,'samples':401,'min_gap_m':loV,'at_deg':tightV,'min_box_gap_m':loC,'at_box_deg':tightC,'radial_bound_m':radial,'parked_inner_x':spans,'parked_box_inner_x':hulls,'schedule':'Interlock: release; left leads right by two frames; both park; reverse. No passage until both are open.'}
    else:
        travel=D['Slide_X']['extras']['slide_x'];assert travel==1.532
        V=points(j,a,'Slide_X',True,exclude='Wheel_')+anchor
        C=cube(D['COL_Leaf'])+anchor
        H=cube(D['COL_Hanger'])+anchor
        assert V[:,2].min()>wallz
        stop=fixed[-1] if fixed[-1][:,0].max()<1 else fixed[0]
        assert C[:,0].min()>stop[:,0].max()
        zmin=float(min(V[:,2].min(),C[:,2].min()))
        section=mesh('Staves_07')
        wheelclear=1.
        for u in np.linspace(0,travel,767):
            for tag in ('A','B'):
                name='Wheel_'+tag+'_Z';wc=at(D[name])+anchor+[u,0,0]
                rad=D[name]['extras']['radius'];bottom=wc[1]-rad
                assert abs(bottom-2.445)<.000001 and abs(rad-.0625)<.000001
                assert wc[0]-rad>.067+anchor[0] and wc[0]+rad<3.138+anchor[0]
                wheelclear=min(wheelclear,float(2.583-wc[1]-rad))
            if u<=1.e-6 or abs(u/travel*10-round(u/travel*10))<1e-6:example.append([float(u),float(C[:,0].min()+u)])
        parked=V+[travel,0,0];pc=C+[travel,0,0];boxes.extend([pc,H+[travel,0,0]])
        assert pc[:,0].min()>2.25 and parked[:,0].min()>2.25
        assert parked[:,0].max()<3.185+anchor[0]
        traveldepth=max(float(V[:,2].max()),float(H[:,2].max()))
        access('Closed exterior',[1.17,1.25,-.44],pull('Out')+anchor)
        access('Closed interior',[1.17,1.25,.706],pull('In')+anchor)
        access('Parked interior only',[2.14,1.25,.77],pull('In')+anchor+[travel,0,0])
        park=anchor+pull('Out')+[travel,0,0]
        assert park[0]>2.25 and park[2]>.15
        result={'travel_x_m':travel,'samples':767,'wheel_radius_m':rad,'turns':travel/(2*math.pi*rad),'radial_top_gap_to_guide_m':wheelclear,'parked_face_x':rng(parked)[0][0],'parked_box_x':rng(pc)[0][0],'track_end_world_x':closed[:,0].max(),'extension_beyond_wal02_m':closed[:,0].max()-3,'closed_exterior_pull_at_park':park.tolist(),'restriction':'The exterior pull parks behind the solid right return of WAL-02 from the outside. Follow through the opening and use the inside pull; no through-wall use. Hanger and overhead track are one drive pair: ignore their intentional internal broad-box overlap. LOD2 omits upper guide strip.'}
    assert zmin>wallz
    # Stationary hold positions outside both swept sectors; do not insist on continuous manual grip.
    hold=[]
    for pos in ([1.5,-.44],[1.50,1.54] if twin else [1.5,.77]):
        if twin:
            d=min(math.dist(pos,q) for q in [(.667,.248),(2.333,.248)])-.35-.833
            if pos[1]<0:d=.156-(pos[1]+.35)
        else:
            d=.156-(pos[1]+.35) if pos[1]<0 else pos[1]-.35-.285
        assert d>.04
        hold.append(dict(xz=pos,margin=round(d,5)))
    result['hold_clear']=hold
    op=[]
    for name,w,h,d,y in [('Player',.7,1.83,.7,.915),('Basket envelope',.5,.4,.4,1.10)]:
        extra=1e4;zline=np.linspace(-2.,2.,161)
        for z in list(zline)+list(zline[::-1]):
            body=np.array([1.5,y,z])+corners*[w,h,d]
            for B in boxes:
                sep=np.maximum(body.min(0)-B.max(0),B.min(0)-body.max(0))
                assert np.any(sep>0),(k,name,z,sep)
                extra=min(extra,float(sep.max()))
        op.append(dict(id=name,checks=322,minimum_signed_axis_margin_m=round(extra,5)))
    return dict(id=k,lod=l,sha256={q.name:digest(q) for q in [f]+files},mounted_xyz=rng(closed),anchor=anchor.tolist(),leaf_core_xyz=rng(section),min_wall_z_gap_m=zmin-wallz,max_z=traveldepth,withdrawn_bolt_clear_m=release,min_knob_guide_x_m=min(bolt_check),bolt_probes=len(bolt_check),mechanism=result,shoulder_to_grip=reach,open_passage=op,aperture_m=[1.5,2.4],trace=example)
records=[]
for k in ['DOR-02','DOR-03']:
    for i in range(3):
        a=probe(k,i);records.append(a);print(k,i,a['mechanism'])
(T/'sweep.json').write_text(json.dumps(dict(notes='Coordinates: Atlas/world unless leaf_core_xyz, which is relative to Hinge anchor. Mechanism probes analytic and sampled, not integrated. Reach is shoulder-to-grip endpoint distance, not arm IK.',records=records),indent=2))
