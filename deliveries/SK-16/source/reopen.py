"""Packed authoring file and operating section: verify without a retained build scene."""
import bpy,bmesh,json
from pathlib import Path
base=Path(__file__).resolve().parent.parent
bpy.ops.wm.open_mainfile(filepath=str(base/'source/AGR-12.blend'),load_ui=False)
sc=bpy.context.scene;sc.frame_set(1)
q=dict(editor=bpy.app.version_string,packed=[],lod={})
for im in bpy.data.images:
    if im.type=='IMAGE':
        assert im.packed_file and im.size[0]==1024
        q['packed'].append(im.name)
assert len(q['packed'])==3
for lod in [0,1,2]:
    grp=bpy.data.objects['AGR-12_LOD'+str(lod)]
    n=0;tris=0
    for m in grp.children_recursive:
        if m.type!='MESH':continue
        bm=bmesh.new();bm.from_mesh(m.data)
        assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0
        n+=1;tris+=sum(len(f.verts)-2 for f in bm.faces);bm.free()
    q['lod'][lod]={'closed_editable_members':n,'triangles':tris}
    assert tris==[2632,748,248][lod]
def ext(o):
    p=[o.matrix_world@v.co for v in o.data.vertices]
    return [[round(fn(v[i] for v in p),5)for i in range(3)]for fn in (min,max)]
def spec():
    b=lambda n:ext(bpy.data.objects[n])
    return {'sill':b('Sill'),'shutter_heel':b('Panel.0'),'shutter_head':b('Panel.4'),'guide_front':b('West GuideFront'),'guide_rear':b('West GuideBack'),'lintel':b('Lintel'),'wheel':b('Wheel rim'),'nut':b('Nut'),'spindle':b('Spindle')}
q['coordinates']='Blender (X, depth away from viewer, height), metres'
q['closed']=cl=spec()
sc.frame_set(121);q['open']=op=spec()
gaps={'sill_seal':cl['shutter_heel'][0][2]-cl['sill'][1][2],
    'cheek_overlap':abs(cl['shutter_heel'][0][0])-abs(cl['guide_front'][1][0]),
    'front_guide_running_gap':cl['shutter_heel'][0][1]-cl['guide_front'][1][1],
    'rear_guide_running_gap':cl['guide_rear'][0][1]-cl['shutter_heel'][1][1],
    'headroom_open':op['lintel'][0][2]-op['shutter_head'][1][2],
    'full_lift':op['shutter_heel'][0][2]-cl['sill'][1][2],
    'spindle_above_open_edge':cl['spindle'][0][2]-op['shutter_heel'][0][2]}
q['section_mm']={k:round(v*1000,2)for k,v in gaps.items()}
assert q['section_mm']==dict(sill_seal=0,cheek_overlap=97,front_guide_running_gap=2,rear_guide_running_gap=2,headroom_open=15,full_lift=500,spindle_above_open_edge=8),q['section_mm']
(base/'qa'/'Source.json').write_text(json.dumps(q,indent=2)+'\n')
print('AUDIT',q['section_mm'],q['lod'])
