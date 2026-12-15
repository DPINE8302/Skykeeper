"""Still Point • Moonreach civic measurement tools."""
from pathlib import Path
P=Path(__file__).resolve().parent
for s in ['foundation','atlas','export','engrave','plumb','polar']:exec((P/(s+'.py')).read_text())
for asset,fn in [('AST-08',plumb),('AST-11',polar)]:
 if sel not in ('all',asset):continue
 for L in range(3):
  bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
  root=empty(asset+'_LOD'+str(L));root['asset']=asset;root['units']='m'
  fn(root);export(root,L)
