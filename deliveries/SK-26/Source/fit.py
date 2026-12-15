"""Reload complete section and test shoulders, seams and register, never a live scene."""
from pathlib import Path
import sys,bpy,math,hashlib,json
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from section import build,B,E,P
def vec(v):return [round(a,6) for a in (v.x,v.z,-v.y)]
def geo(oo):
    V=[];F=[]
    for o in oo:
        n=len(V);V.extend(o.matrix_world@v.co for v in o.data.vertices)
        F.extend(tuple(n+i for i in p.vertices) for p in o.data.polygons)
    return V,F
def extent(oo):
    V,F=geo(oo)
    return [[min(x),max(x)] for x in zip(*[vec(v) for v in V])]
def summary(values):
    return dict(n=len(values),min_mm=round(min(values)*1000,4),max_mm=round(max(values)*1000,4))
def ray(t,x,z,down):
    h=t.ray_cast(B((x,6.5 if down else -1.,z)),B((0,-1 if down else 1,0)),8.)[0]
    assert h is not None,(x,z,down)
    return h.z
def delta(a,b,x,z):
    return ray(a,x,z,True)-ray(b,x,z,False)
args=[Path(s).resolve() for s in sys.argv[sys.argv.index('--')+1:]];assert len(args)==4
atlas=json.loads((P/'Tests/Atlas.json').read_text())
original=args[3].parent/'Tests/fit.json'
assert original.is_file()
obj=json.loads(original.read_text())
assert hashlib.sha256(original.read_bytes()).hexdigest()=='e035ca6786ddef321bb7e389a21fbb99b3216374243948ee1d0f25493ac64a87'
assert len(obj['waypoints'])==25 and obj['levels'][0]['walk_m']==80.26
record=dict(previous_fit_sha256=hashlib.sha256(original.read_bytes()).hexdigest(),units='m unless labelled mm; positive overlap, negative lift',levels=[])
for level in range(3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    group,pose=build(level,args)
    stable=[key for key,sha in obj['model_sha256'].items() if key in pose['sources']]
    assert len(stable)>=7 and all(obj['model_sha256'][k]==pose['sources'][k] for k in stable)
    pose['matching_immutable_plan_sources']=stable
    def obs(*tags):return [o for name,items in group.items() if name in tags or name.split('.')[0] in tags for o in items]
    def bvh(*tags):return BVHTree.FromPolygons(*geo(obs(*tags)),all_triangles=True)
    run=bvh('run');wall=bvh('entry','rear');band=bvh('band.front','band.rear');rafter=bvh('rafter');king=bvh('truss')
    floor=bvh('floor');foot=bvh('front_foot','rear_foot');gable=bvh('gable')
    seating={'timber_to_roof':[],'heel_to_slot':[],'king_to_slot':[],'continuous_bed_to_wall':[],'king_to_roof':[],'top_land_to_field':[],'wall_to_plinth':[],'paving_to_plinth':[]}
    gaps={}
    for x in (.75,2.25):
        for u in (-.055,0,.055):
            for z in [.124+.01*j for j in range(287)]:
                for k in [z,6-z]:seating['timber_to_roof'].append(delta(rafter,run,x+u,k))
            for z in [-.188+.01*j for j in range(34)]:
                for k in [z,6-z]:seating['heel_to_slot'].append(delta(band,rafter,x+u,k))
    for x in [1.414,1.455,1.544,1.589]:
        for z in [.009+.01*j for j in range(14)]:
            for k in (z,6-z):seating['king_to_slot'].append(delta(band,king,x,k))
        for z in [.199+.01*j for j in range(279)]:
            for k in (z,6-z):seating['king_to_roof'].append(delta(king,run,x,k))
    for x in [j*.01+.017 for j in range(297)]:
        for z in [-.06,.054]:
            for k in [z,6-z]:seating['continuous_bed_to_wall'].append(delta(wall,band,x,k))
        if all(abs(x-x0)>w for x0,w in [(.75,.103),(2.25,.103),(1.50,.129)]):
            for z in [.018,.05,.091]:
                for k in (z,6-z):seating['top_land_to_field'].append(delta(band,run,x,k))
        for k in (-.05,6.05):
            if k<0 and .74<x<2.26:continue
            seating['wall_to_plinth'].append(delta(foot,wall,x,k))
        for k in (.09,5.91):seating['paving_to_plinth'].append(delta(foot,floor,x,k))
    for j in range(2):
        A=extent(obs('rafter.A'+str(j)));B0=extent(obs('rafter.B'+str(j)))
        gaps['crest_'+str(j)]=round((B0[2][0]-A[2][1])*1000,5)
        assert abs(gaps['crest_'+str(j)]-1)<.01
    # Measure every triangle corner against the pockets, not just the theoretical timber width.
    for i,x in enumerate((.75,2.25)):
        vertices,_=geo(obs('rafter.A'+str(i)))
        heel=[p.x for p in vertices if -.301 < -p.y < .15]
        gaps['heel_side_'+str(i)]=[round(1000*d,5) for d in [min(heel)-(x-.103),x+.103-max(heel)]]
        assert min(gaps['heel_side_'+str(i)])>2.98
    end1=extent(obs('band.end0'));end2=extent(obs('band.end1'))
    seams=[end2[2][0]-end1[2][1]]+[end2[i][j]-end1[i][j] for i in [0,1] for j in [0,1]]
    gaps['end_join']=summary(seams)
    # Cross a continuous projected strip through both end mouldings including the transverse joint.
    endB=bvh('band.end0','band.end1');end_witness=[]
    for x in [-.264,-.15,-.031]:
        for z in [3.0-.0001,3.,3.0+.0001]:
            end_witness.append(ray(endB,x,z,True))
    gaps['end_joint_top_delta']=summary([v-E for v in end_witness])
    assert abs(max(end_witness)-min(end_witness))<1e-5
    assert max(abs(x) for x in seams)<1e-5
    seating['gable_return_on_blind_stones']=[]
    for x in [-.248,-.15,-.053]:
        for z in [.677,.751,.814,1.44,1.5,1.56,2.183,2.25,2.308]:
            for u in [z,z+3.]:seating['gable_return_on_blind_stones'].append(delta(endB,gable,x,u))
    assert len([o for o in bpy.data.objects if o.name.startswith('OPT_BlindSlots')])==2
    assert len([o for o in bpy.data.objects if o.name.startswith('COL_Blind')])==6
    residuals={n:summary(v) for n,v in seating.items()}
    for name,v in seating.items():
        limit=.00011 if name=='continuous_bed_to_wall' else .00001
        assert max(abs(i) for i in v)<limit,(name,summary(v))
    peak=extent(obs('ridge'))[1][1];low=extent(obs('rafter','truss','band'))[1][0]
    print('SEAT',level,residuals,gaps,'peak',peak,'low',low,flush=True)
    assert abs(peak-5.4)<1.e-5 and low>3.18
    # Check actual front threshold at two candidate consumers. Site offsets are reversible QA only.
    reg={}
    threshold=bpy.data.objects['SOCKET_Threshold']
    tp=threshold.matrix_world.translation.copy()
    for site in atlas['buildings']:
        x=site['doorX'];world=B((site['doorXZ'][0],site['y'],site['doorXZ'][1]))
        off=B((x-1.5,0,0));rot=Matrix.Rotation(math.radians(site['yawIn']),3,'Z')
        shift=world-rot@B((x,0,0))
        measured=shift+rot@(tp+off);dist=math.dist(vec(measured),(site['doorXZ'][0],site['y'],site['doorXZ'][1]))
        assert dist<.001 and site['height']==5.4 and site['wallHeight']==3.6
        op=[]
        for _,_,u,v in site['openings']:
            w=shift+rot@B((u,0,v));back=rot.inverted()@(w-shift)
            op.append(dict(local_XZ=[u,v],world=vec(w),inverse_error_m=(back-B((u,0,v))).length))
        assert max(p['inverse_error_m'] for p in op)<.001
        if site['id']=='L-02':
            assert obj['geometry']['anchor']['local_door']==[x,0.,0.]
            assert tuple(obj['geometry']['anchor']['expected'])==tuple([site['doorXZ'][0],site['y'],site['doorXZ'][1]])
        reg[site['id']]=dict(width=site['width'],depth=site['depth'],front_bay_x=x-1.5,actual_world=vec(measured),error_m=dist,portal_math_only=op)
    record['levels'].append(dict(lod=level,interfaces=residuals,gaps_mm=gaps,peak_m=peak,lowest_new_stack_m=low,registration=reg,section=pose))
(P/'Tests/fit.json').write_text(json.dumps(record,indent=2))

