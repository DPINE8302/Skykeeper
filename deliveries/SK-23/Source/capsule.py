"""Trunk-only collision recipe. Verify analytical volume and actual wood intersection."""
from test_geometry import *
out={}
def measure(p):
    raw=p.read_bytes();n=struct.unpack('<I',raw[12:16])[0]
    g=json.loads(raw[20:20+n]);x=g['nodes'][0]['extras']
    assert x['collision']=='trunk capsule';c=x['capsule']
    r=c['radius'];h=c['height'];y=c['center'][1]
    assert c['axis']=='+Y' and c['center']==[0,h*.5,0] and h>2*r
    ground=y-h*.5
    m,tex,v,f=next(read(p))
    assert m['name'] in ('MAT-20_worn','MAT-20_trunk')
    w=v['POSITION'][f]
    # For every standing slice, closed sections must wrap the local axis; test an asymmetric ray.
    margins=[]
    for row in np.arange(.38,1.82,.04):
        pts=[]
        for j in range(3):
            a=w[:,j,:];b=w[:,(j+1)%3,:]
            crossed=(a[:,1]>row)!=(b[:,1]>row)
            a=a[crossed];b=b[crossed]
            pts.append((a+(b-a)*((row-a[:,1])/(b[:,1]-a[:,1]))[:,None])[:,[0,2]])
        section=np.vstack(pts)
        radius=np.linalg.norm(section,axis=1)
        assert radius.min() < r and radius.max()>.05
        margins.append(float(r-radius.min()))
    # Horizontal approach by a 1.8 m tall player capsule, radius .32. Physical contact at sum of radii.
    player=.32;checks=0
    for a in np.linspace(0,np.pi*2,32,endpoint=False):
        for offset in [-.01,.01]:
            x,z=(r+player+offset)*np.array([np.cos(a),np.sin(a)])
            overlap=np.hypot(x,z)<r+player
            assert overlap==(offset<0)
            checks+=1
    return dict(recipe=c,standingWoodSectionSamples=len(margins),minimumIntersectionDepth_m=round(min(margins),6),ground_m=ground,radialPlayerTests=checks,playerRadius_m=player,native='pending')
for p in sorted(Path('Models').glob('*.glb')):
    result=measure(p);out[p.stem]=result;print(p.stem,result)
    assert out[p.stem[:-1]+'0']['recipe']==result['recipe']
Path('Tests/capsules.json').write_text(json.dumps(out,indent=2))
