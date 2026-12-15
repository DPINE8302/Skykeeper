"""HOM-06. Turned oak tree, rounded brass stops and a removable sailor's loop with two hems."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from objects import *
C=V((0,-.325,0))
def trunk(root,L):
 q=Part('TurnedOak')
 if not L:
  p=[(.052,.066),(.10,.098),(.104,.15),(.080,.169),(.072,.194),(.085,.215),(.073,.232),(.060,.245),(.058,.341),(.044,.42),(.038,.75),(.042,.967),(.055,.995),(.054,1.03),(.046,1.045),(.037,1.274),(.048,1.30),(.053,1.34),(.046,1.365),(.046,1.556),(.057,1.571),(.054,1.60),(.038,1.622),(.062,1.667),(.06,1.690),(.037,1.721),(.01,1.75)]
  q.lathe(C,p,['dark','oak','shine','bronze','blue','gold','oak','oak','shine','oak','oak','gold','blue','gold','oak','shine','blue','gold','oak','shine','blue','gold','gold','gold','gold','gold','gold'],14,smooth=True)
 elif L==1:
  q.lathe(C,[(.07,.09),(.103,.143),(.078,.205),(.054,.255),(.036,.815),(.055,1.028),(.038,1.063),(.046,1.555),(.056,1.595),(.042,1.624),(.067,1.68),(.015,1.75)],['dark','oak','gold','oak','oak','blue','oak','blue','gold','shine','gold','gold'],10,smooth=True)
 else:q.lathe(C,[(.085,.07),(.091,.18),(.04,.26),(.046,1.565),(.059,1.68),(.017,1.75)],['dark','oak','oak','blue','gold','gold'],6)
 for s,D in enumerate([-Y,X,Y,-X]):
  U=Z.cross(D)
  if L<2:
   q.box(C+D*.278+Z*.048,(.094,.094,.096),'dark',.009 if not L else 0,2,'end')
   q.beam(C+D*.017+Z*.156,C+D*.278+Z*.058,.095,.078,'oak',.009 if not L else 0,u=U,cap='end',wx=.79,dx=.75)
   if not L:
    q.box(C+D*.277+Z*.059,(.095,.095,.021),'gold',.007,2)
    q.tube([C+D*t+Z*z for t,z in [(.062,.267),(.079,.221),(.119,.17),(.18,.135),(.258,.080)]],.022,'shine',6,U)
  else:q.beam(C+D*.051+Z*.042,C+D*.325+Z*.042,.092,.084,'dark',0,u=U)
  if s==0:
   q.cyl(C+Z*1.52,C+D*.25+Z*1.52,.018,'shine',10 if not L else 6 if L==1 else 4,True)
   if L<2:q.lathe(C+D*.224+Z*1.52,[(.023,0),(.029,.021),(.024,.038),(.01,.045)],'gold',9 if not L else 6,D,smooth=True)
  elif L<2:
   q.tube([C+D*t+Z*z for t,z in [(.021,1.36),(.119,1.373),(.182,1.425),(.226,1.506)]],.023,'shine',8 if not L else 4,U)
   q.lathe(C+D*.225+Z*1.482,[(.026,0),(.036,.03),(.016,.063)],'gold',8 if not L else 5,smooth=True)
  else:q.cyl(C+Z*1.375,C+D*.231+Z*1.51,.028,'shine',4,False)
  if L<2 and s%2:
   q.beam(C+D*.023+Z*1.035,C+D*.179+Z*1.137,.039,.045,'oak',.006 if not L else 0,u=U)
   if not L:q.lathe(C+D*.18+Z*1.118,[(.023,0),(.030,.026),(.014,.053)],'gold',7,smooth=True)
 q.obj(root)
 for name,direction in [('Port',-X),('Starboard',X),('Back',Y)]:empty('PEG_'+name,C+direction*.168+Z*1.445,root)
def sling(root,L):
 e=empty('ReleaseLoop',(0,-.501,1.489),root)
 ring=Part('KeeperLoop')
 inner=.052 if L<2 else .060;outer=.067 if L<2 else .073
 ring.lathe((0,.013,0),[(outer,0),(outer,.025),(inner,.025),(inner,0)],['rub','gold','rub','old'],18 if not L else 12 if L==1 else 6,-Y,cap=False,close=True)
 if L<2:
  ring.box((0,0,-.079),(.086,.044,.042),'or',.009 if not L else 0,0)
  if not L:
   ring.box((0,0,-.077),(.058,.052,.051),'blue',.009,2)
   ring.cyl((0,-.023,-.077),(0,-.031,-.077),.017,'gold',8)
 ring.obj(e);empty('GRIP_Loop',(.061,-.013,0),e)
 cloth=Part('TideScarf')
 for s in (-1,1):
  if L==2 and s<0:continue
  n=7 if not L else 5 if L==1 else 3
  steps=13 if not L else 7 if L==1 else 4
  length=.635 if s>0 else .487
  cloth.start()
  for j in range(steps):
   t=j/(steps-1)
   for i in range(n):
    h=i/(n-1);r=h-.5
    x=s*(.015+.108*t**.57)+r*(.029+.117*min(1,t*5))+.022*sin(t*5)*t
    y=.008*s+(.005+.014*t)*sin(h*7.4+t*2.2)+.026*sin(t*6.+s)*t
    z=-.08-length*t+.042*abs(r)*t**4+.011*sin(4*h+s)*t**3
    if L==2:x*=.88;z+=.02
    cloth.verts([(x,y,z)])
  for j in range(steps-1):
   for i in range(n-1):
    a=j*n+i;k='indigo' if s>0 else 'linen'
    if j==steps-3 or (not L and j==steps-5):k='or'
    elif i in (0,n-2) and not L:k='linen' if s>0 else 'indigo'
    cloth.face([a,a+n,a+n+1,a+1],k,[(i*.024,j*.048),(i*.024,(j+1)*.048),((i+1)*.024,(j+1)*.048),((i+1)*.024,j*.048)],smooth=True)
  if L==0:
   points=cloth.v[-n:]
   for i,p in enumerate(points):
    bottom=p+V((.008*sin(i+.35*s),.003*cos(2*i),-.025-.007*cos(i*s)))
    cloth.beam(p+Z*.002,bottom,.011,.006,'or' if i%3 else 'linen',wx=.68,dx=.9)
 obj=cloth.obj(e);hem(obj,-.084,-.692)
for L in range(3):
 root=stage('HOM-06',L);trunk(root,L);sling(root,L);boxcollider(root,(0,-.325,.875),(.65,.65,1.75));finish(root,'HOM-06',L)
