"""Dry-channel geometry checks. Relative geometry, no live site / Unity tests."""
from pathlib import Path
import bpy,math,json,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parents[1]
def xyz(p):return np.array([p.x,p.z,-p.y])
def native(p):return V((p[0],-p[2],p[1]))
def model(id,suffix="",folder=base/"models"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(folder/(id+suffix+'.glb')))
    objects=bpy.context.scene.objects
    Q=next(o for o in objects if o.type=='MESH')
    positions=[Q.matrix_world@v.co for v in Q.data.vertices]
    faces=[list(p.vertices)for p in Q.data.polygons]
    tree=BVHTree.FromPolygons(positions,faces,all_triangles=True)
    sockets={o.name:xyz(o.matrix_world.translation)for o in objects if o.name.startswith('SOCKET_')}
    return tree,sockets
def ray(b,p,v,d):
    q=b.ray_cast(native(p),native(v),d)
    return xyz(q[0]) if q[0] is not None else None
import hashlib,sys
prev=Path(sys.argv[sys.argv.index('--')+1]).resolve()
expected=['18794b34517ddb0094c7f30d7359764a2f05bf5a4450fdae84e8d7aaeff5d352',
          '84be587a9cd19650e88cd7426b53488dde65e0d9675ae79e4eb24cc81c8b7654',
          '1bc5d798f2dfcf40c63e9687696e3141d18068fefae0f95c4495c494b0b0067f',
          '554bccb34e50fe1ae8059c97efd0301e5fdc467c2aaf57d58662d63e1e4fa7b0']
def m(q):return np.round(q,6).tolist()
def panel(s,k,p):
    x,y,z=p
    return np.asarray([s*(1.65-z),y,k+s*x])
def local(s,k,p):
    x,y,z=p
    return np.asarray([s*(z-k),y,1.65-s*x])
panels=[(s,z)for s in [-1,1]for z in [-1.5,1.5]]
book={'coordinates':'Metres. Right-handed glTF, vertical Y, downstream +Z. Inspection only, no water or site.',
      'lip':[0,.12,0], 'sill':[0,0,-.55], 'lining':[dict(side=s,pivot=m(panel(s,z,(0,0,0))),degrees_about_Y=-90*s)for s,z in panels],
      'levels':{},'joins':[]}
for i,(name,suf) in enumerate([('LOD0',''),('LOD1','_LOD1'),('LOD2','_LOD2'),('Collision','_Collision')]):
    prior=prev/('BRG-07'+suf+'.glb')
    assert hashlib.sha256(prior.read_bytes()).hexdigest()==expected[i]
    sill,SS=model('BRG-07',suf,prev);lip,LS=model('BRG-11',suf);line,WS=model('BRG-12',suf)
    row={'comparison_glb_sha256':expected[i]}
    if not i:
        a=book['lip']+LS['SOCKET_INVERT_UP'];b=book['sill']+SS['SOCKET_INVERT_DOWN']
        assert np.linalg.norm(a-b)<1.e-6
        book['joins'].append(dict(type='Sill to lip',p=m(a)))
        for s in (-1,1):
            for key in ['COPING','SEAT','WET']:
                a=panel(s,-1.5,WS['SOCKET_'+key+('_R' if s==1 else '_L')])
                b=panel(s,1.5,WS['SOCKET_'+key+('_L' if s==1 else '_R')])
                assert np.linalg.norm(a-b)<1.e-6
                book['joins'].append(dict(type=key,p=m(a)))
        book['profile']={k:m(v+book['lip'])for k,v in LS.items()}
        access=panel(1,1.50,WS['SOCKET_REPAIR'])
        eye=np.array([2.335,1.60,1.])
        start=local(1,1.50,eye);end=local(1,1.50,access);hit=ray(line,start,end-start,1.1)
        assert hit is not None and np.linalg.norm(hit-end)<.002
        book['inspection']=dict(eye=m(eye),target=m(access),first_hit=m(panel(1,1.50,hit)))
    entry=[];step=[]
    for x in np.linspace(-.885,.885,178):
        a=ray(sill,(x,.8,.24995),(0,-1,0),.88)[1]
        b=ray(lip,(x,.8,-.29995),(0,-1,0),.88)[1]+.12
        entry.append(abs(a-b));step.append(.12+ray(lip,(x,.80,-.047),(0,-1,0),.6)[1]-b)
    assert max(entry)<.0021 and min(step)>.0798
    row['register']=dict(comparisons=len(entry),peak_inlet_delta_m=round(max(entry),6),rise_m=m([min(step),max(step)]))
    ray_count=0;below=0
    for x in np.linspace(-.885,.885,91):
        for y in np.linspace(.481,.506,8):
            assert ray(lip,(x,y-.12,-.401),(0,0,1),.801) is None
            ray_count+=1
        # Above the entry and below the controlled crown; a straight segment must meet the rising stone.
        for y in np.linspace(.401,.479,11):
            q=ray(lip,(x,y-.12,-.401),(0,0,1),.801)
            assert q is not None and q[2]<-.012
            below+=1
        for z in np.linspace(.302,.416,9):
            assert ray(lip,(x,.37,z),(0,-1,0),.5) is None
    row['crest']=dict(above_clear=ray_count,below_hit=below,release_clear=9*91,clear_width_m=1.77)
    # Bearings to dry flume boards. Both toes touch the lining inside face, not the outer edge.
    contact=0
    for s in (-1,1):
        for z in np.linspace(-.266,.171,41):
            for y in np.linspace(.266,.440,19):
                q=ray(lip,(1.61*s,y-.12,z),(-s,0,0),.4)
                l=local(s,1.5 if z>=0 else -1.5,(1.45*s,y,z))
                w=ray(line,l,(0,0,-1),.1)
                assert q is not None and abs(q[0]-1.5*s)<.0001 and w is not None and abs(w[2]-.15)<.0001,(i,s,y,z,q,w)
                contact+=1
    row['cheek_to_lining']=contact
    recess=[];dry=[]
    for y in np.linspace(.001,1.497,251):
        left=ray(line,(-1.49995,y,.27),(0,0,-1),.34)
        right=ray(line,(1.49995,y,.27),(0,0,-1),.34)
        assert left is not None and right is not None
        dry.append(abs(left[2]-right[2]))
        recess.extend([abs(.15-p[2])for p in [left,right]])
    assert max(dry)<.0001
    row['lining_joint']=dict(comparisons=len(dry),face_delta_m=round(max(dry),7),recess_from_plinth_m=round(max(recess),5))
    book['levels'][name]=row
tests=[]
for x in [2.335,3.36]:
    samples=[]
    for z in np.linspace(-3.25,3.25,651):
        gap=math.hypot(x-1.80,max(0,abs(z)-3))-.3
        to_reader=math.hypot(x-2.335,z-1.)-.60 if x!=2.335 else 100.
        margin=min(x-1.83,4.03-x)-.3
        assert min(gap,margin,to_reader)>.199
        samples.append([gap,to_reader,margin])
    a=np.asarray(samples).min(0)
    tests.append(dict(x=x,samples=len(samples),assembly_gap=round(a[0],5),reader_gap=round(a[1],5)if a[1]<1. else None,edge_gap=round(a[2],5)))
book['service']=dict(height=1.80,width=.60,strip_x=[1.83,4.03],z=[-3.25,3.25],paths=tests)
(base/'qa/Fit.json').write_text(json.dumps(book,indent=2)+'\n')
print('AUDIT',book['levels']['LOD0'],book['inspection'],book['service'])
