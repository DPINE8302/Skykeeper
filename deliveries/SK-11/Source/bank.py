"""Ground and path audit for the independent C1 understorey.
Coordinates below are authoring (X right, Y along the test path, Z up).
This is not a production location. Decks, a building and a ladder are NOT bundled.
"""
from math import pi,sin,cos,tan,radians
from pathlib import Path
import json
EDGE=1.0
BREAK=2.43
ANGLE=18
def placements():
    for i,sign in enumerate((-1,1)):
        for j in range(6):
            y=-5.5+2.38*j+i*.35
            x=4.08+.25*sin(3.1*j+i)
            yield 'FLR2-03',min(2,j//2),sign*x,y
            for n,dx in enumerate((3.38,3.78,4.29)):
                yield 'FLR2-04',min(2,j//2),sign*dx,y+(.69,-.51,1.17)[n]
            yield 'FLR2-04',min(2,j//2),sign*(3.39+.05*sin(j)),y-.14
def audit():
    from test_geometry import read
    import numpy as np
    tests={};cache={};card=[]
    for f in sorted(Path('Models').glob('*.glb')):
        arrays=[(m['name'],a) for m,tex,a,ind in read(f)]
        v=np.vstack([a['POSITION'][:,[0,2,1]]*[1,-1,1] for _,a in arrays])
        uv1=np.vstack([a['TEXCOORD_1'] for _,a in arrays])
        # Exact material base geometry must touch: a hanging leaf alone cannot satisfy the test.
        base=arrays[0]
        assert base[0] in ['MAT-17_cane','MAT-17_canes','MAT-19_mat']
        bv=base[1]['POSITION'];mask=bv[:,1]<=.00001
        assert mask.sum()>=20 and np.abs(base[1]['TEXCOORD_1'][mask,0]).max()==0
        ground=v[:,2]<=.00001;assert np.abs(uv1[ground,0]).max()==0
        # Dry-run only; actual URP motion remains an integration task.
        angles=[0,9,18,27]
        peak=0.;sd=1.
        for d in angles:
            a=radians(d);rx=np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
            dist=(v@rx.T)@rx[:,2];assert abs(dist.min())<1e-6
            sd=min(sd,float(dist.min()))
        amp=.035 if f.name.startswith('FLR2-03') else .012
        for t in range(24):
            shift=(uv1[:,0]*amp*np.sin((uv1[:,1]+t/24)*2*pi))
            assert abs(shift[ground]).max()==0
            peak=max(peak,float(abs(shift).max()))
        tests[f.stem]=dict(coreMaterial=base[0],corePinnedVertices=int(mask.sum()),allPinnedVertices=int(ground.sum()),bankDegrees=angles,bankMinDistance_m=round(sd,7),windDryRunPhases=24,peakLateralOffset_m=round(peak,6),peakGroundMotion_m=0)
        cache[f.stem]=(v,peak)
    # AABBs are conservative. Pad horizontally by the full measured wind amplitude.
    boxes={'door':(-1,1,3.5,6.4),'ladder':(1.22,2.02,-3.5,-2.5),'route':(-1,1,-8,9)}
    def gap(ax,bx,ay,by,rect):
        x,y,z,t=rect
        return float(np.hypot(max(0,ax-y,x-bx),max(0,ay-t,z-by)))
    for name,lod,x,y in placements():
        code=name+'_LOD'+str(lod);v,peak=cache[code]
        a=radians(ANGLE);sign=1 if x>0 else -1
        h=(abs(x)-BREAK)*tan(a)
        pts=np.column_stack([x+sign*(cos(a)*v[:,1]-sin(a)*v[:,2]),y-sign*v[:,0],h+sin(a)*v[:,1]+cos(a)*v[:,2]])
        sd=pts[:,2]-tan(a)*(np.abs(pts[:,0])-BREAK)
        assert abs(sd.min())<1e-5 and np.min(np.abs(pts[:,0]))>BREAK
        p=pts.min(0)-peak;q=pts.max(0)+peak
        gaps={k:round(gap(p[0],q[0],p[1],q[1],rect),5) for k,rect in boxes.items()}
        assert gaps['route']>=2 and min(gaps.values())>0,(code,x,y,gaps)
        card.append(dict(model=code,originXYZ=[round(u,5) for u in (x,y,h)],gaps_m=gaps))
    result=dict(frame='authoring, Z up; isolated proof only',slopeDegrees=ANGLE,bankStart_m=BREAK,pathWidth_m=EDGE*2,reservationsXY=boxes,minimumWindPaddedGap_m={key:min(q['gaps_m'][key] for q in card) for key in boxes},instances=len(card),models=tests,placements=card,unityStatus='not tested')
    Path('Tests/banks.json').write_text(json.dumps(result,indent=2))
    print(result['minimumWindPaddedGap_m'],result['instances'],tests)
if __name__=='__main__':audit()
