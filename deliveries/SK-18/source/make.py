"""Moonreach | Reflection Bath pair. Art and movements only. Positive Z looks toward the visitor."""
from pathlib import Path
P=Path(__file__).resolve().parent
for fn in ['foundation','atlas','export','engrave']:
 exec((P/(fn+'.py')).read_text())
for asset,worker in [('AST-05','moon'),('AST-10','sextant')]:
 if sel not in ['all',asset]:continue
 exec((P/(worker+'.py')).read_text())
 for L in range(3):
  bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
  root=empty(asset+'_LOD'+str(L));root['asset']=asset;root['units']='metres'
  model(root);export(root,L)
