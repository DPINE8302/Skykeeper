"""FUR-04. Scion relief and a hand-bound runner. The root is on the floor."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from objects import *
def runner(q,L):
 path=[(-.682,.344),(-.68,.45),(-.655,.497),(-.578,.511),(-.39,.515),(-.20,.51),(0,.518),(.33,.514),(.54,.512),(.633,.502),(.674,.477),(.685,.417),(.685,.278)]
 if L:path=[path[i] for i in (0,2,3,7,9,10,12)]
 K=6 if not L else 2
 q.start();length=0
 for i,(x,z) in enumerate(path):
  for j in range(K+1):
   y=-.652+.45*j/K
   q.verts([(x,y,z-.005+.002*sin(7*x+35*y)+.002*sin(19*x+20*y))])
 for i,((x,z),(x1,z1)) in enumerate(zip(path,path[1:])):
  nextlen=length+math.hypot(x1-x,z1-z)
  for j in range(K):
   a=i*(K+1)+j;b=a+K+1;v=length/.565;w=nextlen/.565
   q.face([a,b,b+1,a+1],'crest',crest_uv(q,'crest',[(j/K, v),(j/K,w),((j+1)/K,w),((j+1)/K,v)]),True)
  length=nextlen
 if not L:
  for side,z,x in [(1,.278,.685),(-1,.344,-.682)]:
   for i in range(9):
    y=-.64+.052*i
    q.cyl((x,y,z-.002),(x+side*.003,y+.008*sin(i),z-.034-.012*cos(i*4)) , .008,'thread',4)
def bed(L):
 r=stage('FUR-04',L);hi=L==0;lo=L==2
 a=Part('CarvedFrame');b=Part('Bedding');c=Part('ScionRunner');h=Part('HeadCrest')
 # Four posts frame two arc profiles; back posts carry a brass acorn.
 for s in (-1,1):
  x=.633*s
  for side,z in [(-1,.47),(1,.747)]:
   y=side*.983
   a.box((x,y,z*.5),(.134,.134,z),'oak',.012 if hi else 0,cap='cut')
   if not lo:
    for elev in ([.066,z-.044] if hi else [z-.044]):
     a.box((x,y,elev),(.133,.133,.042),'honey',.008 if hi else 0)
    suncap(a,x,y,z,.041,L)
    if hi:
     a.box((x,y-.064,z*.51),(.071,.005,max(.15,z-.22)),'honey')
     a.cyl((x,y-.066,z-.043),(x,y-.067,z-.043),.012,'gold',6)
  a.box((s*.558,0,.257),(.085,1.99,.16),'honey',.008 if hi else 0,long=1)
  if hi:a.box((s*.599,0,.211),(.009,1.975,.024),'oak',long=1)
 a.box((0,0,.285),(1.195,1.94,.066),'oak',long=0)
 u=np.linspace(.572,-.572,[15,7,5][L])
 f=lambda x:.655+.195*(1-(x/.572)**2)**1.35
 head=[(-.572,.195),(.572,.195)]+[(float(x),float(f(x))) for x in u]
 plate(a,head,.957,.074,'oak','honey')
 g=lambda x:.454-.078*(x/.572)**2
 plate(a,[(-.572,.123),(.572,.123)]+[(float(x),float(g(x))) for x in u],-1.022,.065,'honey','oak')
 if not lo:
  a.tube([(x,.958,f(x)-.023) for x in u],.019,'honey',6 if hi else 4)
  a.tube([(x,-1.025,g(x)-.018) for x in u],.015,'oak',6 if hi else 4)
  a.box((0,-1.025,.155),(1.136,.018,.032),'oak',long=0)
  gild(h,0,.958,.688,.117,L)
  gild(h,0,-1.026,.276,.082,L)
  if hi:
   leafspray(h,0,-1.036,.233,.54,L)
   leafspray(h,0,.935,.633,.51,L)
 else:gild(h,0,.958,.688,.103,L)
 if not lo:
  b.box((0,0,.361),(1.246,1.907,.108),'cloth',.024 if hi else .009,long=1)
  b.box((0,-.199,.445),(1.317,1.478,.111),'cloth',.038 if hi else .022,long=1)
  for s in [-1,1]:
   textile(b,(.295*s,.724,.483),(.555,.354,.135),'cloth',12 if hi else 8,4 if hi else 3,21,4*s)
   if hi:textile(b,(s*.183,.533,.536),(.32,.135,.192),'denim',8,4,-16,-4*s)
  if hi:
   b.box((0,.39,.504),(1.325,.115,.037),'cloth',.013,long=0)
   b.box((0,.34,.523),(1.286,.009,.004),'thread',long=0)
  runner(c,L)
 else:
  b.box((0,0,.403),(1.312,1.928,.182),'cloth')
  b.box((0,.701,.545),(1.163,.356,.132),'cloth')
  c.box((0,-.431,.497),(1.326,.449,.017),'denim')
 for t in [a,b,c,h]:print(t.name,t.tri());t.obj(r)
 boxcollider(r,(0,0,.26),(1.4,2.1,.52));empty('SOCKET_Sit',(.603,.091,.503),r)
 finish(r,'FUR-04',L)
if __name__=='__main__':
 for l in range(3):bed(l)
