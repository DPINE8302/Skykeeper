"""Separate convex volume proposals for AST-01 / metres. Do not render or mix with skin."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'foundation.py').read_text())
exec((P/'export.py').read_text())
(D/'collision').mkdir(exist_ok=True)
def proxy(name,par,k,center,size,a='z',n=12):
 m=Build()
 if len(size)==3:m.box(O,size,k,a)
 else:m.cyl(O,a,*size,n,k)
 o=m.solid(name,par,center);o['proxy']=k;o['trigger']=k=='Trigger';o['sourceSocket']=par.name;return o
def annulus(name,par,k,inner,outer,width,n):
 # Each arc swept as an individual box; 4 mm overlap at the outer corners.
 for i in range(n):
  angle=tick(i,n)
  u=cos(angle)*X+sin(angle)*Y;v=cos(angle)*Y-sin(angle)*X
  proxy(name+'_%02d'%i,par,k,(inner+outer)/2*u,(outer-inner,2*outer*math.tan(pi/n)+.004,width),(u,v,Z))
root=empty('AST-01_COL')
fixed=empty('Frame',(0,3.4,0),root)
equ=empty('Equator_X',par=fixed);equ.rotation_euler.x=radians(63)
ecl=empty('Ecliptic_Y',par=equ);ecl.rotation_euler.z=radians(56)
ali=empty('Alidade_X',par=ecl);ali.rotation_euler.x=radians(-41)
ctl=empty('Control_Y',(0,1.164,2.17),root)
proxy('COL_Plinth',root,'Fixed',(0,.25,0),(1.30,.50),'y',16)
proxy('COL_Seat',root,'Fixed',(0,.65,0),(.86,.3),'y',12)
proxy('COL_Control',root,'Fixed',(0,.564,2.17),(.244,1.066),'y')
proxy('COL_Dial',ctl,'Motion',(0,.042,0),(.269,.192),'y',16)
proxy('USE_Control',root,'Trigger',(0,1.10,2.78),(.95,1.20,.82))
annulus('COL_Meridian',fixed,'Fixed',2.386,2.604,.232,24)
for i in (-1,1):proxy('COL_Bearing_'+('L' if i<0 else 'R'),fixed,'Fixed',(2.71*i,0,0),(.201,.435),'x')
annulus('COL_Equator',equ,'Motion',2.108,2.33,.247,24)
annulus('COL_Ecliptic',ecl,'Motion',1.806,2.014,.17,20)
annulus('COL_Alidade',ali,'Motion',1.536,1.686,.106,16)
proxy('COL_Latitude',ali,'Motion',O,(3.57,.074,.074))
proxy('COL_Longitude',ali,'Motion',O,(.054,3.174,.054))
proxy('COL_Star',ali,'Motion',O,(.91,.91,1.014))
file=D/'collision'/'AST-01_COL.glb'
export_file(file,root)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(file));bpy.context.view_layer.update()
meshes=[o for o in bpy.data.objects if o.type=='MESH']
assert all(o['proxy'] in ('Motion','Trigger','Fixed') and o.parent.name==o['sourceSocket'] and bool(o['trigger'])==(o['proxy']=='Trigger') for o in meshes)
from collections import Counter
from mathutils.bvhtree import BVHTree
groups={}
for o in meshes:groups.setdefault(o.parent.name,[]).append(o)
# Nested rotating layers are concentric. Use inner face plane and furthest corner radii
# for orientation-independent bounds; the core bars belong to the innermost rigid body.
def radii(p):
 keep=[o for o in groups[p] if o.name.startswith(('COL_Alidade','COL_Ecliptic','COL_Equator','COL_Meridian'))]
 low=[];hi=[]
 for o in groups[p]:
  pts=[o.matrix_local@v.co for v in o.data.vertices]
  if o in keep:low.extend([(x.dot(o.location.normalized())) for x in pts])
  hi.extend([x.length for x in pts])
 return (min(low),max(hi))
layers=['Frame','Equator_X','Ecliptic_Y','Alidade_X']
bounds=[radii(g) for g in layers];gaps=[bounds[i][0]-bounds[i+1][1] for i in range(3)]
assert min(gaps)>.001
r=dict(filename=file.name,meshes=len(meshes),triangles=sum(len(o.data.polygons) for o in meshes),roles=Counter(o['proxy'] for o in meshes),per_parent=Counter(o.parent.name for o in meshes),layer_order=layers,ring_inner_face_and_group_max_radius_m=bounds,min_separation_bound_between_concentric_layers_m=gaps,limitations="Conservative blocking surfaces, not render meshes. Overlap inside each rigid group is deliberate. Floor plate flush, no collision. Small bearings and engravings simplified. Trigger never blocks. CORE to test convex import, control, cost and native physics.")
assert r['roles']['Trigger']==1
(D/'qa'/'proxies.json').write_text(json.dumps(r,indent=2))
print(r)
