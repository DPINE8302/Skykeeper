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
def chain(prefix,parent,k,r,R,mid,width,n):
 import math
 # Polygonal ring envelope; each child is a convex box. No disk across an opening.
 for i in range(n):
  u,v,z=radial(tick(i,n))
  item('COL_'+prefix+'_%02d'%i,parent,k,(r+R)*.5*u+mid*Z,(R-r,2*R*math.tan(pi/n),width),(u,v,z))
# Tangential strips approximate the hollow bearings without closing the bore.
def band(prefix,parent,k,axis,r,R,origin,width,n):
 a,b,w=axes(axis)
 for i in range(n):
  u=a*cos(tick(i,n))+b*sin(tick(i,n));v=w.cross(u)
  item('COL_'+prefix+'_%02d'%i,parent,k,origin+(r+R)*.5*u,(R-r,2*R*math.tan(pi/n),width),(u,v,w))
for code in ['AST-08','AST-11']:
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 root=empty(code+'_COL')
 if code=='AST-08':
  a=empty('Swing_X',O,root);c=empty('Trim_Y',-.152*Y,a)
  item('COL_Cap',root,'Fixed',.027*Y,(.040,.014),'y')
  for s in [-1,1]:item('COL_Cheek_'+str(s),root,'Fixed',s*.021*X+.004*Y,(.008,.038,.030))
  item('COL_Swing_Eye',a,'Motion',O,(.010,.023),'x')
  item('COL_Swing_Braid',a,'Motion',-.051*Y,(.005,.098),'y')
  item('COL_Swing_Pole',a,'Motion',-.152*Y,(.036,.060),'y')
  item('COL_Swing_Cap',a,'Motion',-.119*Y,(.048,.029),'y')
  item('COL_Swing_Neck',a,'Motion',-.095*Y,(.021,.027),'y')
  item('COL_Swing_Body',a,'Motion',-.191*Y,(.052,.039),'y')
  item('COL_Swing_Taper',a,'Motion',-.218*Y,(.026,.037),'y')
  item('COL_Swing_Point',a,'Motion',-.248*Y,(.007,.036),'y')
  band('Trim',c,'Motion','y',.041,.058,O,.024,14)
  item('USE_Bob',root,'Trigger',-.100*Y+.176*Z,(.16,.26,.12))
 else:
  a=empty('Azimuth_Y',1.122*Y,root);c=empty('Altitude_X',O,a)
  item('COL_Shoe',root,'Fixed',.121*Y,(1,.242),'y',28)
  item('COL_Azimuth_Plate',a,'Motion',-.800*Y,(.812,.108),'y',24)
  for s in [-1,1]:
   o=.540*s*X
   item('COL_Azimuth_Post'+str(s),a,'Motion',o-.437*Y,(.255,.684,.263))
   band('Azimuth_Bearing'+str(s),a,'Motion','x',.073,.157,o,.156,10)
   item('COL_Altitude_Axle'+str(s),c,'Motion',.5195*s*X,(.043,.363),'x',12)
   item('COL_Altitude_Cover'+str(s),c,'Motion',.705*s*X,(.078,.035),'x',12)
   item('COL_Altitude_Step'+str(s),c,'Motion',.313*s*X,(.087,.089),'x',12)
  band('Azimuth_Dial',a,'Motion','x',.339,.474,.606*X,.064,20)
  for i in range(5):
   theta=tick(i,5)+pi*.17;u=Y*cos(theta)+Z*sin(theta);v=X.cross(u)
   item('COL_Azimuth_Spoke'+str(i),a,'Motion',.581*X+.241*u,(.263,.039,.044),(u,v,X))
  band('Altitude_Hoops',c,'Motion','z',.202,.302,O,.412,16)
  item('COL_Altitude_Datum',c,'Motion',.701*X+.203*Z,(.027,.047,.329))
  item('USE_Mount',a,'Trigger',.913*X-.263*Y+.146*Z,(.285,.69,.396))
 export_file(D/'collision'/(code+'_COL.glb'),root)
