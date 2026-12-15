"""CPU-only test stand: no world edits. Blender authoring XYZ (Z up)."""
from pathlib import Path
from math import *
import json
ANGLE=18;BREAK=2.45;EDGE=1.;LENGTH=27.6
def placements():
    for i,s in enumerate([-1,1]):
        for j in range(6):
            key='TRE-03' if (i+j)%2==0 else 'TRE-12'
            yield key,j//2,s*(4.72+.23*sin(j*1.78+i*.64)),-10.96+4.24*j+i*.76,.1*cos(i+.72)+(.61*j if j else .17)*s
def foot(x,z,side,theta):
    # Firmly pin the bottom 30 cm. Fade correction continuously; neutral above 1.25 m.
    w=max(0,min(1,(1.25-z)/.95));return z+side*x*tan(theta)*w*w*(3-2*w)
def audit():
    from test_geometry import read
    import numpy as np
    cache={};tests={};placementsTest=[];bounds=[]
    for p in sorted(Path('Models').glob('*.glb')):
        verts=[];uv=[];idx=[];first=0
        for m,img,attrs,f in read(p):
            vert=attrs['POSITION'][:,[0,2,1]]*[1,-1,1]
            verts.append(vert);uv.append(attrs['TEXCOORD_1']);idx.append(first+f);first+=len(vert)
        v=np.vstack(verts);w=np.vstack(uv);f=np.vstack(idx).astype(int)
        contacts=v[:,2]<1e-6;assert np.abs(w[contacts,0]).max()==0
        if 'TRE-12' in p.name:assert abs(w[:,0]).max()==0
        drymax=0;pad=.085*float(w[:,0].max())
        for t in range(24):
            shift=.085*w[:,0]*np.sin(2*pi*(w[:,1]+t/24))
            assert np.max(abs(shift[contacts]))==0
            drymax=max(drymax,float(np.max(abs(shift))))
        minZ=99;worst=1.
        def normal(u):
            d=u[f]
            cross=np.cross(d[:,1]-d[:,0],d[:,2]-d[:,0])
            return cross/np.linalg.norm(cross,axis=1)[:,None]
        for d in (-18,-9,0,9,18):
            u=v.copy();a=radians(d)
            u[:,2]=[foot(x,z,1,a) for x,y,z in u]
            delta=u[:,2]-tan(a)*u[:,0]
            assert abs(delta.min())<1e-6 and abs(delta[contacts]).max()<1e-6
            minZ=min(minZ,float(delta.min()))
            worst=min(worst,float((normal(u)*normal(v)).sum(1).min()))
        assert worst>0
        tests[p.stem]=dict(pinnedAtBase=int(contacts.sum()),peakGroundMotion_m=0,offlinePhases=24,peakDryRunSway_m=round(drymax,6),fullSwayPad_m=round(pad,6),slopeDegrees=[-18,-9,0,9,18],minimumFaceDotPostFit=round(worst,6),minimumGroundGap_m=round(minZ,7))
        cache[p.stem]=(v,pad,contacts)
    def gap(lo,hi,a,b):
        return float(np.linalg.norm(np.maximum(np.maximum(lo-b,a-hi),0)))
    boxes={'route':([-1,-13.8,-.12],[1,13.8,2.5]),'door':([-1,-1.4,-.12],[1,1.4,2.5]),'ladder':([1.22,-4.4,0],[2.02,-3.4,3.25])}
    for k,lod,x,y,q in placements():
        code=k+'_LOD'+str(lod);v,pad,contacts=cache[code]
        a=radians(ANGLE);s=1 if x>0 else -1;h=(abs(x)-BREAK)*tan(a)
        u=v@np.array([[cos(q),sin(q),0],[-sin(q),cos(q),0],[0,0,1]])
        u[:,2]=[foot(X,Z,s,a) for X,Y,Z in u]
        u+=np.array([x,y,h])
        delta=u[:,2]-(abs(u[:,0])-BREAK)*tan(a)
        assert abs(delta.min())<1e-6 and abs(delta[contacts]).max()<1e-6
        lo=u.min(0)-[pad,pad,0];hi=u.max(0)+[pad,pad,0]
        gaps={key:round(gap(lo[:2],hi[:2],np.array(b)[:2],np.array(t)[:2]),5) for key,(b,t) in boxes.items()}
        assert gaps['route']>=2 and min(gaps.values())>0,(code,gaps)
        bounds.append((lo,hi))
        placementsTest.append(dict(asset=code,root=[round(c,5) for c in (x,y,h)],yaw_rad=round(q,5),gaps_m=gaps))
    canopy=min(gap(a,b,c,d) for i,(a,b) in enumerate(bounds) for c,d in bounds[:i])
    assert canopy>0
    result=dict(instances=len(bounds),models=tests,stand='neutral Z-up authoring; local lower-tree fit only',slope=ANGLE,length_m=LENGTH,pathWidth_m=2,minimumWindPaddedGap_m={k:min(r['gaps_m'][k] for r in placementsTest) for k in boxes},minimumWindPaddedCrownGap_m=round(canopy,5),placements=placementsTest)
    Path('Tests/banks.json').write_text(json.dumps(result,indent=2))
    print('GAPS',result['minimumWindPaddedGap_m'],result['minimumWindPaddedCrownGap_m'])
    sweeps=[]
    for x in [-.64,0,.64]:
        for label,r,z0,z1 in [('body',.32,0,1.8),('eye',.075,1.545,1.695)]:
            lower=np.array([x-r,-13.2-r,z0]);upper=np.array([x+r,13.2+r,z1])
            free=min(gap(lo,hi,lower,upper) for lo,hi in bounds)
            assert free>0
            sweeps.append(dict(name=label,laneX=x,clearanceLowerBound_m=round(free,5)))
    Path('Tests/traversal.json').write_text(json.dumps(dict(approach='swept AABBs over entire 26.4 m incl radius at both ends against full-sway bounds',eyeRadius=.075,eyeHeight=1.62,bodyHeight=1.8,bodyRadius=.32,result=sweeps,engine='not tested'),indent=2))
if __name__=='__main__':audit()
