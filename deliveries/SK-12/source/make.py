"""SK-12 AST-01 / The Night Interval • rotating equator, ecliptic and alidade in metres."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'foundation.py').read_text())
exec((P/"atlas.py").read_text())
exec((P/'export.py').read_text())
C=V((0,3.4,0))
def brassdial(m):
 n=level(56,40,28)
 m.revolve(O,'y',[(0,0),(2.982,0),(3,.014),(2.986,.032),(2.872,.032),(2.839,.032),(2.712,.032),(2.68,.032),(2.512,.032),(2.479,.032),(0,.032)] if L<2 else [(0,0),(3,0),(3,.032),(2.79,.032),(2.64,.032),(0,.032)],n,
  (lambda i,j: [I,B,I,I,G,J,G,(I if j%3==1 else I),A,I][i]) if L<2 else [I,B,G,J,I])
 if L==0:
  for i in range(24):
   a=tick(i,24);u=sin(a)*X+cos(a)*Z;v=cos(a)*X-sin(a)*Z
   m.box(2.777*u+.032*Y,(.011,.084,.002),G,(v,-u,Y))
   q=i%6==0;r=.945 if q else .50 if i%3==0 else .17
   m.panel(u*2.448+.032*Y,(v,-u,Y),[(0,0),(.071 if q else .029,r*.32),(0,r),(-.071 if q else -.029,r*.32)],.002,J if q else A)
 # Twelve plated reveals and a turned seat under the fixed meridian.
 m.revolve(O,'y',[(0,.024),(1.246,.024),(1.28,.061),(1.28,.143),(1.2,.178),(1.178,.198),(1.178,.403),(1.205,.432),(1.21,.473),(1.173,.495),(.88,.495),(.844,.522),(.832,.57),(.692,.612),(.64,.645),(.642,.746),(.595,.813),(0,.813)] if not L else [(0,.023),(1.28,.023),(1.28,.175),(1.168,.18),(1.168,.435),(1.204,.495),(.818,.495),(.625,.643),(.618,.812),(0,.812)],level(40,28,12),[B,I,I,I,G,J,A,G,A,I,B,A,G,B,A,G,B] if not L else [I,I,A,J,G,I,B,A,B])
 if L<2:
  for i in range(12):
   a=tick(i,12);u=sin(a)*X+cos(a)*Z;v=cos(a)*X-sin(a)*Z
   m.panel(1.18*u+.30*Y,(v,Y,u),[(0,-.091),(.072,0),(0,.091),(-.072,0)],.016,G)
   if not L:
    u=sin(a+pi/12)*X+cos(a+pi/12)*Z
    m.cyl(1.177*u+.294*Y,'y',.029,.244,8,G)
    m.cyl(1.171*u+.525*Y,'y',.037,.071,8,A,smooth=False)
 # The accessible control is physically separate from the revolving mass.
 o=2.17*Z
 m.revolve(o,'y',[(0,.032),(.242,.032),(.242,.108),(.173,.155),(.138,.232),(.102,.944),(.171,1.032),(.171,1.101),(0,1.101)] if L<2 else [(0,.032),(.21,.032),(.118,.924),(.184,1.09),(0,1.09)],level(20,12,8),[B,A,G,B,J,A,G,B])
 if not L:
  for f in (.272,.901):m.cyl(o+f*Y,'y',.145,.038,16,A)
  m.cyl(o+.675*Y+.12*Z,'z',.052,.039,8,G,smooth=False)
def scale(m,inner,outer,d,n,mat,ticks=0):
 m.ring(O,'z',inner,outer,d,n,mat,level(.013,0,0))
 if ticks and L<2:
  for i in range(ticks):
   a=tick(i,ticks);u=X*cos(a)+Y*sin(a);v=Y*cos(a)-X*sin(a)
   if L==1 and i%4:continue
   if i% (ticks//4)==0:
    r=(inner+outer)*.5
    m.panel(u*r+(d*.5+.002)*Z,(u,v,Z),[(0,-.114),(.055,0),(0,.114),(-.055,0)],.01,J)
   else:
    tick0=(.095 if i%4==0 else .045)
    m.box(u*(outer-.021-tick0*.5)+(d*.5+.001)*Z,(tick0,.014,.006),B,(u,v,Z))
def axis(m,ax,length,r0,n,mat):
 m.cyl(O,ax,r0,2*length,n,mat)
def pupil(m):
 # Latitude engravings terminate at the central globe. Only the small central orb carries lapis star marks.
 n=level(32,20,10);r=.443
 recipe=[(r*cos(-pi/2+pi*i/level(14,8,5)),r*sin(-pi/2+pi*i/level(14,8,5))) for i in range(level(14,8,5)+1)]
 m.revolve(O,'y',recipe,n,M)
 if L<2:
  for y in [0,.182,-.182]:
   q=sqrt(r*r-y*y)
   m.ring(y*Y,'y',q-.018,q+.011,.026,level(32,18,10),J if y==0 else G)
  m.cyl(.446*Z,'z',.156,.065,level(24,14,8),B)
  m.cyl(.485*Z,'z',.123,.025,level(24,14,8),J)
  m.panel(.501*Z,'z',[(0,.112),(.024,.025),(.089,0),(.024,-.025),(0,-.112),(-.024,-.025),(-.089,0),(-.024,.025)],.012,G)
def build():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 parent=empty('AST-01_LOD'+str(L));parent['asset']='AST-01';parent['unit']='m';parent['consumer']='M4'
 empty('Sight_Centre',C,parent,'ARROWS');empty('Socket_Use',(0,1.10,2.38),parent,'ARROWS')
 control=empty('Control_Y',(0,1.164,2.17),parent);control['arc']='360 degrees, independent'
 h=Build();h.cyl(O,'y',.267,.105,level(28,16,8),A,level(.015,0,0))
 if L<2:
  h.ring(.049*Y,'y',.164,.217,.014,level(24,16,8),J)
  h.cyl(.17*X+.091*Y,'y',.039,.107,level(12,8,6),G)
 h.solid('Dial | input',control)
 m=Build();brassdial(m);m.solid('Fixed | mosaic and stand',parent)
 fixed=empty('Frame',C,parent)
 m=Build();scale(m,2.406,2.60,.192,level(80,52,28),A,48)
 if L==0:
  m.ring(-.089*Z,'z',2.415,2.434,.023,64,G)
  m.ring(-.089*Z,'z',2.526,2.569,.023,64,J)
  for i in range(16):
   a=tick(i,16)+pi/16;u=X*cos(a)+Y*sin(a)
   m.cyl(2.511*u-.104*Z,'z',.021,.023,6,G,smooth=False)
 # Stepped bearing carriers, relieved on the inward side. Inner rim radius = 2.406.
 for side in (-1,1):
  o=side*X
  m.cyl(2.596*o,'x',.20,.23,level(24,16,8),B,level(.016,0,0))
  m.cyl(2.762*o,'x',.148,.143,level(24,16,8),G,level(.012,0,0))
  if L<2:
   m.cyl(2.847*o,'x',.108,.066,level(16,12,8),J)
   m.cyl(2.891*o,'x',.073,.061,8,A,smooth=False)
 m.solid('Fixed | meridian',fixed)
 equ=empty('Equator_X',par=fixed);equ.rotation_euler.x=radians(63)
 ecl=empty('Ecliptic_Y',par=equ);ecl.rotation_euler.z=radians(56)
 alid=empty('Alidade_X',par=ecl);alid.rotation_euler.x=radians(-41)
 empty('Sight_Front',(0,0,.50),alid,'ARROWS');empty('Sight_Back',(0,0,-.50),alid)
 m=Build();scale(m,2.125,2.31,.207,level(72,48,24),A,48)
 if L<2:
  m.ring(O,'z',2.30,2.326,.072,level(72,48,24),J)
  m.ring(-.096*Z,'z',2.214,2.25,.023,level(72,48,24),G)
 for s in (-1,1):
  m.cyl(X*(s*2.343),'x',.088,.10,level(16,12,6),B)
  m.cyl(Y*(s*2.189),'y',.123,.114,level(16,12,6),G)
 m.solid('Ring 1 | equator',equ)
 m=Build();scale(m,1.827,2.01,.145,level(68,44,24),G,32)
 if L<2:m.ring(.069*Z,'z',1.862,1.901,.016,level(68,44,24),J)
 for s in (-1,1):
  m.cyl(Y*(s*2.056),'y',.072,.115,level(16,12,6),B)
  m.cyl(X*(s*1.913),'x',.106,.134,level(16,12,6),A)
 m.solid('Ring 2 | inclined ecliptic',ecl)
 m=Build()
 m.ring(O,'z',1.539,1.68,.088,level(64,40,24),A,level(.012,0,0))
 axis(m,'x',1.80,.034,level(18,12,6),A)
 axis(m,'y',1.591,.019,level(14,10,6),G)
 if L<2:
  for s in (-1,1):
   m.cyl(X*(s*1.718),'x',.081,.121,level(14,10,6),A)
   m.cyl(Y*(s*1.562),'y',.067,.142,level(14,10,6),B)
   for axis0,k in [(X,'x'),(Y,'y')]:m.cyl(axis0*(s*.484),k,.092,.137,level(16,10,6),B)
 pupil(m);m.solid('Ring 3 | sight and gilt core',alid)
 export(parent,L)
for L in range(3):build()
