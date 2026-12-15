"""Launch with Blender in the delivery root. No authoring markers persist."""
import bpy,json,struct,tempfile
from pathlib import Path
from mathutils import Vector
def schema(path):
    with path.open('rb') as f:
        header=f.read(20)
        return json.loads(f.read(struct.unpack_from('<I',header,12)[0]))
checks=[]
for path in sorted(Path('Models').glob('*.glb')):
    doc=schema(path);nodes=doc['nodes']
    assert len(nodes)==1 and nodes[0]['name']==path.stem
    ext=nodes[0]['extras']
    if path.stem.startswith('TRE-02'):
        assert ext['capsuleVertical']==[0,.72,0,.26,1.44]
        assert ext['pickCentreXYZ']==[0,2.65,1.3]
    else:assert ext['collision']=='none'
    checks.append(path.stem)
bpy.ops.wm.read_factory_settings(use_empty=True)
coord=(.137,-.571,.293)
bpy.ops.object.empty_add(type='SINGLE_ARROW',location=coord)
obj=bpy.context.object;obj.name='TEST_ONLY_AsymmetricZ'
with tempfile.TemporaryDirectory() as d:
    dest=Path(d)/'axis.glb'
    bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',export_yup=True,use_selection=True)
    node=schema(dest)['nodes'][0];translation=node['translation']
    assert (Vector(translation)-Vector((.137,.293,.571))).length<.00001
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(dest))
    back=bpy.data.objects['TEST_ONLY_AsymmetricZ'].location.copy()
    assert (back-Vector(coord)).length<.00001
    bpy.ops.wm.read_factory_settings(use_empty=True)
Path('Tests/axis.json').write_text(json.dumps(dict(originalBlenderXYZ=coord,exportedGLTF_XYZ=translation,backBlenderXYZ=list(back),markerAbsentIn=checks,independentUnityTest='pending'),indent=2))
print('PASS',len(checks),'marker-free GLBs')

