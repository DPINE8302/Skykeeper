"""Use the evaluated gallery meshes, without scripts, for conservative fixture and shadow tests."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(D/'source'/'Daybreak-Review.blend'),load_ui=False,use_scripts=False)
deps=bpy.context.evaluated_depsgraph_get();verts=[];tris=[];boxes=[]
for obj in bpy.context.scene.objects:
 if obj.type!='MESH':continue
 q=obj.evaluated_get(deps);m=q.to_mesh();m.calc_loop_triangles()
 pts=[q.matrix_world@v.co for v in m.vertices];start=len(verts);verts+=pts
 for f in m.loop_triangles:
  tri=tuple(i+start for i in f.vertices);tris.append(tri)
  v=[verts[i]for i in tri]
  if max(p.z for p in v) <=.003 or min(p.z for p in v)>1.80:continue
  X=[p.x for p in v];Z=[-p.y for p in v]
  boxes.append((min(X),min(Z),max(X),max(Z),obj.name))
 q.to_mesh_clear()
tree=BVHTree.FromPolygons(verts,tris,all_triangles=True)
eye_x=-.539;dial_x=.499;eye=1.612
points=[(eye_x,2.30),(eye_x,.720),(eye_x,.620),(eye_x,.751),(dial_x,.751),(dial_x,.651),(dial_x,2.30)]
def gap(a,b,box):
 lo,le,hi,ri=box[:4]
 d=math.hypot(max(0,lo-max(a[0],b[0]),min(a[0],b[0])-hi),max(0,le-max(a[1],b[1]),min(a[1],b[1])-ri))
 return d-.320
legs=[]
for a,b in zip(points[:-1],points[1:]):
 assert a[0]==b[0]or a[1]==b[1]
 limit=min(boxes,key=lambda x:gap(a,b,x))
 legs.append(dict(fromXZ=a,toXZ=b,margin=round(gap(a,b,limit),6),controller=limit[4],length=round(math.dist(a,b),6)))
route=sum(q['length']for q in legs);low=min(q['margin']for q in legs)
samples=[]
for offset in [-.011,0,.011]:
 hits=[];traces=[]
 for i in range(2600):
  local=(i-1299.5)*.001;Y=eye+local
  # Upstream start at Z = -4.0 to include all fixtures except the far horizon.
  seq=tree.ray_cast(V((eye_x+offset,4,Y+4*1.38)),V((0,-1,-1.38)).normalized(),15)
  hit=seq[0]
  if hit is None or abs(hit.z)>.003:continue
  hits.append(-hit.y)
  if not traces or traces[-1][1]!=i-1:traces.append([i,i])
  else:traces[-1][1]=i
 samples.append(dict(offset=offset,hits=len(hits),rangesZ=[[(eye+(i-1299.5)*.001)/1.38 for i in pair]for pair in traces],first=round(min(hits),6),last=round(max(hits),6)))
def back(x,z):
 hit=tree.ray_cast(V((x,-z,eye)),V((0,1,0)),4)
 return round(-hit[0].y,6) if hit[0]is not None else None
seeing={'slit':back(eye_x,.720),'wheel':back(dial_x,.751)}
out=dict(evaluated_triangles=len(tris),mesh_bounds=len(boxes),height_band=[.003,1.800],walk_radius=.320,segments=legs,margin=low,path_length=round(route,6),samples=samples,back_Z_first_surface=seeing,note='World Z+ front; surface elevations within ±3 mm treated as walking floor. Static evaluated stage, no navmesh, IK, gameplay or site approval. Shadow coordinates refer to actual geometry, not penumbra.')
(D/'qa'/'walk.json').write_text(json.dumps(out,indent=2))
print('WALK',route,low,'EYE',seeing,'SHAFT',[(s['hits'],s['first'],s['last'])for s in samples],flush=True)
assert low>=.08 and min(q['hits']for q in samples)>1490 and seeing['slit']==None and seeing['wheel']is not None
