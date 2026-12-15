"""Horizontal approach outside soft foliage. Authoring-space probes, not a physics collider.
For each full triangle, clip to standing and eye slabs before projecting radial extents.
"""
from test_geometry import read,np,Path,json
def clip(points,y,sign):
    out=[]
    for a,b in zip(points,points[1:]+points[:1]):
        A=(a[1]-y)*sign>=0
        B=(b[1]-y)*sign>=0
        if A:out.append(a)
        if A!=B:out.append(a+(b-a)*(y-a[1])/(b[1]-a[1]))
    return out
def measure(p):
    out={}
    for m,tex,attrs,idx in read(p):
        xyz=attrs['POSITION'].astype(float)
        mask=attrs['TEXCOORD_1'][:,0]
        results={}
        for low,high,radius,category in [(0.,1.80,.32,'body'),(1.545,1.695,.075,'eye')]:
            rings=[]
            for f in idx:
                tri=[xyz[i] for i in f]
                pts=clip(clip(tri,low,+1),high,-1)
                if not pts:continue
                pad=.085*float(mask[f].max())
                rings.extend((q[[0,2]],pad) for q in pts)
            if not rings:
                results[category]=dict(intersectsSlab=False);continue
            dirs=np.linspace(0.,np.pi*2,16,endpoint=False)
            q=np.array([a for a,b in rings]);pad=np.array([b for a,b in rings])
            limit=np.linalg.norm(q,axis=1)+pad+radius
            radial=(q@np.array([np.cos(dirs),np.sin(dirs)])+pad[:,None]+radius).max(0)
            results[category]=dict(intersectsSlab=True,omnidirectionalVisualSetback_m=float(np.ceil(limit.max()*1000)/1000),directionalUpperBounds_m=list(np.ceil(radial*1000)/1000))
        out[m['name']]=results
    return out
data={p.stem:measure(p) for p in sorted(Path('Models').glob('*.glb'))}
report=dict(note='Conservative player centre distances to avoid touching any triangle, including full leaf cards. Flat planted base. Includes full wind. No slope or native physics. Direction begins +X, increments of 22.5 degrees toward +Z in glTF frame. These are visual distances only, NOT collider dimensions.',bounds=data)
Path('Tests/approach.json').write_text(json.dumps(report,indent=2))
for k,v in data.items():
    print(k,{key:max(d[part].get('omnidirectionalVisualSetback_m',0) for d in v.values()) for key,part in [('body','body'),('eye','eye')]})
