"""Forensic check of actual exported grain-head sockets under reference wind."""
from pathlib import Path
from test_geometry import *
out={}
for lod in (0,1):
    code=f'FLR2-09_LOD{lod}'
    parts={m['name']:a for m,t,a,f in read(Path('Models')/(code+'.glb'))}
    stem=parts['MAT-16_culm'];heads=parts['MAT-16_ear'];leaves=parts['MAT-16_blade']
    count=(60,40)[lod];n=(12,6)[lod];k=(12,8)[lod];sides=2-lod
    def pos(part,phase):
        offset=part['TEXCOORD_1']
        p=part['POSITION'].astype(float)
        p[:,0]+=np.sin((phase+offset[:,1])*2*np.pi)*offset[:,0]*.057
        return p
    A=stem['POSITION'].reshape(count,n,3)
    B=heads['POSITION'].reshape(count,sides,k,3)
    assert len(np.unique(np.round(A[:,:2].mean(1),5),axis=0))==count
    error=0
    for phase in range(24):
        a=pos(stem,phase/24).reshape(count,n,3)[:,-2:].mean(1)
        b=pos(heads,phase/24).reshape(count,sides,k,3)[:,:,:2].mean(2)
        err=np.linalg.norm(a[:,None]-b,axis=-1).max()
        assert err<1e-6
        error=max(error,float(err))
    near=A[:,-2:].mean(1)
    out[code]=dict(uniqueStemBases=count,headsPerStem=1,cutoutPlanesPerHead=sides,independentStalkHeights_m=[round(float(v),4) for v in near[:,1]],windPhases=24,maximumAnimatedSocketDrift_m=round(error,10),runtime='not tested')
    print(code,count,'stems, maximum simulated socket error',error)
Path('Tests/attachments.json').write_text(json.dumps(out,indent=2))
