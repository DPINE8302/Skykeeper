"""A temporary river edge, not a connection between the C1 and C5 sites.
All coordinates are authoring Z-up metres. Test pilots only, no runtime edits.
"""
from math import *
import json
from pathlib import Path
ANGLE=18;BREAK=2.56;WIDTH=2.;LENGTH=36;WET=4.41
WATER=-(WET-BREAK)*tan(radians(ANGLE))
def placements():
    # A broad crown to the uphill left. Broken ribbons of stems along the right.
    for j in range(3):
        yield 'TRE-06',j,-8.52+.16*sin(j),-11.24+j*11.27,[-.18,.23,-.118][j]
        for i in range(4):
            yield 'FLR2-05',j,WET+.088+.065*sin(i+j*1.45),-12.54+j*11.25+i*1.25,.14+.46*i+.75*j
def height(x):return -(x-copysign(BREAK,x))*tan(radians(ANGLE))
def foot(x,z,theta):
    w=max(0,min(1,(1.66-z)/1.27));return z-x*tan(theta)*w*w*(3-2*w)
def audit():
    from test_geometry import read
    import numpy as np
    cache={};tests={};checks=[];bounds=[];cap=[];waterline=[]
    def deform(v,ang,tree):
        u=v.copy()
        if tree:u[:,2]=[foot(x,z,ang) for x,y,z in v]
        else:
            u[:,0]=v[:,0]*cos(ang)+v[:,2]*sin(ang)
            u[:,2]=v[:,2]*cos(ang)-v[:,0]*sin(ang)
        return u
    for p in sorted(Path('Models').glob('*.glb')):
        verts=[];uv=[];idx=[];first=0;tree=p.name.startswith('TRE')
        for m,img,attrs,f in read(p):
            vert=attrs['POSITION'][:,[0,2,1]]*[1,-1,1]
            verts.append(vert);uv.append(attrs['TEXCOORD_1']);idx.append(first+f);first+=len(vert)
        v=np.vstack(verts);w=np.vstack(uv);f=np.vstack(idx).astype(int)
        contacts=v[:,2]<1e-6;assert np.abs(w[contacts,0]).max()==0
        amp=.085 if tree else .065
        drymax=0;pad=amp*float(w[:,0].max())
        for t in range(24):
            shift=amp*w[:,0]*np.sin(2*pi*(w[:,1]+t/24))
            assert np.max(abs(shift[contacts]))==0
            drymax=max(drymax,float(np.max(abs(shift))))
        minZ=99;worst=1.
        def normal(u):
            d=u[f];cross=np.cross(d[:,1]-d[:,0],d[:,2]-d[:,0])
            return cross/np.linalg.norm(cross,axis=1)[:,None]
        for d in (-18,-9,0,9,18):
            a=radians(d);u=deform(v,a,tree)
            delta=u[:,2]+tan(a)*u[:,0]
            assert abs(delta.min())<1e-6 and abs(delta[contacts]).max()<1e-6,(p,d,delta.min())
            minZ=min(minZ,float(delta.min()))
            worst=min(worst,float((normal(u)*normal(v)).sum(1).min()))
        assert worst>0
        tests[p.stem]=dict(pinnedAtBase=int(contacts.sum()),peakGroundMotion_m=0,offlinePhases=24,peakDryRunSway_m=round(drymax,6),fullSwayPad_m=round(pad,6),slopeDegrees=[-18,-9,0,9,18],minimumFaceDotPostFit=round(worst,6),minimumGroundGap_m=round(minZ,7))
        cache[p.stem]=(v,pad,contacts)
    def gap(lo,hi,a,b):
        return float(np.linalg.norm(np.maximum(np.maximum(lo-b,a-hi),0)))
    boxes={'route':([-1,-18],[1,18]),'door':([-1,-1.4],[1,1.4]),'ladder':([1.22,-4.4],[2.02,-3.4])}
    for k,lod,x,y,q in placements():
        code=k+'_LOD'+str(lod);v,pad,contacts=cache[code]
        a=radians(ANGLE);h=height(x);tree=k.startswith('TRE')
        u=v@np.array([[cos(q),sin(q),0],[-sin(q),cos(q),0],[0,0,1]])
        u=deform(u,a,tree)
        u+=np.array([x,y,h])
        delta=u[:,2]+(u[:,0]-copysign(BREAK,x))*tan(a)
        assert abs(delta.min())<1e-6 and abs(delta[contacts]).max()<1e-6,(code,delta.min())
        lo=u.min(0)-[pad,pad,0];hi=u.max(0)+[pad,pad,0]
        gaps={key:round(gap(lo[:2],hi[:2],np.array(b),np.array(t)),5) for key,(b,t) in boxes.items()}
        assert gaps['route']>=2 and min(gaps.values())>0,(code,gaps)
        bounds.append((lo,hi));checks.append(dict(asset=code,root=[round(c,5) for c in (x,y,h)],yaw_rad=round(q,5),gaps_m=gaps))
        if tree:cap.append((lo,hi));assert hi[0]<-BREAK
        else:
            assert lo[0]>BREAK and h<WATER and u[:,2].max()>WATER
            dz=u[contacts,2]-WATER
            assert dz.min()<0<dz.max()
            # Full floating-point triangle test, using the actual export indices.
            local=[]
            for m,img,attrs,f in read(Path('Models',code+'.glb')):
                vs=attrs['POSITION'][:,[0,2,1]]*[1,-1,1]
                us=deform(vs@np.array([[cos(q),sin(q),0],[-sin(q),cos(q),0],[0,0,1]]),a,False)
                tri=us[f,2]+h-WATER
                local.append(int(np.sum((tri.min(1)<0)&(tri.max(1)>0))))
            assert sum(local)>0
            waterline.append(dict(model=code,originSubmerged_m=round(WATER-h,5),minContactHeight_m=round(float(dz.min()),6),maxContactHeight_m=round(float(dz.max()),6),crossingTriangles=sum(local)))
    canopy=min(gap(a,b,c,d) for i,(a,b) in enumerate(cap) for c,d in cap[:i])
    assert canopy>0
    result=dict(instances=len(bounds),models=tests,stand='neutral Z-up authoring; upright tree foot fit, reed tilt on slope',slope=ANGLE,length_m=LENGTH,pathWidth_m=2,minimumWindPaddedGap_m={k:min(r['gaps_m'][k] for r in checks) for k in boxes},minimumWindPaddedCrownGap_m=round(canopy,5),placements=checks)
    Path('Tests/banks.json').write_text(json.dumps(result,indent=2))
    Path('Tests/shore.json').write_text(json.dumps(dict(level_m=WATER,edgeX=WET,understorey=waterline,fullTrianglesIncludingCutouts=True,waterSimulation='none'),indent=2))
    print('GAPS',result['minimumWindPaddedGap_m'],result['minimumWindPaddedCrownGap_m'])
    sweeps=[]
    for x in [-.64,0,.64]:
        for label,r,z0,z1 in [('body',.32,0,1.8),('eye',.075,1.545,1.695)]:
            lower=np.array([x-r,-17.2-r,z0]);upper=np.array([x+r,17.2+r,z1])
            free=min(gap(lo,hi,lower,upper) for lo,hi in bounds)
            assert free>0
            sweeps.append(dict(name=label,laneX=x,clearanceLowerBound_m=round(free,5)))
    Path('Tests/traversal.json').write_text(json.dumps(dict(approach='swept AABBs over entire 34.4 m incl radius at both ends against full-sway bounds',eyeRadius=.075,eyeHeight=1.62,bodyHeight=1.8,bodyRadius=.32,result=sweeps,engine='not tested'),indent=2))
if __name__=='__main__':audit()
