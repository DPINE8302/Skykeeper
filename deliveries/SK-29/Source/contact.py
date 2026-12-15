"""Validate branch topology and attachments after an independent Blender import.
The model intentionally contains intersecting separate forms, not a Boolean union.
"""
import bpy,json,sys
from pathlib import Path
from collections import defaultdict
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def check(p,phase=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(p.resolve()),merge_vertices=False)
    ob=bpy.data.objects[p.stem]
    assert ob.matrix_world.translation.length<1e-7
    m=ob.data
    if phase is not None:
        from math import sin,tau
        tested=set()
        for key,l in enumerate(m.loops):
            uv=m.uv_layers[1].data[key].uv
            if l.vertex_index in tested:continue
            tested.add(l.vertex_index)
            v=m.vertices[l.vertex_index]
            offset=(.065 if 'FLR2-' in p.name else .085)*uv.x*sin((1-uv.y+phase)*tau)
            if v.co.z<.00001:assert abs(offset)<1e-7
            v.co.x+=offset
        m.update()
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
    fringe=set()
    for k,t in enumerate(f):
        isleaf=any(name in m.materials[m.polygons[k].material_index].name for name in ['drape','flag','iris','bundle','far'])
        assert len(set(t))==3
        for j,a in enumerate(t):
            b=t[(j+1)%3];i0,i1=min(a,b),max(a,b)
            labels[first(i0)]=first(i1)
            undirected[i0,i1].append((a,b))
            if isleaf:fringe.add((i0,i1))
    edge_bad=sum(int(len(arr)!=2 or arr[0]!=arr[-1][::-1]) for e,arr in undirected.items() if e not in fringe)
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
    visited=set(tethers);stack=list(tethers)
    while stack:
        for i in graph[stack.pop()]:
            if i not in visited:
                visited.add(i);stack.append(i)
    lost=sorted(set(range(len(trees)))-visited)
    stats=dict(surfaceParts=len(trees),directlyGrounded=len(tethers),connectedByIntersection=len(visited),unconnectedParts=lost,unpairedOrReversedOpaqueWeldedEdges=edge_bad,excludedCutoutEdges=len(fringe))
    print('PROFILE',p.stem,stats,flush=True)
    if phase is None:assert edge_bad==0 and not lost,(edge_bad,lost)
    return stats
if __name__=='__main__':
    report={p.stem:check(p) for p in sorted(Path('Models').glob('*_LOD?.glb'))}
    Path('Tests/profile.json').write_text(json.dumps(report,indent=2))
