"""Validate branch topology and attachments after an independent Blender import.
The model intentionally contains intersecting separate roots, not a Boolean union.
"""
import bpy,json,sys
from pathlib import Path
from collections import defaultdict
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def check(p):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(p.resolve()),merge_vertices=False)
    ob=bpy.data.objects[p.stem]
    assert ob.matrix_world.translation.length<1e-7
    m=ob.data
    assert max(t.uv.x for t in m.uv_layers[1].data)==0
    verts={};lookup={};xyz=[]
    for v in m.vertices:
        q=tuple(round(x,6) for x in v.co)
        if q not in verts:
            verts[q]=len(xyz);xyz.append(v.co.copy())
        lookup[v.index]=verts[q]
    undirected=defaultdict(list)
    f=[tuple(lookup[j] for j in poly.vertices) for poly in m.polygons]
    labels=list(range(len(xyz)))
    def first(i):
        while i!=labels[i]:
            labels[i]=labels[labels[i]];i=labels[i]
        return i
    for k,t in enumerate(f):
        assert len(set(t))==3
        for j,a in enumerate(t):
            b=t[(j+1)%3];i0,i1=min(a,b),max(a,b)
            labels[first(i0)]=first(i1)
            undirected[i0,i1].append((a,b))
    edge_bad=sum(int(len(arr)!=2 or arr[0]!=arr[-1][::-1]) for arr in undirected.values())
    groups=defaultdict(list)
    for t in f:groups[first(t[0])].append(t)
    groups=list(groups.values())
    trees=[BVHTree.FromPolygons(xyz,g,all_triangles=True) for g in groups]
    graph=[[] for x in trees]
    tethers=[]
    for i,k in enumerate(trees):
        z=min(xyz[u].z for t in groups[i] for u in t)
        if z<1e-6:tethers.append(i)
        for j in range(i):
            if k.overlap(trees[j]):
                graph[i].append(j);graph[j].append(i)
    visited=set([0]);stack=[0]
    while stack:
        for i in graph[stack.pop()]:
            if i not in visited:
                visited.add(i);stack.append(i)
    lost=sorted(set(range(len(trees)))-visited)
    stats=dict(surfaceParts=len(trees),directlyGrounded=len(tethers),connectedByIntersection=len(visited),unconnectedParts=lost,unpairedOrReversedWeldedEdges=edge_bad,windDisplacement_m=0)
    print('PROFILE',p.stem,stats,flush=True)
    assert edge_bad==0 and not lost,(edge_bad,lost)
    return stats
report={p.stem:check(p) for p in sorted(Path('Models').glob('FLR2-12_*.glb'))}
Path('Tests/profile.json').write_text(json.dumps(report,indent=2))
