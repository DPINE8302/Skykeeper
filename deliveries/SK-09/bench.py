"""SK-09 · Hearthside scion station, L-02. Model in metres; -Y front, +Z up."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from meshkit import *
def leaf(q,start,end,hw,flip=1,lo=False):
 a=V(start);b=V(end);v=b-a;side=v.cross(Z).normalized();m=a+v*.46;u=Z*(.011*flip)
 q.start()
 if lo:
  q.verts([a,m+side*hw,b,m-side*hw])
  q.face([0,1,2,3],'leaf');return
 q.verts([a,m+side*hw+u*.42,m+u,m-side*hw+u*.55,b,m-u*.35])
 for f in [[0,1,2],[0,2,3],[2,1,4],[2,4,3],[0,5,1],[0,3,5],[5,4,1],[5,3,4]]:
  q.face(f,'leaf')
 q.cyl(a,m+u,.00135,'pine',4);q.cyl(m+u,b,.00092,'pine',4)
def bench(L):
 R=stage('AGR-04',L);hi=L==0;mid=L==1;lo=L==2
 b=Part('PineTrestles');s=Part('WorkSurface')
 d=Part('Drawer',(0,-.279,.677));sprig=Part('Scion',(-.187,-.146,.854));kit=Part('BindingCradle');gauge=Part('Gauge',(-.421,-.102,.832))
 for a in [-1,1]:
  x=.546*a
  for p in [-1,1]:
   y=.256*p
   b.beam((.594*a,y,.039 if not lo else .018),(x,.157*p,.744),.107,.096,'pine',.011 if hi else 0,cap='end' if hi else None,wx=1.06)
   if not lo:
    b.box((.594*a,y,.044),(.137,.137,.088),'toast',.015 if hi else 0)
    if hi:b.box((.594*a,y,.068),(.141,.14,.025),'gold')
    if hi:
     b.cyl((.644*a,y,.051),(.67*a,y,.051),.019,'bronze',6)
     b.beam((.571*a,.206*p,.383),(.565*a,.199*p,.465),.12,.108,'toast',.008)
   else:b.box((.594*a,y,.05),(.13,.13,.1),'toast')
  b.box((x,0,.705),(.141,.615,.118),'toast',.009 if hi else 0,long=1,cap='end' if hi else None)
  if not lo:
   b.box((.578*a,0,.266),(.089,.51,.096),'pine',.008 if hi else 0,long=1)
   if hi:
    for p in [-1,1]:
     b.box((x,.279*p,.705),(.153,.059,.125),'gold',.008,long=1)
     b.cyl((x,.303*p,.705),(x,.32*p,.705),.033,'bronze',8)
     b.cyl((x,.319*p,.705),(x,.325*p,.705),.017,'gold',6)
   b.box((.328*a,.015,.655),(.06,.49,.186),'toast')
   b.box((.307*a,.022,.581),(.065,.49,.034),'pine')
 if not lo:
  b.box((0,0,.267),(1.316,.091,.083),'toast',.006 if hi else 0,long=0,cap='end' if hi else None)
  for a in [-1,1]:
   b.box((.619*a,0,.266),(.057,.118,.105),'gold',long=0)
   b.cyl((.619*a,0,.295),(.619*a,0,.35),.024,'toast',6)
  b.box((0,.248,.672),(.95,.051,.149),'pine',long=0)
  for sy in [-1,1]:
   b.beam((.49*sy,.011,.281),(.24*sy,.011,.57),.055,.072,'pine',.005 if hi else 0)
 else:b.box((0,0,.267),(1.3,.1,.085),'toast',long=0)
 if hi or mid:
  for j in range(5):
   s.box((0,-.28+j*.14,.786),(1.5,.14 if j in (0,4) else .137,.074),'pine' if j in [0,2,3] else 'toast',.006 if hi else 0,long=0,cap='end' if hi else None)
  for a in [-1,1]:
   s.box((.663*a,0,.79),(.043,.699,.069),'bronze',long=1)
   if hi:
    for i in range(5):s.cyl((.663*a,-.28+i*.14,.823),(.663*a,-.28+i*.14,.827),.008,'gold',6)
 else:s.box((0,0,.786),(1.50,.7,.074),'pine',long=0)
 # Drawer opens into the clear front aisle; face remains inside worktop shadow.
 d.box((0,-.267,.676),(.657,.057,.134),'pine',.011 if hi else 0,long=0)
 if not lo:
  d.box((0,-.300,.676),(.512,.014,.087),'toast',.005 if hi else 0,long=0)
  d.box((0,-.309,.676),(.285,.012,.055),'blue',.004 if hi else 0,long=0)
  for side in [-1,1]:
   d.cyl((.091*side,-.314,.676),(.091*side,-.337,.676),.019,'gold',8 if hi else 5)
   d.box((.281*side,-.029,.67),(.023,.422,.106),'pine',long=1)
  d.box((0,-.023,.619),(.561,.44,.022),'toast')
  d.box((0,.182,.67),(.562,.019,.106),'pine',long=0)
  d.cyl((-.105,-.335,.676),(.105,-.335,.676),.014,'gold',8 if hi else 5)
  if hi:
   for i in [-1,1]:
    d.box((.268*i,-.303,.676),(.034,.01,.106),'gold')
    d.box((.091*i,-.029,.654),(.009,.382,.05),'pine')
   for i in range(4):
    x=-.172+.009*i;y=-.193+.056*i
    d.cyl((x-.032,y,.642),(x+.04,y,.642),.009,'toast',5)
    d.cyl((x+.018,y,.642),(x+.037,y,.642),.012,'blue',5)
   d.lathe((.175,0,.629),[(.071,.002),(.071,.045),(.038,.045),(.038,.002)],'braid',12,cap=False)
 else:
  d.box((0,-.317,.677),(.177,.042,.06),'gold')
  d.box((0,-.02,.662),(.55,.43,.07),'toast')
 # Removable cloth mat, pinned fork, split clamp and folded nursery tag.
 kit.box((0,-.05,.828),(.691,.412,.010),'cloth',long=0)
 if not lo:
  for i in [-1,1]:
   kit.box((.316*i,-.05,.834),(.016,.411,.003),'blue',long=1)
   kit.box((.297*i,-.05,.834),(.003,.411,.002),'gold',long=1)
  for x in [-.164,.033]:
   y=-.146+.452*(x+.187)
   kit.box((x,y,.841),(.04,.084,.018),'toast',.003 if hi else 0,long=1)
   for sign in [-1,1]:kit.box((x,y+.024*sign,.853),(.023,.017,.03),'gold')
   if hi:kit.cyl((x,y+.035,.853),(x,y+.055,.853),.008,'bronze',6)
  kit.box((-.121,-.205,.837),(.092,.038,.008),'gold',long=0)
  kit.box((-.121,-.205,.843),(.078,.026,.005),'blue',long=0)
 # Spring scion: hand laid V crotches, knuckles and eight independent leaf volumes.
 org=V((-.187,-.146,.854))
 shoot=[org,V((-.107,-.111,.859)),V((-.023,-.072,.855)),V((.067,-.032,.856)),V((.134,.01,.872)),V((.194,.056,.871))]
 if lo:
  sprig.cyl(shoot[0],shoot[-1],.014,'toast',5)
  for i,k in [(2,-1),(3,1),(4,-1),(5,1)]:leaf(sprig,shoot[i],shoot[i]+V((.057,k*.065,.018)),.031,1,True)
 else:
  sprig.tube(shoot,.0085,'toast',7 if hi else 4,w=Z)
  for i,(a,z) in enumerate([(.061,.883),(-.115,.872),(.053,.89),(-.087,.871),(.066,.888),(-.066,.881)]):
   base=shoot[2+i//2];end=V((base.x+.08,base.y+a,z))
   sprig.cyl(base,base.lerp(end,.26),.0036,'toast',5)
   leaf(sprig,base.lerp(end,.21),end,.031 if i<3 else .033,1,not hi)
  leaf(sprig,shoot[-1],(.286,.124,.896),.032,-1,not hi)
  leaf(sprig,shoot[-1],(.273,.023,.891),.031,1,not hi)
  if hi:
   for i in range(3):
    a=org.lerp(shoot[1],.67+.085*i);sprig.cyl(a,a+V((.005,.002,.0003)),.012,'braid',7)
   sprig.cyl((-.124,-.116,.85),(-.12,-.187,.843),.0022,'braid',5)
 # Graduated gauge and spool. Lamp zone on right is intentionally empty.
 if not lo:
  gauge.box((-.436,-.046,.831),(.048,.326,.016),'toast',.004 if hi else 0,long=1)
  gauge.box((-.436,-.046,.841),(.021,.321,.005),'gold',long=1)
  if hi:
   for i in range(9):
    gauge.box((-.437,-.178+i*.034,.845),(.017 if i%2==0 else .01,.003,.003),'bronze')
  for sy in [-1,1]:
   gauge.cyl((-.436,-.046+.134*sy,.843),(-.436,-.046+.134*sy,.851),.011,'blue',6)
  kit.lathe((-.439,.221,0),[(.074,.823),(.074,.835),(.062,.835),(.062,.888),(.074,.888),(.074,.9)],['toast','toast','braid','toast','toast'],(12 if hi else 8))
 else:kit.box((-.439,.221,.8615),(.14,.14,.077),'braid')
 b.obj(R);s.obj(R);drawer=d.obj(R);drawer['slide_m']=.294
 kit.obj(R);sprig.obj(R);gauge.obj(R)
 col=empty('COL_Box',(0,0,.412),R);col['size_xyz_gltf']=[1.5,.824,.70]
 empty('SOCKET_Drawer',(0,-.335,.676),R);empty('SOCKET_Scion',(.03,-.055,.86),R);empty('SOCKET_Lamp',(.488,.13,.823),R)
 finish(R,'AGR-04',L)
if __name__=='__main__':
 for l in range(3):bench(l)

