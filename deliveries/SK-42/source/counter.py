"""AST-09 • The index wheel and a separate fine register. Turn about the empty centre."""
def direction(j,n):
 u,v,z=radial(pi/2-tick(j,n))
 return (-v,u,z)
def cage(m):
 n=level(64,40,24)
 m.revolve(O,'z',[(.260,-.069),(.268,-.075),(.288,-.075),(.299,-.060),(.300,.014),(.289,.030),(.270,.032),(.261,.024)]if L<2 else[(.263,-.075),(.300,-.075),(.300,.030),(.263,.030)],n,[B,I,B,A,A,G,B,B]if L<2 else [I,A,G,B],closed=True)
 # Four narrow cross stays from the back of the casting to the hollow spindle.
 for j in range(4):
  t,u,z=direction(j*2+1,8)
  m.panel(-.059*Z,(t,u,z),[(-.020,.022),(-.011,.128),(-.023,.274),(.023,.274),(.011,.128),(.020,.022)],.020,B)
  if L<2:
   m.box(.148*u-.069*Z,(.010,.210,.006),G,(t,u,z),.004)
   for k in [.059,.228]:m.cyl(k*u-.071*Z,'z',.006,.006,8,A)
 m.ring(-.057*Z,'z',.016,.045,.029,level(36,20,12),A)
 m.ring(.001*Z,'z',.015,.027,.148,level(32,20,12),G,level(.002,0,0))
 if L<2:
  m.ring(.029*Z,'z',.270,.289,.008,n,J)
  m.ring(-.071*Z,'z',.269,.286,.008,n,J)
  for i in range(level(16,8,4)):
   t,u,z=direction(i,level(16,8,4))
   m.cyl(.280*u+.034*Z,'z',.006,.005,8,G)
   if not L:
    m.cyl(.280*u-.073*Z,'z',.005,.004,8,A)
    # Scalloped radial grip relief never reaches out of the 600 mm rim.
    a=pi/2-tick(i+.5,16)
    arc(m,O,.298,.2996,-.049,-.005,B,a-.092,a+.092,4)
    l,b,h=direction(i+.5,16)
    m.cyl(.299*b-.028*Z,(-l,h,b),.012,.002,12,G)
 # Single stationary index mark. Even the two inner fingers are clear of the passing scale.
 m.panel(.042*Z,'z',[(-.027,.277),(-.016,.292),(.016,.292),(.027,.277),(.018,.257),(0,.237),(-.018,.257)],.029,A)
 m.panel(.058*Z,'z',[(-.015,.277),(0,.248),(.015,.277)],.006,J)
 m.cyl(.272*Y+.063*Z,'z',.006,.006,level(12,8,6),M)
def sectors(m):
 # Crossbars curve into paired leaves with an empty oval at the centre of each.
 n=level(64,36,24)
 m.revolve(O,'z',[(.179,-.025),(.239,-.025),(.247,-.017),(.247,.012),(.238,.019),(.184,.019),(.178,.013)]if L<2 else[(.181,-.016),(.244,-.016),(.244,.018),(.181,.018)],n,[B,B,A,G,I,A,A]if L<2 else[B,A,I,G],closed=True)
 m.ring(-.001*Z,'z',.039,.100,.040,level(40,24,12),A,level(.003,0,0))
 for j in range(8):
  t,u,z=direction(j,8)
  if L==2:
   m.box(.137*u,(.026,.117,.024),B,(t,u,z));continue
  for sign in [-1,1]:
   ribbon=[(.001,.085),(.013,.096),(.030,.131),(.022,.167),(.016,.186),(-.003,.188),(.013,.160),(.017,.132),(.008,.113),(-.004,.102)]
   m.panel(-.002*Z,(t,u,z),[(sign*x,y)for x,y in ribbon],.024,A)
   if not L:
    m.panel(.010*Z,(t,u,z),[(sign*x,y)for x,y in [(.008,.102),(.022,.129),(.016,.158),(.025,.130)]],.002,G)
  m.cyl(.095*u+.016*Z,'z',.009,.009,10,B)
  if not L:
   m.cyl(.095*u+.020*Z,'z',.005,.005,8,G)
   m.cyl(.182*u+.016*Z,'z',.007,.010,8,A)
 if L<2:
  m.ring(.019*Z,'z',.187,.195,.003,n,A)
  for j in range(level(64,32,16)):
   t,u,z=direction(j,level(64,32,16));main=j%level(4,2,1)==0
   m.box(.232*u+.0199*Z,(.003 if main else .0018,.012 if main else .007,.002),J,(t,u,z))
 for j in range(16):
  t,u,z=direction(j,16)
  if not L:
   letter(m,str(j),.210*u+.020*Z,.025,(t,u,z),J,.003)
   t,u,z=direction(j+.5,16);m.box(.215*u+.0195*Z,(.002,.035,.002),B,(t,u,z))
  elif L==2:m.box(.214*u+.018*Z,(.014,.028,.005),J,(t,u,z))
 # Always read the small register relative to this point on the larger one.
 m.panel(.023*Z,'z',[(-.012,.111),(.012,.111),(0,.083)],.007,B)
 m.panel(.027*Z,'z',[(-.009,.110),(.009,.110),(0,.090)],.003,M)
def fine(m):
 n=level(44,24,16)
 m.ring(O,'z',.038,.089,.022,n,A,level(.0025,.001,0))
 m.ring(.011*Z,'z',.044,.082,.004,n,J)
 if L<2:
  for j in range(10):
   t,u,z=direction(j,10)
   m.box(.080*u+.013*Z,(.002,.009,.002),G,(t,u,z))
   if not L:
    letter(m,str(j),.062*u+.0139*Z,.020,(t,u,z),I,.0026)
    t,u,z=direction(j+.5,10);m.cyl(.079*u+.013*Z,'z',.0015,.002,6,G)
 else:
  for j in range(5):
   t,u,z=direction(j,5);m.box(.063*u+.013*Z,(.008,.022,.003),G,(t,u,z))
def wheel(root):
 m=Build();cage(m);m.solid('Fixed | Wheel cage',root)
 a=empty('Sector_Z',-.005*Z,root);c=empty('Fine_Z',.050*Z,root)
 for p,fn in [(a,sectors),(c,fine)]:
  p['degrees']=[0,360];m=Build();fn(m);m.solid('Turn | '+p.name,p)
 empty('Sight_Centre',O,root);empty('Socket_Back',-.075*Z,root);empty('Socket_Use',V((0,-.283,.033)),root)
 empty('Datum',.237*Y+.042*Z,root);empty('Sector_Zero',.210*Y+.020*Z,a)
 empty('Fine_Datum',.083*Y+.023*Z,a);empty('Fine_Zero',.062*Y+.0139*Z,c)
