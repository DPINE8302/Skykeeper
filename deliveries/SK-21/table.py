"""FUR-01. Breadboard ends, splayed trestles, keyed through-stretcher and one removable linen fall."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from objects import *
def cloth(q,L):
 profile=[(-.447,.555),(-.445,.644),(-.443,.767),(-.438,.786),(-.432,.7995),(-.419,.800),(-.258,.8),(.034,.8),(.28,.80),(.419,.80),(.432,.7995),(.438,.786),(.441,.73),(.444,.639)]
 if L:profile=[profile[i] for i in (0,3,4,5,9,10,11,13)]
 m=6 if not L else 2
 q.start();length=0.
 for i,(y,z) in enumerate(profile):
  for j in range(m+1):
   x=.425+.321*j/m
   q.verts([(x,y,z-.0017*(.5+.5*cos(45*x+i*.39)) if j else z)])
 for i,((y,z),(yy,zz)) in enumerate(zip(profile,profile[1:])):
  ll=length+math.hypot(yy-y,zz-z)
  for j in range(m):
   a=i*(m+1)+j;v=a+m+1
   q.face([a,a+1,v+1,v],'crest',crest_uv(q,'crest',[(j/m,length/.424),((j+1)/m,length/.424),((j+1)/m,ll/.424),(j/m,ll/.424)]),True)
  length=ll
 if not L:
  for i in range(13):
   x=.43+.0256*i;h=.528+.004*sin(i*1.7)
   q.box((x,-.446,(h+.558)/2),(.011,.008,.558-h),'thread')
def table(L):
 r=stage('FUR-01',L);hi=L==0;lo=L==2
 t=Part('BreadboardTop');stand=Part('SplayedTrestles');key=Part('KeyedRail');runner=Part('HarvestRunner')
 z=.794
 if lo:
  t.box((0,0,.748),(1.8,.90,.092),'honey',long=0)
  runner.box((.585,0,.7975),(.319,.897,.005),'denim')
 else:
  for i in range(5):
   t.box((0,.172*(i-2),.748),(1.628,.17,.092),'honey' if i in [0,2,4] else 'oak',.009 if hi else .004,long=0,cap='cut')
  for side in (-1,1):
   t.box((side*(.856 if hi else .857),0,.748),(.084 if hi else .086,.89 if hi else .90,.092),'oak',.008 if hi else 0,long=1,cap='cut')
   if hi:
    for j in [-1,0,1]:
     t.cyl((side*.851,j*.292,.789),(side*.851,j*.292,.7955),.013,'cut',10)
    for k in [-1,1]:
     t.box((side*.856,k*.417,.731),(.088,.062,.054),'bronze',.003)
     t.cyl((side*.856,k*.431,.731),(side*.856,k*.45,.731),.013,'gold',7)
  cloth(runner,L)
 for side in [-1,1]:
  x=.607*side
  stand.box((x,0,.648),(.149,.766,.121),'oak',.011 if hi else 0,long=1,cap='cut')
  stand.box((x,0,.101),(.15,.774,.118),'honey',.013 if hi else 0,long=1,cap='cut')
  for sy in [-1,1]:
   stand.beam((x,.302*sy,.107),(x,.096*sy,.621),.134,.14,'oak',.011 if hi else 0,cap='cut',dx=.84)
   stand.box((x,.294*sy,.048),(.141,.163,.096),'oak',.009 if hi else 0)
   if not lo:
    stand.box((x,.282*sy,.087),(.16,.073,.114),'bronze',.006 if hi else 0)
    stand.cyl((x+.062*side,.282*sy,.094),(x+.087*side,.282*sy,.094),.019,'gold',8 if hi else 4)
    stand.beam((x,.158*sy,.448),(x,.321*sy,.613),.10,.086,'honey',.006 if hi else 0)
    if hi:
     stand.cyl((x+.057*side,.164*sy,.456),(x+.082*side,.164*sy,.456),.018,'cut',9)
     stand.beam((x,.218*sy,.285),(x,.197*sy,.337),.144,.142,'honey',.008)
  stand.box((x,0,.28),(.151,.494,.11),'honey',.008 if hi else 0,long=1)
  if not lo:
   stand.box((x,0,.426),(.089,.106,.416),'oak',.013 if hi else 0)
   key.box((side*.707,0,.291),(.039,.094,.205),'oak',.004 if hi else 0,cap='cut')
   if hi:
    key.box((side*.707,0,.372),(.048,.098,.023),'gold')
    key.cyl((side*.727,0,.285),(side*.775,0,.285),.028,'cut',10)
    for j in [-1,1]:
     key.box((side*.741,j*.063,.282),(.048,.009,.127),'bronze')
    # Low seat-facing tenon and a pegged top rail.
    stand.box((x,-.375,.646),(.115,.027,.081),'honey',.004)
    stand.cyl((x,-.383,.646),(x,-.399,.646),.029,'bronze',10)
    stand.cyl((x,-.398,.646),(x,-.401,.646),.016,'gold',6)
 key.box((0,0,.28),(1.537,.119,.129),'oak',.01 if hi else 0,long=0,cap='cut')
 if not lo:
  for sy in (-1,1):
   stand.box((0,.269*sy,.675),(1.26,.064,.069),'honey',.008 if hi else 0,long=0)
  key.box((0,-.059,.278),(.239,.014,.088),'honey',.004 if hi else 0,long=0)
  if hi:
   gild(key,0,-.069,.278,.038,1)
   for s in (-1,1):
    key.cyl((s*.088,-.061,.278),(s*.088,-.071,.278),.011,'bronze',8)
 for p in [t,stand,key,runner]:print(p.name,p.tri());p.obj(r)
 boxcollider(r,(0,0,.4),(1.8,.9,.8))
 empty('SOCKET_Bowl',(-.108,-.172,z),r);empty('SOCKET_Seat',(-.108,-.45,.455),r)
 finish(r,'FUR-01',L)
if __name__=='__main__':
 for l in range(3):table(l)

