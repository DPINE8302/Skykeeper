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
root=empty('AST-02_COL')
yaw=empty('Azimuth_Y',par=root)
el=empty('Altitude_X',1.86*Y,yaw)
hand=empty('Vernier_X',.638*X+1.307*Y-.072*Z,yaw)
item('COL_Base',root,'Fixed',.075*Y,(.9,.15),'y',24)
item('COL_Stone',root,'Fixed',.405*Y,(.734,.536),'y',20)
item('COL_Pan',yaw,'Motion',.813*Y,(.451,.25),'y')
item('COL_Cap',yaw,'Motion',1.053*Y,(.294,.27),'y')
item('COL_Yoke',yaw,'Motion',1.17*Y,(.98,.14,.321))
for x,l in [(-1,'L'),(1,'R')]:
 o=.425*x*X+1.86*Y
 item('COL_Arm_'+l,yaw,'Motion',o-.289*Y,(.108,.592,.205))
 item('COL_Bearing_'+l,yaw,'Motion',o+.053*x*X,(.142,.224),'x',12)
 for k in range(7):
  a=radians(30*(k-3));u=-Y*cos(a)+Z*sin(a);v=X.cross(u)
  item('COL_Arc_'+l+str(k),yaw,'Motion',o+.580*u,(.09,.15,.317),(X,u,v))
item('COL_Journal',yaw,'Motion',(.516,1.307,-.072),(.093,.147),'x',12)
item('COL_Axle',el,'Motion',O,(.116,.702),'x',12)
item('COL_Ocular',el,'Motion',-1.277*Z,(.151,.446))
item('COL_Tube',el,'Motion',-.196*Z,(.249,1.728))
item('COL_Shroud',el,'Motion',.91*Z,(.287,.57))
item('COL_Hood',el,'Motion',1.33*Z,(.34,.34))
item('COL_Dial',hand,'Motion',O,(.19,.068),'x')
item('COL_Handle',hand,'Motion',.079*X-.169*Y,(.031,.141),'x',10)
item('USE_Station',yaw,'Trigger',(1.11,1.307,-.072),(.634,.8,.65))
f=D/'collision'/'AST-02_COL.glb'
export_file(f,root)
import collections
exec((P/'travel.py').read_text().split("if __name__")[0])
rec=travel(f,True);roles=collections.Counter();n=0
for o in bpy.data.objects:
 if o.type!='MESH':continue
 assert o.parent.name==o['sourceSocket'] and bool(o['trigger'])==(o['proxy']=='Trigger')
 roles[o['proxy']]+=1;n+=len(o.data.polygons)
rec.update(roles=roles,triangles=n)
(D/'qa'/'proxies.json').write_text(json.dumps(rec,indent=2));print(rec)
assert rec['failed_poses']==0 and roles['Trigger']==1 and len(roles)==3
