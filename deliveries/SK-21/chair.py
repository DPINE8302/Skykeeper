"""FUR-02. Actual over-under split reed at both interaction and medium distance."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from objects import *
def overunder(q,a,b,m,n,warp,back=False):
 # One geometric ribbon per reed. At each intersection the two layers alternate.
 iCount,jCount=(m,n) if warp else (n,m)
 w,h=(a,b) if warp else (b,a)
 p=w/iCount;step=h/jCount
 for i in range(iCount):
  q.start();u0=(i+.5)*p-w/2
  for j in range(-1,jCount+1):
   v=(j+.5)*step-h/2;edge=j<0 or j>=jCount
   if edge:v=math.copysign(h/2+.011,v)
   bend=0 if edge else (-1 if (i+j)%2 else 1)*(.0062 if not back else .0052)*(1 if warp else -1)
   for sign in [-1,1]:
    u=u0+sign*.423*p
    x,y=(u,v) if warp else (v,u)
    if back:q.verts([(x,.231+.024*y-bend,.683+y)])
    else:q.verts([(x,y,.456+bend)])
  for j in range(jCount+1):
   k=j*2;ids=[k,k+1,k+3,k+2]
   if not warp:ids.reverse()
   q.face(ids,'reed' if (i+int(warp))%3==0 else 'straw',[(0,step*j),(p*.846,step*j),(p*.846,step*(j+1)),(0,step*(j+1))],True)
def chair(L):
 r=stage('FUR-02',L);hi=L==0;lo=L==2
 a=Part('PeggedOak');warp=Part('SeatWarp');weft=Part('SeatWeft');upright=Part('BackWarp');horiz=Part('BackWeft');k=Part('BackPad')
 for sign in [-1,1]:
  for side in [-1,1]:
   x=side*.24;y=sign*.24
   h=.844 if sign==1 else .465
   if lo and sign==1:h=.90
   a.box((x,y,h*.5),(.068 if hi else .07,.068 if hi else .07,h),'honey',.008 if hi else 0,cap='cut')
   if not lo:
    if hi:
     a.box((x,y,.049),(.07,.07,.054),'bronze',.004)
     a.cyl((x,y-.03,.410),(x,y-.035,.410),.015,'gold',6)
     if sign==1:a.box((x,y,.792),(.070,.07,.035),'oak',.004)
    if sign==1:suncap(a,x,y,.844,.027,L)
    else:a.cyl((x,y,.459),(x,y,.471),.021,'gold',8 if hi else 5)
  a.box((0,.234*sign,.430),(.468,.065,.068),'oak',.008 if hi else 0,long=0)
  a.box((.233*sign,0,.429),(.061,.443,.067),'oak',.009 if hi else 0,long=1)
  if not lo:
   a.box((.237*sign,0,.176),(.038,.451,.047),'oak',.005 if hi else 0,long=1)
   for y in ([-.214,.214] if hi else []):
    a.beam((.231*sign,y,.299),(.231*sign,y*.58,.419),.03,.041,'honey',.005)
   if hi:
    for i in range(7):
     # Separate wraps around the rail turn the flat strips back underneath.
     x=-.165+.055*i
     a.tube([(x,sign*.193,.451),(x,sign*.23,.465),(x,sign*.268,.454),(x,sign*.27,.423),(x,sign*.249,.393)],.005,'braid',4,X)
 a.box((0,.232,.538),(.469,.048,.057),'oak',.007 if hi else 0,long=0)
 a.box((0,.236,.819),(.472,.067,.054),'oak',.006 if hi else 0,long=0)
 if not lo:
  a.box((0,.014,.17),(.484,.042,.038),'honey',.005 if hi else 0,long=0)
  m=12 if hi else 7;n=11 if hi else 7
  overunder(warp,.418,.42,m,n,True);overunder(weft,.418,.42,m,n,False)
  m=12 if hi else 7;n=7 if hi else 4
  overunder(upright,.412,.253,m,n,True,True);overunder(horiz,.412,.253,m,n,False,True)
  textile(k,(.011,.153,.556),(.271,.094,.178),'denim',12 if hi else 8,5 if hi else 3,-7,2)
  if hi:
   for s in [-1,1]:
    k.cyl((s*.089,.112,.557),(s*.089,.098,.557),.007,'thread',6)
   gild(k,.01,.103,.552,.044,1,'blue',True)
 else:
  warp.box((0,0,.458),(.424,.419,.02),'straw')
  upright.box((0,.231,.681),(.425,.021,.259),'reed')
  k.box((0,.142,.547),(.263,.117,.172),'denim')
 for p in [a,warp,weft,upright,horiz,k]:print(p.name,p.tri());p.obj(r)
 boxcollider(r,(0,0,.238),(.55,.55,.476))
 empty('SOCKET_Sit',(0,-.025,.463),r);empty('SOCKET_Pull',(0,.229,.825),r)
 finish(r,'FUR-02',L)
if __name__=='__main__':
 for l in range(3):chair(l)

