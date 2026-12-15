"""Meridian House • Two independent astronomy instruments. Mesh generation in glTF coordinates."""
from pathlib import Path
P=Path(__file__).resolve().parent
for script in ['foundation','atlas','export','engrave','sky','felt']:exec((P/(script+'.py')).read_text())
for asset,fn in [('AST-04',disc),('AST-06',alidade)]:
 if sel not in ('all',asset):continue
 for L in range(3):
  bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
  root=empty(asset+'_LOD'+str(L));root['asset']=asset;root['units']='m'
  fn(root);export(root,L)
