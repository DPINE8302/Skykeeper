"""Blender reopen check. Run after inspect_blender.py writes editable masters."""
import bpy,json,sys
from pathlib import Path
out={}
for name in sys.argv[sys.argv.index('--')+1:]:
    p=Path('Source',name+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(p.resolve()),load_ui=False)
    expected=json.loads(Path('Tests/'+name+'_import.json').read_text())['records']
    obs={o.name:o for o in bpy.data.objects}
    assert sorted(expected)==sorted(obs)
    out[name]={}
    for k,ob in obs.items():
        assert ob.type=='MESH'
        me=ob.data
        assert len(me.loop_triangles)==expected[k]['triangles'] and len(me.uv_layers)==2
        refs=[]
        for m in me.materials:
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE':
                    assert n.image.packed_file and n.image.size[0]>0
                    tag=n.image.name.split(".")[0]
                    assert bytes(n.image.packed_file.data)==Path("Maps",tag+".png").read_bytes()
                    refs.append(tag)
        assert refs==expected[k]["packedMaps"]
        out[name][k]=dict(triangles=len(me.loop_triangles),packedMaps=refs,visibleOnRender=not ob.hide_render)
Path('Tests/reopen.json').write_text(json.dumps(out,indent=2))
print('Verified',len(out),'editable masters.')

