"""Restorability and peer segregation of the own-parts-only bench."""
import bpy,json,hashlib
from pathlib import Path
P=Path(__file__).resolve().parents[1]
f=P/'Source'/'SK-26-Bench.blend'
bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False)
s=bpy.context.scene
idnames=sorted([o.name for o in s.objects if o.parent is None and o.type=='EMPTY'])
assert len(idnames)==4 and sum(n.startswith('TRS-02') for n in idnames)==2 and sum(n.startswith('TRM-02') for n in idnames)==2
assert not any(o.name.startswith(('WAL-','WIN-','FLR-','DOR-','ROF-','TRM-01','TRS-01')) for o in s.objects)
assert len([o for o in s.objects if o.name.startswith('OPT_BlindSlots')])==1
assert len([o for o in s.objects if o.name.startswith('COL_Blind')])==3
textures=[i for i in bpy.data.images if i.type=='IMAGE'];assert all(i.packed_file and i.size[0]>0 and i.has_data for i in textures)
assert not len(bpy.data.libraries)
report=dict(blender=bpy.app.version_string,bench_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),roots=idnames,has_blind_sets=1,embedded_images=len(textures),external_libraries=0,camera=s.camera.name)
print("REOPEN",report)
(P/'Tests'/'bench.json').write_text(json.dumps(report,indent=2))

