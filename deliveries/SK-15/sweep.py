"""Hinge test on real imported triangles. 0.5 degree samples; no physics engine assumptions."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from validate import *
def sweep(i):
 clean();r=import_model('FUR-06',i);bpy.context.view_layer.update()
 lid=bpy.data.objects['HingedLid'];lid.rotation_mode='XYZ'
 v,f=extract(lid);pivot=np.array(lid.matrix_world.translation)
 statics={o.name:bvh(*extract(o)) for o in r.children_recursive if o.type=='MESH' and o!=lid}
 hits=[];minimum=v.min(0);maximum=v.max(0);openRows=None
 for m in range(209):
  rot=np.array(Mat.Rotation(-radians(.5*m),3,'X'))
  moved=(v-pivot)@rot.T+pivot
  minimum=np.minimum(minimum,moved.min(0));maximum=np.maximum(maximum,moved.max(0))
  moving=bvh(moved,f)
  for k,b in statics.items():
   pairs=b.overlap(moving)
   if pairs:hits.append([m*.5,k,len(pairs),pairs[0]])
  if m==208:
   lid.rotation_euler.x=-radians(104);bpy.context.view_layer.update()
   assert np.allclose(moved,extract(lid)[0],atol=1e-6)
   openRows=rounded(moved.max(0))
 print('HIT',i,len(hits),hits[:2],hits[-2:],maximum,flush=True)
 return dict(LOD=i,samples=209,closedToOpen_degrees=-104,pivot=rounded(pivot),sweepMin=rounded(minimum),sweepMax=rounded(maximum),openMax=openRows,triangleHits=hits)
if __name__=='__main__':
 tests=[sweep(i) for i in range(3)]
 assert not any(x['triangleHits'] for x in tests)
 (ROOT/'review/sweep.json').write_text(json.dumps(dict(basis='Blender Z up, metres',stats=tests),indent=2))

