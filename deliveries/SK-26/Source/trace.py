"""Intersect actual imported LOD0 triangle edges with the named cut planes for review."""
from pathlib import Path
import sys,bpy,math,hashlib,json
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
from section import build,B,E,P
args=[Path(s).resolve() for s in sys.argv[sys.argv.index('--')+1:]]
bpy.ops.wm.read_factory_settings(use_empty=True)
group,pose=build(0,args)
def clip(name,obj,axis,value):
    xyz=[o for o in (obj.matrix_world@v.co for v in obj.data.vertices)]
    if min(p[axis] for p in xyz)>value or max(p[axis] for p in xyz)<value:return []
    def pt(q):return (round((-q.y if axis==0 else q.x),6),round(q.z,6))
    roads=defaultdict(list)
    for f in obj.data.polygons:
        vs=[xyz[i] for i in f.vertices];hits=[]
        if max(v.z for v in vs)<2.8:continue
        for u,v in zip(vs,vs[1:]+vs[:1]):
            if (u[axis]<value)!=(v[axis]<value):hits.append(pt(u+(v-u)*((value-u[axis])/(v[axis]-u[axis]))))
        if len(hits)==2 and hits[0]!=hits[1]:
            a,b=hits;roads[a].append(b);roads[b].append(a)
    paths=[]
    while roads:
        p=next(iter(roads));path=[p]
        while p in roads:
            v=roads[p].pop()
            if not roads[p]:del roads[p]
            roads[v].remove(p)
            if not roads[v]:del roads[v]
            path.append(v);p=v
            if p==path[0]:break
        paths.append([name.split('.')[0],path])
    return paths
cuts={}
for key,axis,d in [('timber',0,.75411),('king',0,1.4521),('slot',1,-.0253)]:
    cuts[key]=[segment for name,oo in group.items() for obj in oo for segment in clip(name,obj,axis,d)]
print("PROFILES",[(k,len(v)) for k,v in cuts.items()],flush=True)
(P/'Tests'/'cut.json').write_text(json.dumps(cuts,separators=(',',':')))

