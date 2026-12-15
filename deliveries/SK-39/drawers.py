"""AGR-08. Pine seed cabinet; the upper-right Cloudwood register remains on the carcase."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from objects import *
heights=(.152,.465,.778)
def shell(root,L):
 q=Part('Cabinet')
 for s in (-1,1):
  if L<2:
   for t in (-1,1):
    q.beam((s*.47,t*.190,0),(s*.47,t*.190,.133),.086,.091,'feet',.010 if L==0 else 0,cap='grey',wx=1.43,dx=1.29)
    if not L:q.box((s*.47,t*.190,.072),(.121,.116,.028),'gold',.01)
  q.box((s*.506,.016,.585 if L==2 else .609),(.056,.532,1.17 if L==2 else 1.016),'oil',.007 if not L else 0,2,'grey')
  if L<2:
   for t in (-1,1):
    q.box((s*.536,.18*t,.6),(.02,.055,.962),'pine',0,2)
   q.box((s*.536,.002,.6),(.014,.301,.827),'pine',.003 if not L else 0,2)
  if not L:
   for z in (.143,.44,.752,1.077):q.cyl((s*.506,-.245,z),(s*.506,-.256,z),.011,'gold',7)
   q.box((s*.508,-.247,.611),(.015,.012,.899),'blue',0,2)
 q.box((0,.280,.605),(1.018,.040,.985),'oil',0,0,'grey')
 q.box((0,.009,.606),(.034,.494,.964),'oil',0,2,'grey')
 for z in heights:
  q.box((0,.008,z-.019),(.965,.511,.034),'pine',0,0,'grey')
 if L<2:
  q.box((0,.012,.11),(1.088,.538,.05),'oil',.007 if not L else 0,0,'grey')
  q.box((0,-.009,1.111),(1.054,.492,.098),'oil',0,0,'grey')
  q.box((0,-.258,1.112),(1.031,.018,.076),'blue',0,0)
  for s in (-1,1):
   q.box((0,-.267,1.112+s*.037),(1.042,.009,.007),'gold',0,0)
   q.box((s*.248,-.269,1.112),(.158,.01,.067),'gold',0,0)
   tag(q,s*.248,-.275,1.112,.144,.057,'cloud' if s>0 else 'label')
  if not L:
   for x in [-.417,-.087,.087,.417]:
    plate(q,[(x-.024,1.112),(x,1.092),(x+.024,1.112),(x,1.132)],-.279,.014,'gold','gold')
 q.box((0,.005,1.171),(1.1,.564,.058),'pine',.009 if not L else 0,0,'grey')
 q.obj(root)
 empty('TAG_Cloudwood',(.248,-.276,1.112),root)
def drawer(root,L,row,s):
 x=s*.2475;z=heights[row];n=('West' if s<0 else 'East')+str(row+1)
 org=empty('Slide_'+n,(x,0,z),root);org['service_m']=.298;org['removal_m']=.545
 p=Part('Bin_'+n)
 if L<2:
  p.box((0,-.226,.132),(.444,.038,.264),'pine',.008 if not L else 0,0,'grey')
  p.box((0,.009,.011),(.435,.432,.022),'oil',0,0)
  p.box((0,.234,.114),(.436,.022,.226),'light',0,0,'grey')
  for t in (-1,1):
   p.box((t*.209,.009,.122),(.021,.437,.218),'pine',0,1,'grey')
   if not L:
    p.box((t*.211,-.244,.127),(.009,.012,.169),'rub',0,2)
    p.cyl((t*.175,-.242,.195),(t*.175,-.252,.195),.012,'gold',6)
  loop(p,0,-.284 if not L else -.282,.078,.074,L)
  p.box((0,-.248,.184),(.162,.011,.089),'bronze',.003 if L==0 else 0,0)
  tag(p,0,-.254,.184,.144,.076,['stamp','label','cloud'][row] if s>0 else ['label','stamp','label'][row])
 else:
  # Far shell is a thin-sided, open U, not for interaction.
  p.start();p.verts([(x,y,z) for z in (0,.256) for x,y in [(-.222,-.245),(.222,-.245),(.222,.245),(-.222,.245)]])
  for f in [(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:p.face(f,'pine')
  p.box((0,-.271,.073),(.175,.058,.041),'rub',0,0)
 p.obj(org)
 empty('SOCKET_'+n+'_pull',(0,-.30,.078),org)
 if (s,row) in [(-1,2),(1,1),(-1,0)] and L!=2:
  q=Part('Seed_'+n)
  q.beam((0,.008,.022),(0,.008,.152),.394,.423,'seed',0,cap='seed',wx=.962,dx=.954)
  if L==0:
   rng=random.Random(3890+row)
   for j in range(3):
    for i in range(4):
     px=(i-1.5)*.088+rng.uniform(-.019,.019);py=(j-1)*.119+rng.uniform(-.021,.021)
     c=V((px,py,.153));t=rng.uniform(0,math.pi);u=V((cos(t),sin(t),0));v=V((-sin(t),cos(t),0))
     q.start();q.verts([c+u*.024,c+v*.011,c-u*.024,c-v*.011,c+Z*.011,c-Z*.006])
     for k in range(4):
      for f in [[k,(k+1)%4,4],[(k+1)%4,k,5]]:q.face(f,'pulp' if (i+j+row)%3 else 'sprout')
  q.obj(org)
for L in range(3):
 root=stage('AGR-08',L);shell(root,L)
 for row in range(3):
  for s in [-1,1]:drawer(root,L,row,s)
 boxcollider(root,(0,0,.60),(1.1,.60,1.20));finish(root,'AGR-08',L)
