"""Reopen saved editable source in a clean Blender process."""
import bpy,bmesh,json
from pathlib import Path
root=Path(__file__).resolve().parent.parent
key='QUA-04';bpy.ops.wm.open_mainfile(filepath=str(root/'source'/(key+'.blend')),load_ui=False)
report={'editor':bpy.app.version_string,'packed_images':[], 'tiers':{}}
for im in bpy.data.images:
    if im.type=='IMAGE':
        assert im.packed_file and im.size[0] in [512,1024]
        report['packed_images'].append([im.name,list(im.size)])
assert len(report['packed_images'])==4
for tier in [0,1,2]:
    objects=bpy.data.objects[key+f'_LOD{tier}'].children
    n=0;vol=0
    for ob in objects:
        assert ob.type=='MESH'
        bm=bmesh.new();bm.from_mesh(ob.data)
        assert all(e.is_manifold for e in bm.edges)
        volume=bm.calc_volume(signed=True);assert volume>1e-9
        vol+=volume;n+=sum(len(f.verts)-2 for f in bm.faces);bm.free()
    assert n==[9484,1988,504][tier]
    report['tiers'][str(tier)]={'closed_members':len(objects),'triangles':n,'sum_component_volumes_with_joint_overlaps_m3':round(vol,5)}
report['collision_nodes']=len(bpy.data.objects['COLLISION_'+key].children)
report['sockets']=len([o for o in bpy.data.objects if o.name.startswith('SOCKET_')])
assert report['collision_nodes']==3 and report['sockets']==6
(root/'qa'/'Source.json').write_text(json.dumps(report,indent=2)+'\n')
print('AUDIT',report)
