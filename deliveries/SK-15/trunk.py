"""FUR-06 • a dowelled blanket chest with a reserve linen stack, rotating lid, swing pull."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from objects import *
def chest(L):
 r=stage('FUR-06',L);hi=L==0;lo=L==2
 case=Part('DovetailBody');lid=Part('HingedLid',(0,.237,.421));pull=Part('PullRing',(0,-.239,.335));linen=Part('ReserveLinens')
 case.box((0,0,.062),(.954,.445,.062),'oak',.007 if hi else 0,long=0)
 for sx in [-1,1]:
  for sy in [-1,1]:
   x,y=.454*sx,.189*sy
   case.box((x,y,.208),(.092,.084,.416),'honey',.008 if hi else 0,cap='cut')
   if not lo:
    for z in ([.055,.365] if hi else [.365]):
     case.box((x,y,z),(.092,.095,.085),'iron',.007 if hi else 0)
     case.cyl((x,.231*sy,z),(x,.244*sy,z),.013,'gold',7 if hi else 4)
     if hi:case.cyl((.493*sx,y,z),(.5*sx,y,z),.013,'gold',6)
   if hi:
    lid.box((x,y,.484),(.092,.094,.06),'iron',.005)
    lid.cyl((x,.232*sy,.482),(x,.243*sy,.482),.011,'bronze',6)
  # Deep side panels and three staggered boards front and rear.
  if hi:
   for j in range(3):
    case.box((sx*.451,0,.139+j*.108),(.057,.333,.106),'honey' if j==1 else 'oak',.003,long=1)
    case.box((0,.194*sx,.139+j*.108),(.875,.055,.106),'oak' if j==1 else 'honey',.003,long=0)
  else:
   case.box((sx*.451,0,.246),(.057,.333,.316),'oak',long=1)
   case.box((0,.194*sx,.246),(.875,.055,.316),'honey',long=0)
  if not lo:
   case.box((0,sx*.196,.389),(.934,.065,.05),'oak',.004 if hi else 0,long=0)
   case.box((sx*.45,0,.389),(.088,.389,.05),'oak',.004 if hi else 0,long=1)
  if hi:
   # Recessed end handles. The two back straps rigidly join the lid.
   case.box((sx*.482,0,.26),(.014,.135,.07),'bronze',.003,long=1)
   case.beam((sx*.495,-.067,.237),(sx*.495,.067,.237),.009,.019,'gold',.002)
   lid.box((sx*.314,.013,.534),(.046,.417,.018),'iron',.004,long=1)
   for y in (-.16,.172):lid.cyl((sx*.314,y,.54),(sx*.314,y,.55),.008,'gold',6)
  if not lo:
   case.box((sx*.314,.225,.363),(.071,.021,.078),'iron')
   case.cyl((sx*.314-.055,.237,.421),(sx*.314+.055,.237,.421),.013,'bronze',8)
   for w in (-1,1):
    lid.box((sx*.314+.072*w,.23,.451),(.028,.038,.057),'iron')
    if hi:lid.cyl((sx*.314+.072*w-.014,.237,.421),(sx*.314+.072*w+.014,.237,.421),.012,'bronze',6)
 if hi:
  for i in range(4):
   lid.box((0,-.164+i*.11,.473),(.973,.109,.103),'oak' if i==2 else 'honey',.009,long=0)
  for sign in [-1,1]:
   lid.box((.449*sign,.001,.485),(.087,.447,.109),'oak',.008,long=1,cap='cut')
 else:
  lid.box((0,0,.484),(.987,.438,.121),'oak',.01 if not lo else 0,long=0)
  lid.box((0,0,.541),(.978,.414,.018),'honey',long=0)
 if not lo:
  case.box((0,-.228,.338),(.089,.015,.091),'iron',.004 if hi else 0)
  case.cyl((-.052,-.237,.335),(.052,-.237,.335),.013,'bronze',8)
  n=12 if hi else 7
  pull.tube([(.046*sin(tau*j/n),-.239,.286+.048*cos(tau*j/n)) for j in range(n)],.011,'gold',6 if hi else 4,closed=True)
  gild(case,0,-.222,.204,.046,L,'oak',False)
  leafspray(case,0,-.229,.167,.403,L)
 else:case.box((0,-.235,.337),(.088,.03,.083),'iron')
 # Folded stack stays below the jamb so a lid can actually close.
 if not lo:
  for i in range(3):
   textile(linen,(-.188,.009,.136+i*.088),(.388,.278,.083),'cloth',12 if hi else 8,4 if hi else 3,0,i*1.1)
   if hi:linen.box((-.191,-.128,.137+i*.088),(.285,.006,.012),'thread',long=0)
  textile(linen,(.20,.005,.22),(.319,.294,.247),'denim',12 if hi else 8,5 if hi else 3,0,2)
  linen.box((.205,0,.349),(.088,.272,.017),'thread',.005 if hi else 0,long=1)
  linen.box((.205,-.151,.235),(.088,.014,.234),'thread')
  if hi:linen.beam((.205,-.129,.35),(.205,-.149,.341),.088,.014,'thread',0)
 else:
  linen.box((0,0,.218),(.74,.283,.221),'cloth')
  case.box((0,.235,.395),(.514,.03,.032),'iron')
 for p in [case,lid,pull,linen]:print(p.name,p.tri());p.obj(r)
 bpy.data.objects['HingedLid']['open_x_deg']=-104
 boxcollider(r,(0,0,.275),(1,.5,.55));empty('SOCKET_Lift',(0,-.213,.481),r)
 empty('SOCKET_Linen',(-.201,-.069,.36),r)
 finish(r,'FUR-06',L)
if __name__=='__main__':
 for l in range(3):chest(l)

