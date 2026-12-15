"""HOM-04. Remove the harbour basin by both grips; keep the marked wash bar dry."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from objects import *
def fixture(root,L):
 q=Part('RinseFrame')
 for s in (-1,1):
  x=.50*s
  for y in (-.092,-.503):
   q.beam((x,y,0),(x,y,.732),.103,.102,'oak',.011 if not L else 0,cap='end',wx=1.06,dx=1.04)
   if L<2:
    q.box((x,y,.066),(.113,.112,.112),'dark',.009 if not L else 0,2)
    if not L:q.box((x,y,.123),(.12,.12,.026),'bronze',.009)
  if L<2:
   q.box((x,-.298,.64),(.089,.427,.141),'tide',.009 if not L else 0,1,'end')
   q.box((x,-.294,.172),(.086,.452,.056),'oak',.005 if not L else 0,1,'end')
   if not L:
    q.beam((x,-.472,.55),(x,-.136,.215),.068,.075,'oak',.009,cap='end')
    q.box((x,-.296,.319),(.107,.434,.041),'shine',.007,1,'end')
    for z in [.118,.642]:q.cyl((x,-.544,z),(x,-.567,z),.020,'gold',8,False)
 if L==2:q.box((0,-.304,.213),(1.044,.374,.047),'oak',0,0)
 else:
  for y in [-.17,-.30,-.43]:q.box((0,y,.213),(1.052,.124,.047),'shine',.004 if not L else 0,0,'end')
 if L<2:
  pts=[(-.509,.547),(-.412,.547),(-.34,.612),(-.28,.627),(-.117,.622),(-.08,.571),(.08,.571),(.117,.622),(.28,.627),(.34,.612),(.412,.547),(.509,.547),(.509,.741),(-.509,.741)]
  plate(q,pts,-.545,.073,'oak','end')
  cross(q,0,-.548,.649,.060,L)
  if not L:
   for s in [-1,1]:
    q.box((s*.272,-.546,.678),(.319,.009,.038),'blue',0,0)
    for j in range(4):
     x=s*(.158+j*.077)
     plate(q,[(x-.022,.678),(x,.661),(x+.022,.678),(x,.695)],-.554,.009,'gold','gold')
 else:q.box((0,-.512,.658),(1.008,.052,.115),'oak',0,0)
 q.box((0,-.30,.740),(1.2,.6,.048),'shine',.008 if not L else 0,0,'end')
 q.box((0,-.027,.878),(1.177,.052,.244),'tide',.006 if not L else 0,0,'end')
 if L<2:
  q.box((0,-.033,.982),(1.19,.057,.027),'shine',.004 if not L else 0,0,'end')
  q.box((0,-.036,.916),(1.10,.068,.021),'blue',0,0)
  if not L:
   for x in [-.528,.528]:
    q.cyl((x,-.045,.865),(x,-.067,.865),.028,'gold',8)
    q.box((x,-.057,.881),(.102,.018,.191),'dark',.006)
  for s in [-1,1]:
   q.box((.392+s*.123,-.319,.789),(.023,.276,.05),'bronze',0,1)
  for y in [-.211,-.264,-.317,-.370,-.423]:
   q.box((.392,y,.786),(.234,.042,.033),'pine',0,0,'grey')
 else:q.box((.392,-.317,.78325),(.272,.267,.0385),'pine',0,1)
 q.obj(root)
 # A folded spare does not occupy the removable soap tray.
 t=Part('ShelfLinen')
 for i in range(2 if L<2 else 1):
  h=.2685+i*.068
  t.box((-.176+.012*i,-.31+i*.007,h),(.36-.022*i,.299,.064),'linen',.018 if not L else 0,0)
  if not L:
   for x in [-.065,-.032]:t.box((x,-.309+i*.007,h),(.016,.305,.067),'indigo' if x<-.04 else 'or',.016,0)
 t.obj(root)
 p=Part('WashBar',(.392,-.317,.8025))
 p.box((.392,-.317,.8315),(.161,.109,.058),'cream',.013 if not L else 0,1)
 if not L:
  p.lathe((.392,-.317,.860),[(.024,0),(.021,.003)],'gold',8,ey=.65)
 p.obj(root)
 empty('GRIP_Bar',(0,0,.063),bpy.data.objects['WashBar'])
def basin(root,L):
 t=empty('CarryBasin',(-.123,-.328,.764),root)
 q=Part('GlazedShell')
 if not L:
  prof=[(.104,0),(.113,.013),(.125,.017),(.148,.023),(.195,.054),(.218,.099),(.227,.154),(.237,.162),(.239,.174),(.232,.181),(.219,.179),(.212,.167),(.202,.116),(.195,.09),(.184,.073),(.15,.048),(.124,.037)]
  m=['clay','clay','edge','pot','pot','edge','gold','edge','edge','pot','pot','salt','pot','salt','pot','pot','pot']
  q.lathe((0,0,0),prof,m,24,smooth=True)
  q.lathe((0,0,.036),[(.044,0),(.044,.002)],'edge',18)
  q.cyl((0,0,.0378),(0,0,.040),.027,'salt',12)
 elif L==1:
  q.lathe((0,0,0),[(.104,0),(.136,.019),(.21,.081),(.237,.17),(.22,.181),(.195,.103),(.127,.037)],['clay','pot','edge','pot','salt','pot','pot'],12,smooth=True)
 else:
  q.lathe((0,0,0),[(.104,0),(.215,.098),(.24,.18),(.208,.168),(.135,.038)],['clay','edge','pot','salt','pot'],8,smooth=True)
 q.obj(t)
 b=Part('LiftBails')
 for s in [-1,1]:
  if L<2:
   pts=[(s*.206,-.074,.123),(s*.253,-.068,.125),(s*.287,-.045,.144),(s*.287,.045,.144),(s*.253,.068,.125),(s*.206,.074,.123)]
   b.tube(pts,.014,'gold',8 if not L else 4,Z)
   if not L:
    for a in (-1,1):b.cyl((s*.21,a*.072,.123),(s*.228,a*.072,.123),.026,'bronze',8)
    b.cyl((s*.287,-.037,.144),(s*.287,.037,.144),.017,'shine',10)
  else:b.box((s*.251,0,.139),(.088,.064,.024),'gold',0,0)
  empty('GRIP_Basin_'+('Right' if s>0 else 'Left'),(s*.287,0,.144),t)
 b.obj(t)
for L in range(3):
 root=stage('HOM-04',L);fixture(root,L);basin(root,L);boxcollider(root,(0,-.30,.5),(1.2,.6,1));finish(root,'HOM-04',L)
