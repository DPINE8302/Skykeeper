"""KIT-05 • Wheel-thrown milk pitcher. Open lip, cobalt slip, cast brass loop."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from objects import *
def jug(L):
 r=stage('KIT-05',L);hi=L==0;lo=L==2
 pot=Part('WheelThrown');handle=Part('LoopHandle');cap=Part('Stopper',(-.012,0,.279))
 n=[24,16,8][L]
 # Outer foot, belly, neck, drawn-out mouth, inner wall, flat interior floor
 if hi:
  shape=[(.046,0),(.055,.002),(.056,.008),(.056,.016),(.045,.020),(.056,.024),(.075,.042),(.089,.072),(.095,.108),(.094,.133),(.085,.165),(.074,.183),(.055,.204),(.044,.222),(.037,.24),(.037,.259),(.042,.269),(.047,.276),(.047,.282),(.044,.285),(.04,.285),(.039,.28),(.031,.258),(.031,.239),(.042,.211),(.072,.173),(.087,.133),(.088,.108),(.083,.079),(.06,.041),(.041,.03)]
 elif not lo:
  shape=[(.054,0),(.057,.014),(.05,.020),(.078,.049),(.095,.108),(.092,.144),(.07,.19),(.039,.228),(.038,.261),(.047,.276),(.045,.285),(.039,.285),(.031,.249),(.036,.223),(.084,.147),(.086,.103),(.049,.028)]
 else:shape=[(.054,0),(.058,.025),(.095,.114),(.073,.183),(.036,.231),(.047,.285),(.036,.285),(.028,.235),(.068,.097),(.042,.031)]
 pot.start()
 for j,(rad,h) in enumerate(shape):
  for i in range(n):
   a=tau*i/n;factor=max(0,-cos(a))**11*max(0,min(1,(h-.233)/.052))
   x=-.012+rad*cos(a)-.061*factor
   pot.verts([(x,rad*sin(a),h+.009*factor)])
 k=len(shape)-1
 pot.face(list(reversed(range(n))),'clay');pot.face(list(range(n*k,n*(k+1))),'ivory')
 first,last=([5,13] if hi else [2,7] if not lo else [1,4])
 for j in range(k):
  for i in range(n):
   ix=(i+1)%n;u=j*n+i;v=j*n+ix
   m='ivory';uv=None
   if first<=j<last:
    t=(shape[j][1]-shape[first][1])/(shape[last][1]-shape[first][1]);w=(shape[j+1][1]-shape[first][1])/(shape[last][1]-shape[first][1])
    x=4*i/n+.5;y=4*(i+1)/n+.5
    uv=crest_uv(pot,'vine',[(x,t),(y,t),(y,w),(x,w)]);m='vine'
   elif j==0:m='clay'
   elif j<first:m='gold'
   elif j in ([13,15,18,19] if hi else [7,10] if not lo else [4]):m='cobalt' if j in [13,7] else 'gold'
   pot.face([u,v,v+n,u+n],m,uv,smooth=(j!=0 and j<k-1))
 # Maintain the catalogue width at the pulled tip even at reduced rings.
 left=min(q.x for q in pot.v)
 for q in pot.v:
  if q.z>.233 and q.x<-.048:q.x=-.048+(q.x+.048)*(-.12+.048)/(left+.048)
 path=[(.021,0,.246),(.038,0,.252),(.055,0,.267),(.078,0,.271),(.096,0,.258),(.106,0,.235),(.104,0,.207),(.091,0,.182),(.073,0,.16),(.063,0,.147)]
 pts=path if hi else [path[i] for i in [0,2,3,5,6,8,9]] if not lo else [path[i] for i in [0,3,5,7,9]]
 handle.tube(pts,.014 if not lo else .016,'gold',10 if hi else 6 if not lo else 4)
 right=max(q.x for q in handle.v)
 for q in handle.v:q.x=.021+(q.x-.021)*(.12-.021)/(right-.021)
 if not lo:
  for x,z in [(.031,.245),(.07,.155)]:
   handle.lathe((x-.006,0,z),[(.019,0),(.022,.006),(.016,.012)],'bronze',10 if hi else 6,X)
  for z,rad in [(.226,.044),(.253,.038)]:
   pot.lathe((-.012,0,0),[(rad+.001,z), (rad+.001,z+.004)],'gold',n,cap=False)
 # Separate circular cover and small grip, with one millimetre radial tolerance at mouth.
 form=[(.029,.273),(.03,.283),(.043,.286),(.046,.289),(.046,.293),(.018,.301),(.009,.303),(.009,.307),(.014,.31),(.013,.316),(.008,.32)] if hi else [(.025,.277),(.044,.289),(.041,.295),(.01,.306),(.014,.314),(.006,.32)] if not lo else [(.041,.288),(.043,.297),(.009,.32)]
 cap.lathe((-.012,0,0),form,'gold',16 if hi else 10 if not lo else 5,smooth=True)
 for p in [pot,handle,cap]:print(p.name,p.tri());p.obj(r)
 empty('SOCKET_Grip',(.105,0,.225),r);empty('SOCKET_Pour',(-.12,0,.294),r)
 r['collision']='Loose: no solid collision';finish(r,'KIT-05',L)
if __name__=='__main__':
 for l in range(3):jug(l)

