"""Validate the editable files in a fresh, script-disabled process."""
import bpy,json
from pathlib import Path
D=Path(__file__).resolve().parents[1]
r=[]
for p in sorted((D/'source').glob('*.blend')):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 objects=bpy.context.scene.objects
 missing=[i.name for i in bpy.data.images if i.type=='IMAGE' and i.source=='FILE' and (not i.packed_file or not all(i.size))]
 assert not missing,(p,missing)
 n=sum(1 for o in objects if o.type=='MESH')
 assert n>0
 r.append({'file':p.name,'mesh_nodes':n,'packed_bitmaps':sum(bool(i.packed_file) for i in bpy.data.images),'missing':missing})
print(r)
(D/'qa'/'source-check.json').write_text(json.dumps(r,indent=2))
