"""AGR-06. Air circulating between juice-marked trays; original geometric dried apple rings."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from objects import *
levels=(.406,.850)
def frame(root,L):
 q=Part('OrchardRack')
 for s in (-1,1):
  x=.693*s
  for t in (-1,1):
   y=t*.240
   q.box((x,y,.51),(.086,.092,1.02),'pine',.013 if not L else 0,2,'grey')
   if not L:
    q.box((x,y,.082),(.101,.102,.145),'feet',.014)
    q.box((x,y,.159),(.093,.105,.02),'gold',.006)
  for z in levels:q.box((s*.63,0,z-.023),(.068,.504,.042),'oil',.003 if not L else 0,1,'grey')
  for z in levels:q.box((s*.637,.003,z+.099),(.052,.498,.027),'pine',0,1,'grey')
  if L!=2:
   q.beam((x,-.222,.235),(x,.222,.962),.054,.063,'light',.006 if not L else 0,cap='grey')
   q.box((x,.004,.203),(.066,.486,.057),'pine',0,1,'grey')
  if not L:
   for z in [.206,.384,.830,1.041]:
    q.cyl((x,-.27,z),(x,-.296,z),.018,'gold',6,False)
 q.box((0,.275,.248),(1.378,.050,.097),'oil',0,0,'grey')
 q.box((0,-.238,1.043),(1.5,.089,.114),'light',.008 if not L else 0,0,'grey')
 q.box((0,.246,1.04),(1.496,.096,.102),'light',.007 if not L else 0,0,'grey')
 if L<2:
  q.box((0,-.283,1.032),(1.283,.009,.064),'blue',0,0)
  for s in (-1,1):
   q.box((0,-.287,1.032+s*.033),(1.305,.008,.006),'gold',0,0)
   q.beam((0,.281+s*.002,.28),(s*.626,.281+s*.002,.988),.028,.047,'pine',.003 if not L else 0,u=Y)
   if not L:
    for j in range(5):
     x=s*(.163+j*.102)
     for t in (-1,1):
      pts=[(x-.026*s,1.033),(x+.021*s,1.033+t*.021),(x+.039*s,1.033+t*.018),(x+.004*s,1.033)]
      if t*s>0:pts.reverse()
      q.start();q.verts([(a,-.288,b) for a,b in pts]);q.face([0,1,2,3],'gold')
  q.box((0,-.288,1.036),(.178,.007,.093),'gold',0,0)
  tag(q,0,-.292,1.036,.151,.081,'stamp')
 q.obj(root)
def tray(root,L,n,z):
 org=empty('Slide_'+n,(0,0,z),root);org['service_m']=.29
 p=Part('Slats_'+n)
 if L<=1:
  count=10 if L==0 else 6
  for j in range(count):
   p.box((0,(j-(count-1)*.5)*(.435/count),.023),(1.20,.383/count,.018),'air' if j%3 else 'light',0,0,'grey')
  for x in [-.478,0,.478] if not L else [-.423,.423]:
   p.box((x,0,.007),(.031,.436,.014),'oil',0,1)
  for s in (-1,1):
   p.box((.612*s,0,.034),(.036,.436,.068),'pine',.005 if not L else 0,1,'grey')
   p.box((0,.240*s,.036),(1.264,.044,.072),'light',.006 if not L else 0,0,'grey')
  loop(p,0,-.284 if L==0 else -.282,.042,.124,L)
 else:
  p.box((0,0,.016),(1.264,.524,.032),'air',0,0)
  p.box((0,-.276,.034),(.291,.048,.039),'rub',0,0)
 p.obj(org)
 empty('SOCKET_'+n+'_pull',(0,-.30,.042),org)
 rings=Part('Harvest_'+n)
 rng=random.Random(588+int(z*100))
 for j in range(2):
  for i in range(5):
   if L==1 and ((i==1 and j==1) or (i==4 and not j)):continue
   if L==2:continue
   x=(i-2)*.227+rng.uniform(-.018,.018);y=(j-.5)*.216+rng.uniform(-.009,.009)
   r=rng.uniform(.072,.087);h=rng.uniform(.019,.03)
   if L==0:
    rings.lathe((x,y,.032),[(r,0),(r,h),(.021,h),(.021,0)],['rind','pulp','rind','pulp'],7,close=True,cap=False,phase=rng.random(),ey=.95)
   else:rings.lathe((x,y,.032),[(r,0),(r,h)],['rind','pulp'],5)
 if L<2:rings.obj(org)
for L in range(3):
 root=stage('AGR-06',L);frame(root,L)
 for n,z in zip(['Low','High'],levels):tray(root,L,n,z)
 boxcollider(root,(0,0,.55),(1.5,.6,1.1));finish(root,'AGR-06',L)
