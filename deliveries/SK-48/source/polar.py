"""AST-11. Pierced polar cradle, direction index, side-mounted quadrant and rotating bearings."""
CY=1.122
def deck(m):
 n=level(64,36,20)
 m.revolve(O,'y',[(0,0),(.919,0),(.953,.019),(.953,.057),(.905,.069),(.882,.126),(.936,.137),(1,.167),(1,.209),(.981,.228),(.848,.228),(.831,.241),(.759,.241),(.724,.221),(0,.221)]if not L else [(0,0),(.94,0),(.94,.065),(.887,.079),(.914,.136),(1,.166),(1,.225),(.830,.225),(.813,.238),(0,.238)]if L==1 else [(0,0),(.928,0),(.945,.119),(1,.185),(1,.229),(0,.229)],n,[B,I,A,B,I,G,B,A,G,J,A,B,G,B]if not L else [I,I,A,B,A,A,J,A,B]if L==1 else[I,I,B,A,J])
 m.cyl(.242*Y,'y',.648,.041,level(40,20,12),B)
 if L<2:
  for j in range(level(96,48,24)):
   a=tick(j,level(96,48,24));u=X*sin(a)+Z*cos(a);t=X*cos(a)-Z*sin(a)
   major=j%level(8,4,2)==0
   m.box(.876*u+.228*Y,(.009 if major else .005,.005,.040 if major else .022),G,(t,Y,u))
   if major:
    m.cyl(.972*u+.195*Y,(t,Y,u),.023,.055,8,B)
    if not L:
     letter(m,str(j//8 or 12),.932*u+.229*Y,.052,(t,-u,Y),I,.005)
     star(m,.999*u+.194*Y,(t,Y,u),.019,4,.002,G)
   if not L and j%8==4:m.box(.924*u+.228*Y,(.013,.006,.064),A,(t,Y,u),.002)
def carriage(m):
 n=level(48,28,16);org=-CY*Y
 m.revolve(org,'y',[(0,.271),(.701,.271),(.720,.289),(.776,.294),(.805,.316),(.799,.349),(.749,.364),(.660,.377),(0,.377)]if L<2 else[(0,.272),(.795,.272),(.795,.352),(0,.352)],n,[B,A,J,B,A,G,I,A])
 for s in [-1,1]:
  # Columns end below the tilt axle and outside its full orbit.
  o=s*.540*X
  m.revolve(o,'y',[(0,-.760),(.178,-.760),(.181,-.701),(.160,-.692),(.154,-.652),(.132,-.628),(.102,-.234),(.121,-.212),(.122,-.181),(.087,-.169),(0,-.169)]if not L else [(0,-.754),(.168,-.754),(.165,-.678),(.129,-.619),(.103,-.202),(.119,-.157),(0,-.157)]if L==1 else[(0,-.754),(.163,-.754),(.130,-.527),(.102,-.164),(0,-.164)],level(12,10,8),[B,I,A,A,G,I,B,J,A,B]if not L else[I,A,J,I,B,A])
  m.box(o-.144*Y,(.132,.142,.145),B,'z',.021)
  m.ring(o,'x',.068,.154,.145,level(28,16,12),A,level(.012,0,0))
  if L<2:
   m.ring(o+.068*s*X,'x',.094,.140,.024,level(32,12,8),J)
   m.ring(o-.069*s*X,'x',.069,.101,.025,level(28,12,8),B)
   for j in range(level(8,4,4)):
    a=tick(j,level(8,4,4));u=X*sin(a)+Z*cos(a);t=X*cos(a)-Z*sin(a)
    m.panel(o+.115*u-.424*Y,(t,(Y-.069*u).normalized(),(u+.069*Y).normalized()),[(0,-.189),(-.019,-.157),(-.014,.142),(0,.185),(.014,.142),(.019,-.157)],.014,J)
   if not L:
    for j in range(8):
     y=-.58+j*.046
     m.box(o+(.125-.069*(y+.58))*Z+y*Y,(.024,.007,.015),G,'z')
    for j in range(8):
     a=tick(j,8);m.cyl(o+.081*s*X+.118*(Y*cos(a)+Z*sin(a)),'x',.008,.009,8,A)
 # Elevation ring, always centred on the tilt spindle. Direction labels face +X.
 x=.605*X
 m.ring(x,'x',.339,.478,.064,level(64,28,24),A,level(.008,.005,0))
 for j in range(5):
  a=tick(j,5)+pi*.17;u=Y*cos(a)+Z*sin(a);v=-Z*cos(a)+Y*sin(a)
  m.box(.580*X+.242*u,(.232,.043,.034),B,(u,-v,X),.009)
  if L<2:m.box(.599*X+.240*u,(.165,.018,.008),G,(u,-v,X),.004)
 if L<2:
  m.ring(x+.032*X,'x',.359,.458,.008,level(64,28,24),J)
  for i in range(0,61,2 if not L else 5):
   a=radians(i);u=cos(a)*Z-sin(a)*Y;t=cos(a)*Y+sin(a)*Z
   # Viewed from +X, +Z is left. Scale turns from left to bottom.
   m.box(.642*X+.377*u,(.031 if i%10==0 else .015,.005,.004),G,(u,-t,X))
   if i%10==0 and not L:letter(m,str(i),.642*X+.420*u,.030,(-Z,Y,X),I,.005)
  for i in range(6):
   a=radians(99+i*46);u=cos(a)*Z-sin(a)*Y;t=cos(a)*Y+sin(a)*Z
   star(m,.645*X+.404*u,(t,u,X),.030,4,.008,G)
  if not L:
   for k in range(12):
    t=X*cos(tick(k,12))-Z*sin(tick(k,12));u=X*sin(tick(k,12))+Z*cos(tick(k,12))
    m.cyl(.753*u-.761*Y,'y',.015,.016,8,A)
 # Pale downward chevron, located over the heading index of the outer stone ring.
 m.panel(-.831*Y,'y',[(-.071,-.740),(.071,-.740),(.052,-.826),(0,-.886),(-.052,-.826)],.044,A)
 m.panel(-.808*Y,'y',[(-.044,-.786),(.044,-.786),(0,-.863)],.006,J)
 m.cyl(-.804*Y+.805*Z,'y',.016,.010,level(14,8,6),M)
def saddle(m):
 n=level(40,20,16)
 # The matched open hoops are part of one rigid polar cradle, not two telescopes.
 for s in [-1,1]:
  c=s*.178*Z
  m.ring(c,'z',.207,.308,.062,n,A,level(.007,.004,0))
  if L<2:
   m.ring(c+.031*s*Z,'z',.226,.289,.012,n,J)
   for j in range(level(12,6,4)):
    u,v,z=radial(tick(j,level(12,6,4)))
    if not L:
     star(m,c+.039*s*z+.259*u,(u,v,z),.020 if j%3 else .029,4,.006,G)
    else:m.cyl(c+.039*s*z+.259*u,'z',.012,.008,6,G)
   if not L:m.ring(c+.039*s*Z,'z',.215,.221,.006,n,G)
  # Index arrows stop before the optical corridor.
  for sign in [-1,1]:
   m.panel(c+.023*s*Z,'z',[(-.024,.236*sign),(.024,.236*sign),(0,.189*sign)],.020,G)
 for j in range(level(8,6,4)):
  u,v,z=radial(tick(j,level(8,6,4)))
  m.box(.257*u,(.038,.059,.334),B,(u,v,z),.007)
  if L<2:
   m.box(.278*u,(.015,.032,.271),A,(u,v,z),.004)
   if L==0:m.box(.288*u,(.008,.016,.206),J,(u,v,z),.003)
 for s in [-1,1]:
  m.cyl(.313*s*X,'x',.093,.087,level(24,14,8),A,level(.009,.005,0))
  m.cyl(.5205*s*X,'x',.043,.359,level(20,12,8),B)
  m.cyl(.701*s*X,'x',.076,.039,level(28,14,8),A,level(.006,.004,0))
  if L<2:
   m.cyl(.720*s*X,'x',.056,.014,level(24,12,8),J)
   star(m,.728*s*X,'x',.040,4,.010,G)
 # Index tip sits just inside the quadrant graduations.
 m.panel(.701*X,'x',[(-.018,.031),(-.021,.283),(-.026,.313),(0,.371),(.026,.313),(.021,.283),(.018,.031)],.020,G)
 m.panel(.712*X,'x',[(-.012,.096),(-.012,.298),(0,.348),(.012,.298),(.012,.096)],.005,J)
 m.cyl(.718*X+.308*Z,'x',.010,.008,level(12,8,6),M)
def polar(root):
 m=Build();deck(m);m.solid('Fixed | Stone register',root)
 a=empty('Azimuth_Y',CY*Y,root);a['degrees']=[0,360]
 m=Build();carriage(m);m.solid('Turn | Azimuth_Y',a)
 b=empty('Altitude_X',O,a);b['degrees']=[0,60]
 m=Build();saddle(m);m.solid('Turn | Altitude_X',b)
 empty('Socket_Floor',O,root);empty('Sight_Centre',CY*Y,root)
 empty('Sight_Near',.178*Z,b);empty('Sight_Far',-.178*Z,b)
 empty('Heading_Index',-.831*Y+.886*Z,a);empty('Altitude_Index',.701*X+.371*Z,b)
 empty('Socket_Use',.648*X-.380*Y+.150*Z,a)
