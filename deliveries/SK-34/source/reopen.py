"""Verify packed authoring documents and a connected bearing graph per nested LOD."""
import bpy,bmesh,json,sys
from mathutils.bvhtree import BVHTree
from pathlib import Path
base=Path(__file__).resolve().parent.parent
key=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=str(base/('source/'+key+'.blend')),load_ui=False)
q=dict(id=key,editor=bpy.app.version_string,packed=[],lod={})
for im in bpy.data.images:
    if im.type=='IMAGE':
        assert im.packed_file and im.size[0]==2048
        q['packed'].append(im.name)
assert len(q['packed'])==3
for lod in [0,1,2]:
    grp=bpy.data.objects[key+'_LOD'+str(lod)]
    n=0;tris=0;trees={};link={};contacts=set()
    for m in grp.children_recursive:
        if m.type!='MESH':continue
        bm=bmesh.new();bm.from_mesh(m.data)
        assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0
        n+=1;tris+=sum(len(f.verts)-2 for f in bm.faces)
        bm.transform(m.matrix_world)
        trees[m.name]=BVHTree.FromBMesh(bm,epsilon=1e-5)
        if min(v.co.z for v in bm.verts)<.00001:contacts.add(m.name)
        bm.free()
        link[m.name]=set()
        for k,t in trees.items():
            if k!=m.name and t.overlap(trees[m.name]):
                link[k].add(m.name);link[m.name].add(k)
    seen=set(contacts)
    while True:
        extra=set().union(*(link[k]for k in seen))-seen
        if not extra:break
        seen.update(extra)
    disconnected=sorted(set(link)-seen)
    q['lod'][lod]={'closed_editable_members':n,'triangles':tris,'ground':sorted(contacts),'reachable_by_triangle_contact':len(seen),'detached':disconnected}
    print('AUDIT',lod,len(seen),n,'FREE',disconnected)
    assert tris==json.loads((base/'qa'/f'{key}.json').read_text())[f'LOD{lod}']['triangles']
(base/'qa'/f'{key}-source.json').write_text(json.dumps(q,indent=2)+'\n')
assert all(not t['detached'] for t in q['lod'].values())
