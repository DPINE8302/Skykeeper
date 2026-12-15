"""KIT-02 • lidded bread crock with ring foot, low fitted flange, pulled loop and two-colour grain stamps."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from objects import *
def section(q,n,sec,horiz,mats,wrap=None):
 q.start();k=len(sec)-1
 for radius,h in sec:
  q.verts([(radius*cos(tau*i/n),radius*sin(tau*i/n),h) for i in range(n)])
 q.face(list(range(n-1,-1,-1)),horiz[0]);q.face(list(range(n*k,n*(k+1))),horiz[1])
 for j in range(k):
  m=mats.get(j,mats[-1])
  for i in range(n):
   u=j*n+i;v=j*n+(i+1)%n
   uv=None
   if wrap and wrap[0]<=j<wrap[1]:
    a,b,count,m=wrap
    t,w=[(sec[jj][1]-sec[a][1])/(sec[b][1]-sec[a][1]) for jj in (j,j+1)]
    x=count*i/n;y=count*(i+1)/n
    uv=crest_uv(q,m,[(x,1-t),(y,1-t),(y,1-w),(x,1-w)])
   q.face([u,v,v+n,u+n],m,uv,smooth=abs(sec[j][1]-sec[j+1][1])>.0005)
def crock(L):
 r=stage('KIT-02',L);hi=L==0;lo=L==2
 body=Part('BreadJar');lid=Part('BreadLid',(0,0,.18));loop=Part('PullHandle')
 if hi:
  n=28
  sec=[(.107,.006),(.115,0),(.139,0),(.144,.005),(.144,.013),(.141,.017),(.15,.020),(.164,.024),(.174,.039),(.18,.06),(.185,.090),(.184,.116),(.181,.137),(.178,.144),(.18,.149),(.188,.154),(.19,.162),(.189,.174),(.184,.18),(.164,.18),(.16,.175),(.162,.158),(.165,.133),(.169,.098),(.164,.063),(.15,.038),(.132,.024),(.103,.021)]
  mats={-1:'rim',0:'clay',1:'clay',2:'clay',3:'burn',4:'blue',5:'gold',6:'blue',7:'biscuit',13:'gold',14:'blue',15:'blue',16:'blue',17:'gold',18:'biscuit'};wrap=(8,13,10,'leaf')
  cap=[(.128,.166),(.148,.166),(.153,.17),(.153,.178),(.155,.18),(.183,.18),(.19,.185),(.19,.191),(.185,.198),(.178,.201),(.162,.203),(.156,.21),(.136,.216),(.089,.218),(.052,.219)]
  colors={-1:'biscuit',0:'clay',1:'clay',5:'blue',6:'gold',7:'blue',8:'blue',9:'gold',11:'blue',12:'blueglass',13:'blue'}
 elif not lo:
  n=16
  sec=[(.137,0),(.147,.018),(.173,.035),(.184,.088),(.179,.144),(.19,.16),(.185,.18),(.163,.18),(.16,.161),(.168,.09),(.145,.035),(.099,.022)]
  mats={-1:'rim',0:'clay',1:'blue',4:'blue',5:'blue',6:'gold'};wrap=(2,4,10,'leaf')
  cap=[(.146,.166),(.151,.18),(.184,.18),(.19,.192),(.181,.199),(.14,.214),(.08,.219)]
  colors={-1:'biscuit',0:'clay',2:'blue',3:'gold',5:'blueglass'}
 else:
  n=8
  sec=[(.14,0),(.19,.089),(.185,.18),(.157,.18),(.158,.092),(.11,.023)]
  mats={-1:'rim',0:'biscuit',1:'blue'}
  wrap=None;cap=[(.145,.166),(.15,.18),(.185,.18),(.19,.198),(.07,.218)]
  colors={-1:'biscuit',0:'clay',2:'blue',3:'blueglass'}
 section(body,n,sec,('clay','rim'),mats,wrap)
 section(lid,n,cap,('clay','blueglass'),colors)
 arc=[(-.074,0,.206),(-.072,0,.236),(-.059,0,.258),(-.035,0,.268),(0,0,.268),(.035,0,.268),(.059,0,.258),(.072,0,.236),(.074,0,.206)]
 if L==1:arc=[arc[j] for j in [0,2,3,4,5,6,8]]
 if lo:arc=[arc[j] for j in [0,3,4,5,8]]
 loop.tube(arc,.012,'gold',8 if hi else 6 if not lo else 4,Y)
 if hi:
  for sign in [-1,1]:
   loop.lathe((.073*sign,0,0),[(.024,.212),(.024,.22),(.019,.225),(.012,.227)],'bronze',8)
 # Preserve the same top datum across loop simplifications.
 scale=.074/(max(v.z for v in loop.v)-.206)
 for v in loop.v:v.z=.206+(v.z-.206)*scale
 body.obj(r);l=lid.obj(r);handle=loop.obj(l);handle.location=(0,0,-.18)
 empty('SOCKET_Grip',(0,0,.088),l)
 empty('SOCKET_Crumb',(0,0,.036),r)
 r['collision']='Loose serving crock, no solid collision.'
 finish(r,'KIT-02',L)
if __name__=='__main__':
 for L in range(3):crock(L)
