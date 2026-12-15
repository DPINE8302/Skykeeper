"""Portable axis coupon, only ever written to a temporary directory."""
import bpy, tempfile, json, struct, pathlib
from mathutils import Vector as V
ROOT=pathlib.Path(__file__).resolve().parent.parent
bpy.ops.wm.read_factory_settings(use_empty=True)
# An asymmetric arrow-like triangle pointing to the lake in author coordinates.
m=bpy.data.meshes.new('ORIENTATION_TEST')
m.from_pydata([(0,0,0),(.25,0,0),(.04,-.87,.13)],[],[(0,1,2)]);m.update()
o=bpy.data.objects.new(m.name,m);bpy.context.scene.collection.objects.link(o)
with tempfile.TemporaryDirectory() as temp:
    path=str(pathlib.Path(temp)/'axis.glb')
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',export_yup=True)
    b=pathlib.Path(path).read_bytes()
    length=struct.unpack_from('<I',b,12)[0]
    doc=json.loads(b[20:20+length]);a=doc['accessors'][doc['meshes'][0]['primitives'][0]['attributes']['POSITION']]
    view=doc['bufferViews'][a['bufferView']];off=20+length+8+view.get('byteOffset',0)+a.get('byteOffset',0)
    positions=[tuple(round(v,4)for v in struct.unpack_from('<3f',b,off+i*view.get('byteStride',12)))for i in range(a['count'])]
    assert (.04,.13,.87) in positions and (.25,0.,0.) in positions
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=path)
    m=next(o for o in bpy.context.scene.objects if o.type=='MESH')
    assert any(((m.matrix_world@v.co)-V((.04,-.87,.13))).length<.0001 for v in m.data.vertices)
    bpy.ops.wm.read_factory_settings(use_empty=True)
data={'author_tip':[.04,-.87,.13],'glTF_tip':[.04,.13,.87],'roundtrip':'verified','glb_count':0,'test_marker_in_production':False,'native_Unity':'unverified; check X reflection and winding under chosen importer.'}
for f in (ROOT/'models').glob('*.glb'):
    assert b'ORIENTATION_TEST' not in f.read_bytes()
    data['glb_count']+=1
(ROOT/'qa'/'Axis.json').write_text(json.dumps(data,indent=2)+'\n')
print('Verified',data)
