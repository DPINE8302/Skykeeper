"""Conservative separation proof for each rigid pair under a pure +Z translation between nested and extended stops. Uses NumPy, no DCC."""
import os,struct,json,hashlib
import numpy as np
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
def coords(n):
    a=doc['accessors'][n];v=doc['bufferViews'][a['bufferView']]
    idx=v.get('byteOffset',0)+a.get('byteOffset',0)
    fmt=struct.Struct('<'+{5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']]*{'VEC2':2,'VEC3':3,'SCALAR':1}[a['type']])
    return [fmt.unpack_from(raw,idx+i*v.get('byteStride',fmt.size)) for i in range(a['count'])]

def tests(A,B,zmin,zmax):
    tol=1.e-7
    # Every moving triangle remains inside its projected XY footprint and sweeps this z interval.
    lo,hi=A.min(1),A.max(1)
    bl,bh=B.min(1),B.max(1);bl[:,2]+=zmin;bh[:,2]+=zmax
    groups=[]
    for ix in range(0,len(A),128):
        hit=np.ones((min(128,len(A)-ix),len(B)),dtype=bool)
        for k in (0,1,2):
            hit&=lo[ix:ix+128,k,None]<bh[:,k]+tol
            hit&=hi[ix:ix+128,k,None]>bl[:,k]-tol
        i,j=np.nonzero(hit)
        groups.append(np.stack((i+ix,j),axis=-1))
    unresolved=np.concatenate(groups);initial=len(unresolved)
    tests=['A-xy','B-xy','A-normal','B-normal','edge-cross']
    counts={}
    best=None
    for t in tests:
        if not len(unresolved):break
        survivors=[]
        for k in range(0,len(unresolved),8192):
            ix=unresolved[k:k+8192]
            P=A[ix[:,0]];Q=B[ix[:,1]]
            T=P if t[0]=='A' else Q
            def edges(a):return np.roll(a,1,axis=1)-a
            if t.endswith('-xy'):
                axes=np.cross(edges(T),np.array([0,0,1.]))
            elif t.endswith('-normal'):
                axes=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,None,:]
            else:axes=np.cross(edges(P)[:,:,None,:],edges(Q)[:,None,:,:]).reshape((len(ix),9,3))
            norm=np.linalg.norm(axes,axis=-1)
            axes/=np.maximum(1e-20,norm)[:,:,None]
            ap=np.einsum('nij,nkj->nik',axes,P);bp=np.einsum('nij,nkj->nik',axes,Q)
            p=axes[:,:,2]*zmin;q=axes[:,:,2]*zmax
            gap=np.maximum(ap.min(-1)-bp.max(-1)-np.maximum(p,q),bp.min(-1)+np.minimum(p,q)-ap.max(-1))
            v=gap.max(-1)
            if np.any(v>tol):
                margin=float(v[v>tol].min())
                best=margin if best is None else min(best,margin)
            survivors.append(ix[v<=tol])
        new=np.concatenate(survivors)
        counts[t]=len(unresolved)-len(new)
        unresolved=new
    return {'z_relative_m':[zmin,zmax],'pairs':len(A)*len(B),'AABB_culled':len(A)*len(B)-initial,'axis_culled':counts,'unresolved':len(unresolved),'tolerance_m':tol,'smallest_used_non_AABB_separation_m':best}
report={'method':'Each rendered triangle pair must be separated by at least one axis over the entire relative translation interval. Synchronized axial tracks only. This is not a structural or controller simulation.'}
fit=json.loads(Path('qa/fit.json').read_bytes())
for file in sorted(Path('exports').glob('*_LOD*.glb')):
    b=file.read_bytes();tag=file.name[:6]
    assert hashlib.sha256(b).hexdigest()==fit['dependencies'][file.name]
    n=struct.unpack_from('<I',b,12)[0];doc=json.loads(b[20:20+n]);raw=b[28+n:]
    triangles=[]
    for stage in ['Foot','Reach','Tongue']:
        mesh=next(m for m in doc['meshes'] if stage+'Body' in m['name'])
        triangles.append(np.concatenate([np.asarray(coords(p['attributes']['POSITION']),float)[np.asarray(coords(p['indices'])).reshape(-1,3)] for p in mesh['primitives']]))
    motion=Path('exports/'+tag+'_Motion.glb').read_bytes()
    assert hashlib.sha256(motion).hexdigest()==fit['dependencies'][tag+'_Motion.glb']
    n=struct.unpack_from('<I',motion,12)[0];doc=json.loads(motion[20:20+n]);raw=motion[28+n:]
    anim=doc['animations'][0];roots={'Foot':np.zeros(61)}
    time=None
    for ch in anim['channels']:
        sampler=anim['samplers'][ch['sampler']]
        assert sampler.get('interpolation','LINEAR')=='LINEAR'
        seconds=np.asarray(coords(sampler['input']))
        if time is not None:assert np.array_equal(time,seconds)
        time=seconds
        values=np.asarray(coords(sampler['output']))
        assert np.max(np.abs(values[:,:2]))<1.e-9
        roots[doc['nodes'][ch['target']['node']]['name'].split('_')[-1]]=values[:,2]
    result=report[file.name]={}
    for i,j in [(0,1),(1,2),(0,2)]:
        a=['Foot','Reach','Tongue'][i];b=['Foot','Reach','Tongue'][j]
        track=roots[b]-roots[a]
        result[a+'_'+b]=tests(triangles[i],triangles[j],float(track.min()),float(track.max()))
    print(file,[x['unresolved'] for x in result.values()])
Path('qa/travel.json').write_text(json.dumps(report,indent=2))

