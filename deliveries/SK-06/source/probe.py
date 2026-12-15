"""Read back the shipped GLBs; check triangle interference independently of authored objects."""
import bpy,json,math,sys
from pathlib import Path
from mathutils import Vector as V,Matrix as X
from mathutils.bvhtree import BVHTree
from math import radians,cos,sin
D=Path(__file__).resolve().parents[1]
def b(p):return V((p[0],-p[2],p[1]))
def external(v):return [round(v.x,6),round(v.z,6),round(-v.y,6)]
def importmesh(id,l):
 bpy.ops.import_scene.gltf(filepath=str(D/'glb'/('OPT-'+id+'_LOD'+str(l)+'.glb')))
 return bpy.data.objects['OPT-'+id+'_LOD'+str(l)]
def mesh(n):
 return next(o for o in bpy.context.scene.objects if n in o.name and o.type=='MESH')
def geo(o,xf):
 coords=[xf@p.co for p in o.data.vertices]
 return (BVHTree.FromPolygons(coords,[p.vertices[:] for p in o.data.polygons],all_triangles=True),coords)
def count(A,B,os,xf):
 pairs=A.overlap(B)
 if pairs:
  ext=[external(xf@os.data.vertices[i].co) for t,u in pairs for i in os.data.polygons[u].vertices]
  return [len(pairs),[(min(s),max(s)) for s in zip(*ext)]]
 return [0]
def run(l):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 dish=importmesh('01',l);fork=importmesh('02',l);bpy.context.view_layer.update()
 fs=mesh('Fixed footing');y=mesh('Arch and belt');d=mesh('Solar bowl');t=mesh('Index and spindle');h=mesh('Tuning wheel')
 rest=geo(y,y.matrix_world)[0];foot=geo(fs,fs.matrix_world)[0]
 pivot=bpy.data.objects['Tilt_X'].matrix_world.translation
 drive=bpy.data.objects['Handwheel_X'].matrix_world.translation
 origin=bpy.data.objects['Socket_Dish'].matrix_world.translation-bpy.data.objects['Socket_Coupler'].matrix_world.translation-pivot
 assert abs(origin.y+.99)<1e-5
 print('Origin',origin,'Pivot',pivot)
 tests=[];floor=999;lowest=999;sample=999
 for a in range(5,43):
  R=X.Translation(pivot)@X.Rotation(-radians(a),4,'X')
  H=X.Translation(drive)@X.Rotation(-radians(a*.458/.246),4,'X')
  D1=R@X.Translation(origin)
  Td,tp=geo(d,D1);Tt,_=geo(t,R);Th,_=geo(h,H)
  floor=min(floor,min(p.z for p in tp))
  delta=count(rest,Td,d,D1);deltaT=count(rest,Tt,t,R);deltaH=count(rest,Th,h,H)
  if a%3==0:sample=min(sample,min(rest.find_nearest(p)[3] for p in tp[::7]))
  tests.append({'elevation':a,'dishFixed':delta,'shaftFixed':deltaT,'handwheelFixed':deltaH,'dishFoot':len(foot.overlap(Td)),'dishHand':len(Th.overlap(Td))})
 print('LOD',l,'floor',floor,'sample',sample,'tests',tests[0],tests[-1])
 return {'lod':l,'floorMin_m':round(floor,6),'closestSampleToFrame_m':round(sample,6),'tests':tests}
r=[run(l) for l in range(3)]
(D/'qa'/'sweep.json').write_text(json.dumps(r,indent=1))
