"""Fresh proxy import. Verify proxy labels, triangle counts, missing pieces and aperture fit."""
from pathlib import Path
exec((Path(__file__).resolve().parent/'probe.py').read_text().split('r=[run(l)')[0])
bpy.ops.wm.read_factory_settings(use_empty=True)
meta=[]
for p in sorted((D/'collision').glob('*.glb')):
 bpy.ops.import_scene.gltf(filepath=str(p));bpy.context.view_layer.update()
 for o in bpy.context.selected_objects:
  if o.type=='MESH':
   assert o['proxy'] in ('Fixed','Motion','Trigger')
   assert o['trigger']==o.name.startswith('USE_')
   assert len(o.data.polygons)<256
   meta.append({'name':o.name,'asset':p.name,'parent':o.parent.name,'role':o['proxy'],'triangles':len(o.data.polygons),'centre':external(o.location)})
assert {q["name"] for q in meta}==set("COL_Plate COL_Rear COL_Foot COL_Keel COL_Arm_L COL_Arm_R COL_Drive COL_Trunnion COL_Neck USE_Control COL_Base COL_Guard COL_Lens USE_Mount".split())
def group(c):
 return [(o.name,geo(o,o.matrix_world)[0]) for o in bpy.context.scene.objects if o.name in c]
arm=group(['COL_Foot','COL_Keel','COL_Arm_L','COL_Arm_R','COL_Drive'])
elevation=[]
for a in range(5,43):
 trans=X.Translation(b((0,3.42,0)))@X.Rotation(-radians(a),4,'X')@X.Translation(b((0,0,.99)))
 pairs={}
 for q in ['COL_Plate','COL_Rear']:
  o=bpy.data.objects[q];t=geo(o,trans@o.matrix_world)[0]
  for label,other in arm:pairs[q+' : '+label]=len(other.overlap(t))
 elevation.append({'degrees':a,'intersections':sum(pairs.values()),'pairs':{k:v for k,v in pairs.items() if v}})
print('PROXIES',len(meta),max(v['intersections'] for v in elevation))
(D/'qa'/'proxies.json').write_text(json.dumps({'meshes':meta,'elevation':elevation},indent=2))
