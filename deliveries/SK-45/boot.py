"""HOM-05. A two-tier pine shoe drain with separate full-volume wet working boots."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from objects import *
def fixture(root,L):
 q=Part('DrainRack')
 for s in [-1,1]:
  for y in [-.041,-.407]:
   x=s*.391
   q.box((x,y,.27),(.077,.075,.54),'pine',.009 if not L else 0,2,'grey')
   if L<2:
    q.box((x,y,.067),(.087,.08,.105),'pineleg',.006 if not L else 0,2)
    if not L:
     q.box((x,y,.13),(.085,.081,.025),'bronze',.006)
     for z in [.108,.4,.484]:
      q.cyl((x,y-.035,z),(x,y-.043,z),.014,'gold',8)
  if L<2:
   q.box((s*.391,-.225,.509),(.086,.406,.044),'pine',.006 if not L else 0,1,'grey')
   q.beam((s*.39,-.377,.092),(s*.39,-.063,.390),.052,.048,'pineleg',.005 if not L else 0,cap='grey')
   for z in [.055,.394]:
    q.box((s*.358,-.225,z-.010),(.073,.361,.037),'pineleg',.004 if not L else 0,1,'grey')
 for z in [.071,.410]:
  if L<2:
   for i in range(7 if not L else 4):
    step=.372/(7 if not L else 4)
    q.box((0,-.225+step*(i-(3 if not L else 1.5)),z),(.725,.82*step,.028),'pine' if i%3 else 'pineleg',0,0,'grey')
  else:q.box((0,-.225,z),(.733,.39,.028),'pine',0,0)
 q.box((0,-.024,.524),(.90,.048,.152),'pine',.006 if not L else 0,0,'grey')
 q.box((0,-.428,.404),(.728,.044,.049),'pineleg',.004 if not L else 0,0,'grey')
 if L<2:
  q.box((0,-.051,.531),(.735,.012,.067),'blue',.002 if not L else 0,0)
  cross(q,0,-.062,.531,.052,L)
  q.box((0,-.191,.034),(.684,.339,.016),'bronze',0,0)
  if not L:
   for s in (-1,1):
    for j in range(3):
     x=s*(.131+j*.083)
     plate(q,[(x-.024,.531),(x,.515),(x+.024,.531),(x,.547)],-.065,.013,'gold','gold')
    q.box((.331*s,-.196,.045),(.018,.335,.022),'bronze',0,1)
    q.box((s*.358,-.217,.427),(.031,.269,.029),'gold',.003,1)
 q.obj(root)
def boot(root,L,s):
 # Elliptical sections shift from a scuffed forefoot to a narrow ankle, then curl inside the cuff.
 title='StormBoot_'+('R' if s>0 else 'L')
 org=empty('Move_'+title,(s*.125,-.235,.085),root)
 org.rotation_euler.z=radians(-3*s)
 q=Part(title)
 if L==0:
  profile=[(0,.066,.146,-.004),(.021,.07,.155,-.004),(.029,.068,.153,-.004),(.058,.066,.149,-.003),
   (.072,.062,.131,.007),(.08,.058,.112,.019),(.104,.056,.079,.043),(.117,.058,.076,.057),
   (.128,.052,.068,.061),(.151,.057,.071,.057),(.20,.062,.076,.05),(.219,.066,.078,.051),
   (.225,.073,.082,.052),(.247,.073,.081,.052),(.253,.065,.076,.052),(.253,.055,.065,.052),
   (.213,.054,.062,.051),(.132,.044,.053,.061),(.097,.046,.062,.036)]
  palette=['mud','old','rub','rub','leather','leather','rub','old','leather','leather','leather','old','blue','rub','rub','old','old','old','old']
  n=12
 elif L==1:
  profile=[(0,.065,.145,0),(.023,.072,.15,0),(.065,.067,.14,.004),(.118,.052,.072,.053),
   (.219,.064,.078,.051),(.251,.071,.081,.052),(.253,.053,.064,.052),(.120,.041,.052,.052)]
  palette=['mud','rub','leather','leather','blue','rub','old','old'];n=9
 else:
  profile=[(0,.067,.147,0),(.062,.067,.147,0),(.112,.056,.071,.054),(.219,.066,.077,.052),(.253,.067,.079,.052)]
  palette=['mud','leather','leather','blue','old'];n=6
 q.start()
 for h,w,d,c in profile:
  q.verts([(w*cos(a),c+d*sin(a),h) for a in np.linspace(0,tau,n,endpoint=False)])
 q.face(list(reversed(range(n))),'mud')
 t=0.
 for j in range(len(profile)-1):
  A=j*n;B=A+n;delta=math.dist(profile[j],profile[j+1])
  for i in range(n):
   k=(i+1)%n
   dx=(tau*.080)/n
   q.face([A+i,A+k,B+k,B+i],palette[j],[(dx*i,t),(dx*(i+1),t),(dx*(i+1),t+delta),(dx*i,t+delta)],smooth=j>1 and j not in (11,13,14))
  t+=delta
 q.face(list(range(len(profile)*n-n,len(profile)*n)),'old')
 if L<2:
  q.box((0,-.027,.229),(.038,.015,.036),'gold',.004 if not L else 0,1)
  if not L:
   q.box((0,-.035,.229),(.025,.006,.021),'old',0,1)
   q.box((0,-.04,.229),(.01,.005,.028),'gold',0,2)
   q.tube([(-.023,.12,.244),(-.022,.136,.263),(0,.139,.269),(.023,.136,.263),(.022,.12,.244)],.006,'rub',6,Y)
   for j in (5,6,7):
    h,w,d,y=profile[j];end=y-.57*d
    q.tube([(-.035,end,h),(-.021,y-.925*d,h),(0,y-d-.004,h),(.021,y-.925*d,h),(.035,end,h)],.004,'gold',4,Z)
   # Toe streaks stay on top of the layered wet leather rather than the boot interior.
   for y,z in [(-.147,.036),(-.150,.029)]:
    q.cyl((-.018,y,z),(.018,y-.005,z+.006),.003,'mud',5)
 q.obj(org);empty('GRIP_'+title,(0,-.15,.064),org)
for L in range(3):
 root=stage('HOM-05',L);fixture(root,L)
 for s in [-1,1]:boot(root,L,s)
 boxcollider(root,(0,-.225,.3),(.9,.45,.6));finish(root,'HOM-05',L)
