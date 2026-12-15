"""AST-08. Footing register for a tiny workshop plumb line. Local origin at the sighted pin."""
def hanger(m):
 # Through-bored twin cheeks. The moving line is captive between them.
 m.cyl(.029*Y,'y',.040,.010,level(32,16,8),A,level(.0016,0,0))
 m.cyl(.023*Y,'y',.032,.005,level(30,16,8),B)
 m.cyl(O,'x',.0018,.055,level(16,12,8),G)
 for s in [-1,1]:
  c=s*.020*X
  m.ring(c,'x',.006,.015,.008,level(24,16,8),A,level(.001,0,0))
  m.box(c+.017*Y,(.008,.013,.017),A,'z',.001)
  if L<2:
   m.ring(.024*s*X,'x',.007,.013,.002,level(24,12,8),J)
   m.ring(.025*s*X,'x',.008,.009,.001,level(20,12,8),G)
  if not L:
   for j in range(8):
    t=tick(j,8)
    m.cyl(.0251*s*X+.011*(cos(t)*Y+sin(t)*Z),'x',.00073,.0015,6,G)
   for j in range(0,4 if s>0 else 0):
    t=tick(j,4)+pi/4
    m.cyl(.033*Y+.032*(cos(t)*X+sin(t)*Z),'y',.0022,.0019,8,B)
def weight(m):
 n=level(44,24,12)
 m.ring(O,'x',.003,.010,.022,level(24,16,8),B,level(.001,0,0))
 m.cyl(-.015*Y,'y',.005,.014,level(22,12,8),G,level(.0008,0,0))
 m.cyl(-.053*Y,'y',.0025,.067,level(12,8,6),B)
 if L==0:
  # Two laid brass strands. Rail tangent follows a descending helix.
  for k in [0,pi]:
   path=[]
   for j in range(85):
    a=k+j/84*TAU*7;u=cos(a)*X+sin(a)*Z;v=-sin(a)*X+cos(a)*Z
    p=.00249*u-(.022+.060*j/84)*Y
    path.append((p,u,(.00249*Y+.060/(7*TAU)*v).normalized()))
   m.rail(path,.00069,.00072,A)
 m.revolve(O,'y',[(0,-.266),(.0022,-.266),(.0045,-.252),(.010,-.239),(.032,-.216),(.046,-.199),(.052,-.185),(.051,-.181),(.043,-.175),(.038,-.168),(.038,-.136),(.046,-.128),(.049,-.122),(.047,-.114),(.028,-.105),(.021,-.099),(.022,-.091),(.015,-.088),(.014,-.082),(.012,-.080),(0,-.080)]if L==0 else [(0,-.266),(.002,-.266),(.009,-.240),(.040,-.207),(.052,-.185),(.049,-.177),(.038,-.168),(.038,-.136),(.048,-.127),(.048,-.115),(.021,-.101),(.022,-.091),(.014,-.087),(.012,-.080),(0,-.080)]if L==1 else [(0,-.266),(.002,-.266),(.051,-.188),(.049,-.177),(.038,-.168),(.038,-.136),(.048,-.127),(.048,-.113),(.013,-.092),(.012,-.080),(0,-.08)],n,[B,G,A,B,J,A,B,A,G,B,B,A,G,A,A,J,G,A,G,B]if not L else[B,G,A,J,A,B,A,G,A,G,A,J,B,G])
 if L<2:
  for y,r,h in [(-.190,.0505,.0025),(-.179,.052,.0033),(-.119,.049,.0026),(-.101,.027,.0023)]:
   m.ring(y*Y,'y',r-.007,r,h,level(40,20,12),G)
  for j in range(level(12,6,4)):
   t,u=radial(tick(j,level(12,6,4)))[:2];a=V((t.x,0,t.y));v=V((u.x,0,u.y))
   m.panel(.041*a-.204*Y,(-v,(Y+.829*a).normalized(),(a-.829*Y).normalized()),[(0,-.018),(-.004,.001),(0,.015),(.004,.001)],.0035,A)
   if not L:
    m.cyl(.049*a-.121*Y,(-v,Y,a),.0024,.0019,8,B)
    m.cyl(.0522*a-.185*Y,(-v,Y,a),.0021,.0023,8,G)
 # Fixed indicator on the weight, just above the loose collar.
 m.panel(.049*Z-.125*Y,'z',[(0,-.008),(-.007,.005),(.007,.005)],.006,J)
 m.cyl(.052*Z-.124*Y,'z',.002,.002,level(16,10,6),M)
def setting(m):
 n=level(48,28,16)
 m.revolve(O,'y',[(.040,-.013),(.058,-.013),(.060,-.011),(.060,-.009),(.0592,-.0085),(.0592,.0085),(.060,.009),(.060,.011),(.058,.013),(.040,.013)],n,[A,G,A,G,J,G,A,G,A,B],closed=True)
 for i in range(level(24,12,8)):
  a=tick(i,level(24,12,8));u=X*sin(a)+Z*cos(a);t=X*cos(a)-Z*sin(a)
  m.box(.0595*u+.006*Y,(.0014,.005,.0008),G,(t,Y,u))
  if not L and i%2==0:letter(m,str(i//2),.0595*u-.0028*Y,.0076,(t,Y,u),I,.00095)
def plumb(root):
 m=Build();hanger(m);m.solid('Fixed | Twin cheeks',root)
 a=empty('Swing_X',O,root);a['degrees']=[-14,14]
 m=Build();weight(m);m.solid('Turn | Swing_X',a)
 b=empty('Trim_Y',-.152*Y,a);b['degrees']=[0,360]
 m=Build();setting(m);m.solid('Turn | Trim_Y',b)
 empty('Socket_Top',.034*Y,root);empty('Sight_Centre',O,root)
 empty('Tip',-.266*Y,a);empty('Read_Datum',-.133*Y+.049*Z,a)
 empty('Trim_Zero',.060*Z,b);empty('Socket_Use',.040*Z+.029*Y,root)
