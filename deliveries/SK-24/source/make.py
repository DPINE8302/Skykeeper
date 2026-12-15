"""AST-02 • The morning transit. Standalone observatory object in metres."""
from pathlib import Path
P=Path(__file__).resolve().parent
for script in ['foundation','atlas','export','engrave']:exec((P/(script+'.py')).read_text())
C=1.86*Y;Q=.638*X+1.307*Y-.072*Z
def foot(m):
 n=level(40,28,16)
 # Bed, eight dressed panels, narrow shadow slot under the mobile assembly.
 m.revolve(O,'y',[(0,0),(.87,0),(.9,.025),(.9,.113),(.872,.14),(.785,.14),(.768,.16),(.768,.195),(.73,.215),(.672,.215),(.628,.489),(.65,.532),(.65,.574),(.593,.602),(.469,.603),(.469,.650),(.42,.677),(0,.677)] if not L else [(0,0),(.9,0),(.9,.135),(.77,.165),(.734,.211),(.672,.211),(.62,.507),(.65,.582),(.46,.608),(.426,.677),(0,.677)] if L==1 else [(0,0),(.9,0),(.9,.144),(.698,.21),(.62,.575),(.422,.677),(0,.677)],n,[I,I,I,I,A,G,A,G,I,J,B,G,I,A,G,B,B] if not L else [I,I,A,G,I,J,G,I,A,B] if L==1 else [I,I,A,J,G,B])
 if L<2:
  for j in range(8):
   a=(j+.5)*pi/4;u=X*sin(a)+Z*cos(a);v=X*cos(a)-Z*sin(a);f=.654*u+.363*Y
   d=(Y-.162*u).normalized();w=(u+.162*Y).normalized()
   star(m,f,(v,d,w),.115,4,.019,G)
   if not L:
    star(m,f+.010*w,(v,d,w),.052,4,.008,B)
    for side in (-1,1):
     m.cyl(.65*u+.353*Y+side*.153*v,(v,d,w),.015,.029,6,G)
   a=j*pi/4;u=X*sin(a)+Z*cos(a)
   m.cyl(.665*u+.36*Y,'y',.044,.30,level(8,6,5),G)
   if not L:m.cyl(.671*u+.237*Y,'y',.057,.066,8,A)
  if not L:
   for j in range(24):
    u=radial(tick(j,24))[0];u=u.x*X+u.y*Z
    m.cyl(.807*u+.14*Y,'y',.012,.008,6,B)
def goldarc(m,side):
 # Closed machined arc. Transform its local inspection plane into the fork's lateral X plane.
 at=len(m.v);low=radians(-106);high=radians(106)
 arc(m,O,.538,.665,-.042,.041,A,low,high,level(46,29,14))
 if L<2:
  arc(m,O,.561,.636,.040,.047,J,low,high,level(44,24,12))
  for i in range(-10,11):
   if L and i%3:continue
   u,v,z=radial(radians(10*i))
   m.box(u*(.600 if i%3==0 else .612)+.048*Z,(.062 if i%3==0 else .031,.009,.005),G,(u,v,z))
 for angle in [low,high]:
  u,v,z=radial(angle)
  m.cyl(.60*u,'z',.072,.101,level(16,10,6),G)
  if L<2:m.cyl(.60*u+.054*Z,'z',.046,.017,level(10,8,6),J)
 for i in range(at,len(m.v)):
  x,negz,y=m.v[i]
  m.v[i]=b(C+(.425-negz)*side*X-x*Y-side*y*Z)
def fork(m):
 m.revolve(O,'y',[(0,.687),(.419,.687),(.46,.7),(.46,.752),(.425,.79),(.295,.812),(.248,.894),(.238,1.068),(.298,1.114),(.30,1.17),(0,1.17)] if not L else [(0,.687),(.43,.687),(.43,.771),(.24,.84),(.24,1.13),(.28,1.17),(0,1.17)],level(36,20,10),[B,A,A,G,A,G,B,G,A,B]if not L else [B,A,G,B,G,A])
 m.box(1.175*Y,(.98,.134,.321),A,'z',level(.044,.026,0))
 for s in [-1,1]:
  goldarc(m,s)
  o=.425*s*X
  # A-side lattice. Cast bridge below the rotating barrel.
  for k in [-1,1]:
   m.panel(C+o,'x',[(.006,-.026),(-.068,.003),(-.56,k*.219),(-.57,k*.305),(-.47,k*.252),(-.036,k*.061)],.076,A) if k==1 else m.panel(C+o,'x',[(.006,.026),(-.068,-.003),(-.56,k*.219),(-.57,k*.305),(-.47,k*.252),(-.036,k*.061)],.076,A)
  m.box(C+o-.292*Y,(.069,.586,.081),B)
  m.cyl(C+.452*s*X,'x',.142,.174,level(22,14,8),A,level(.012,0,0))
  if L<2:
   m.cyl(C+.548*s*X,'x',.107,.042,level(20,12,8),J)
   m.cyl(C+.575*s*X,'x',.061,.042,level(12,8,6),G)
   if not L:star(m,C+.596*s*X,'x',.049,4,.009,B)
 # Dial bearing; index is not linked to a mechanical solution.
 m.cyl(.516*X+1.307*Y-.072*Z,'x',.093,.147,level(16,10,6),B)
def wheel(m):
 m.ring(O,'x',.151,.19,.041,level(32,18,12),A,level(.005,0,0))
 m.cyl(O,'x',.054,.073,level(18,12,6),B)
 for i in range(5):
  u,v,z=radial(tick(i,5));u=u.x*Y+u.y*Z;v=X.cross(u)
  m.box(u*.095,(.136,.023,.024),G,(u,v,X))
 m.cyl(.079*X-.169*Y,'x',.022,.129,level(12,8,6),B)
 if not L:
  m.cyl(.142*X-.169*Y,'x',.031,.017,12,G)
  star(m,.037*X,'x',.041,4,.007,G)
def body(m):
 # Opaque faceted sky-glass, lapis and brass. This is a game prop, not an optical prescription.
 n=level(36,24,12)
 m.revolve(O,'z',[(0,-1.5),(.098,-1.50),(.118,-1.478),(.118,-1.429),(.106,-1.408),(.099,-1.338),(.132,-1.303),(.133,-1.088),(.187,-1.051),(.196,-1.006),(.199,-.684),(.226,-.652),(.238,.649),(.267,.695),(.268,1.148),(.299,1.181),(.311,1.260),(.34,1.277),(.34,1.463),(.315,1.494),(.280,1.494),(.268,1.50),(.256,1.462),(0,1.462)] if not L else [(0,-1.5),(.116,-1.5),(.116,-1.31),(.135,-1.302),(.135,-1.09),(.198,-1.03),(.20,-.66),(.233,-.61),(.238,.64),(.27,.7),(.27,1.16),(.34,1.25),(.34,1.50),(.262,1.5),(.252,1.455),(0,1.455)] if L==1 else [(0,-1.50),(.117,-1.50),(.14,-1.07),(.227,-.95),(.244,.65),(.27,1.12),(.34,1.20),(.34,1.5),(0,1.5)],n,[J,G,B,G,A,G,A,G,A,J,G,J,G,J,A,A,G,A,G,G,G,B,J] if not L else [J,A,G,A,G,J,G,J,A,J,G,A,G,B,J] if L==1 else [J,A,A,J,J,G,A,J])
 if L<2:
  # The two lenses are inset relief, not transparent simulated optics.
  m.revolve(O,'z',[(0,1.448),(.244,1.448),(.244,1.463),(.196,1.476),(.12,1.486),(0,1.492)],level(32,16,8),[B,B,M,M,M])
  for z,r0,w in [(-1.26,.151,.038),(-1.14,.153,.049),(-.947,.221,.071),(-.658,.245,.057),(-.264,.259,.065),(.275,.264,.067),(.657,.271,.093),(.768,.286,.038),(1.105,.295,.066)]:
   m.ring(z*Z,'z',r0-.033,r0,w,level(32,18,8),A,level(.0055,0,0))
  # Small gilt constellation marks repeat the split-star bearings.
  if not L:
   for i in range(8):
    a=i*pi/4
    u,v,z=radial(a);star(m,u*.269+.915*Z,(v,Z,u),.081,4,.012,G)
    for k in [-1,1]:
     u,v,z=radial(a+.24*k)
     m.cyl(.267*u+(.93+k*.048)*Z,(v,Z,u),.012,.013,6,G)
   for i in range(12):
    u,v,z=radial(tick(i,12)+pi/12)
    m.box(.340*u+1.346*Z,(.016,.107,.008),G,(v,Z,u))
    m.cyl(.294*u+1.494*Z,'z',.010,.006,6,B)
   for i in range(6):
    u,v,z=radial(tick(i,6)+pi/6)
    m.panel(.232*u+.446*Z,(v,Z,u),[(0,-.10),(.024,0),(0,.102),(-.024,0)],.022,G)
   # Miniature star polylines on the barrel, set clear of the bearing seats.
   for side in (0,pi):
    for half in (-1,1):
     chart=[(.31,.12),(.36,.28),(.419,.235),(.482,.394),(.566,.286),(.602,.431)]
     prev=None
     for i,(zpos,t) in enumerate(chart):
      u,v,w=radial(side+t)
      z0=half*zpos
      r=.226+.012*(z0+.652)/1.301
      p=u*(r+.0025)+Z*z0
      m.cyl(p,(v,Z,u),.011 if i in (2,5) else .007,.008,7,G)
      if prev is not None:
       tang=(p-prev).normalized();a=tang.cross(u).normalized();b=a.cross(tang)
       m.box((prev+p)*.5,(.0032,(p-prev).length,.004),A,(a,tang,b))
      prev=p
 m.cyl(O,'x',.083,.702,level(20,12,8),B)
 for s in [-1,1]:
  m.cyl(.273*s*X,'x',.129,.112,level(22,14,8),A,level(.01,0,0))
def model(root):
 yaw=empty('Azimuth_Y',par=root)
 elev=empty('Altitude_X',C,yaw)
 dial=empty('Vernier_X',Q,yaw)
 empty('Sight_Centre',C,yaw,'ARROWS')
 empty('Sight_Front',(0,0,1.5),elev,'ARROWS')
 empty('Sight_Ocular',(0,0,-1.50),elev,'ARROWS')
 empty('Socket_Eye',(0,0,-1.565),elev,'ARROWS')
 empty('Socket_Use',(.773,1.307,-.072),yaw,'ARROWS')
 empty('Socket_Floor',O,root)
 yaw['degrees']=[0,360];elev['skyElevationDegrees']=[-8,36];dial['degrees']=[0,360]
 for fn,par,n in [(foot,root,'Fixed | stone drum'),(fork,yaw,'Turn | azimuth cradle'),(body,elev,'Turn | transit barrel'),(wheel,dial,'Turn | vernier')]:
  q=Build();fn(q);q.solid(n,par)
for L in range(3):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 root=empty('AST-02_LOD'+str(L));root['asset']='AST-02';root['units']='m'
 model(root);export(root,L)
