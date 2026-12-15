"""Collision proposals. All movable proxies intentionally simplify the fine engraving."""
from pathlib import Path
P=Path(__file__).resolve().parent
for s in ('foundation','export','engrave'):exec((P/(s+'.py')).read_text())
(D/'collision').mkdir(exist_ok=True)
def item(n,p,k,origin,d,axis='z',sides=16):
 m=Build()
 if len(d)==3:m.box(O,d,k,axis)
 else:m.cyl(O,axis,d[0],d[1],sides,k)
 o=m.solid(n,p,origin);o['proxy']=k;o['trigger']=k=='Trigger';o['sourceSocket']=p.name
def build(code):
 root=empty(code+'_COL')
 if code=='AST-05':
  moon=empty('Moon_Z',par=root);reader=empty('Reader_Z',par=root);reader.rotation_euler.y=radians(-22.5)
  item('COL_Body',root,'Fixed',(0,0,-.029),(.35,.042),'z',32)
  for i in range(16):
   u,v,z=radial(i*pi/8)
   item('COL_Rim_'+'%02d'%i,root,'Fixed',.303*u+.007*Z,(.078,.137,.032),(u,v,Z))
  item('COL_Moon',moon,'Motion',(0,0,.004),(.259,.018),'z',32)
  item('COL_Reader',reader,'Motion',(0,.076,.037),(.035,.372,.023))
  item('COL_Button',reader,'Motion',(0,0,.033),(.031,.034))
  item('USE_Dial',root,'Trigger',(0,-.07,.124),(.54,.50,.154))
 else:
  Q=.086*Y
  arm=empty('Index_Z',Q,root);arm.rotation_euler.y=radians(-10)
  adjust=empty('Adjust_Z',(0,-.169,.026),arm)
  item('COL_Support',root,'Fixed',Q-.01*Z,(.026,.026))
  item('COL_Level',root,'Fixed',(0,.126,0),(.231,.035,.044))
  item('COL_Grip',root,'Fixed',(-.059,-.01,-.027),(.031,.101,.026),radial(radians(-31.7)))
  item('COL_Strap',root,'Fixed',Q-.105*Y-.008*Z,(.173,.017,.017))
  for s,l in [(-1,'A'),(1,'B')]:
   u,v,z=radial(-pi/2+s*radians(38.5))
   item('COL_Brace_'+l,root,'Fixed',Q+.105*u-.008*Z,(.214,.024,.021),(u,v,Z))
  for i in range(8):
   u,v,z=radial(-pi/2+radians(-36.75+10.5*i))
   item('COL_Register_'+str(i),root,'Fixed',Q+.21*u-.008*Z,(.053,.044,.023),(u,v,Z))
  item('COL_Index',arm,'Motion',(0,-.112,.011),(.022,.228,.011))
  item('COL_Button',arm,'Motion',(0,0,.0135),(.021,.016))
  item('COL_Knurl',adjust,'Motion',(0,0,.003),(.013,.021))
  item('USE_Survey',root,'Trigger',(0,-.017,.079),(.279,.212,.09))
 export_file(D/'collision'/(code+'_COL.glb'),root)
for code in ['AST-05','AST-10']:
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);build(code)
import collections
from mathutils.bvhtree import BVHTree
def test(f):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(f));bpy.context.view_layer.update()
 moon=f.name.startswith('AST-05');objects=bpy.data.objects
 p=objects['Moon_Z' if moon else 'Index_Z'];g=objects['Reader_Z' if moon else 'Adjust_Z']
 grouped=collections.defaultdict(list);roles=collections.Counter();n=0
 for o in objects:
  if o.type!='MESH':continue
  assert o.parent.name==o['sourceSocket'] and bool(o['trigger'])==(o['proxy']=='Trigger')
  roles[o['proxy']]+=1;n+=len(o.data.polygons)
  if not o['trigger']:grouped[o.parent.name].append(o)
 def mesh(name):
  v=[];tri=[]
  for o in grouped[name]:
   next_index=len(v)
   v.extend(o.matrix_local@q.co for q in o.data.vertices)
   tri.extend(tuple(i+next_index for i in f.vertices)for f in o.data.polygons)
  return v,tri
 def tree(geom,xf):
  return BVHTree.FromPolygons([xf@x for x in geom[0]],geom[1],all_triangles=True)
 body=tree(mesh(f.stem),Matrix.Identity(4))
 a=mesh(p.name);b=mesh(g.name)
 def R(t):return Matrix.Rotation(-radians(t),4,'Y')
 failures=[]
 for k in range(360):
  angle=k if moon else 40-abs(k%160-80)
  m=Matrix.Translation(p.location)@R(angle)
  m2=R(k*7)if moon else m@Matrix.Translation(g.location)@R(k)
  r=tree(a,m);s=tree(b,m2)
  hits=[len(r.overlap(body)),len(s.overlap(body)),len(r.overlap(s))]
  if max(hits):failures.append((k,hits))
 return dict(file=f.name,roles=roles,triangles=n,pose_samples=360,pairs=1080,contact_poses=len(failures),first_hits=failures[:4])
r=[test(f) for f in sorted((D/'collision').glob('*.glb'))]
(D/'qa'/'proxies.json').write_text(json.dumps(r,indent=1));print(r)
assert len(r)==2 and all(not a['contact_poses']and a['roles']['Trigger']==1 for a in r)
