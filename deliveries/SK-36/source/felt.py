"""Felt table • a horizontal ceremonial alidade with a sky-blue open bridge."""
def field(a):
 return X*cos(a)-Z*sin(a),Y,X*sin(a)+Z*cos(a)
def bench(m):
 n=level(60,32,24)
 m.revolve(O,'y',[(0,0),(.255,0),(.271,.009),(.271,.028),(.260,.035),(.233,.044),(.238,.064),(.283,.068),(.300,.079),(.300,.097),(.291,.104),(.27,.104),(.262,.1),(.257,.095),(.250,.079),(0,.079)]if not L else [(0,0),(.269,0),(.269,.032),(.235,.045),(.246,.065),(.300,.078),(.300,.098),(.291,.104),(.263,.104),(.252,.078),(0,.078)]if L==1 else [(0,0),(.268,0),(.268,.068),(.300,.073),(.300,.101),(.26,.101),(.256,.078),(0,.078)],n,[B,A,G,I,B,J,A,B,A,G,I,A,B,B,J]if not L else [A,I,A,J,G,A,G,I,B,J]if L==1 else [B,I,B,A,G,B,J])
 if L<2:
  for j in range(16 if not L else 8):
   a=tick(j,16 if not L else 8);t,y,u=field(a)
   m.box(.242*u+.054*Y,(.026,.041,.033),A,(t,y,u),.004)
   m.cyl(.284*u+.105*Y,'y',.006,.005,8,B)
   if not L:
    m.cyl(.261*u+.053*Y,(t,y,u),.009,.009,8,G)
    if j%2==0:
     star(m,.297*u+.087*Y,(t,y,u),.010,4,.006,J)
    else:m.box(.296*u+.088*Y,(.048,.010,.011),B,(t,y,u),.003)
  if not L:
   for j in range(8):
    t,y,u=field(tick(j,8)+pi/8)
    letter(m,str(j+1),.281*u+.105*Y,.021,(t,-u,y),B,.0025)
def readout(m):
 n=level(60,32,24)
 m.revolve(O,'y',[(0,-.013),(.229,-.013),(.243,-.006),(.243,.006),(.239,.012),(.17,.012),(.161,.015),(.075,.015),(.068,.010),(0,.01)]if not L else [(0,-.013),(.242,-.013),(.242,.012),(.169,.012),(.162,.015),(0,.015)],n,[A,B,A,G,J,G,A,B,J]if not L else [B,A,J,G,A])
 for j in range(level(24,24,8)):
  a=tick(j,level(24,24,8));t,y,u=field(a)
  major=j%3==0
  m.box((.232 if major else .222)*u+.0123*Y,(.0042 if major else .0028,.002,.021 if major else .024),G,(t,y,u))
  if L<2:
   if major:
    m.box(.154*u+.0154*Y,(.012,.012,.002),J,((t+u).normalized(),(t-u).normalized(),Y))
    if not L:letter(m,str(j or 24),.203*u+.0126*Y,.024,(t,-u,y),I,.0024)
   if not L:
    for i in range(1,4):
     t,y,u=field(a+i*pi/48)
     m.box(.23*u+.0124*Y,(.0016,.002,.012),A,(t,y,u))
 if not L:
  m.ring(.015*Y,'y',.092,.098,.004,48,B)
  for j in range(24):
   t,y,u=field(tick(j,24))
   m.cyl(.081*u+.015*Y,'y',.003,.004,6,G)
def bridge(m):
 # Bridge-local rotation origin is at y=.146, not on the tabletop.
 m.cyl(O,'y',.059,.032,level(32,16,8),A,level(.004,0,0))
 m.cyl(.020*Y,'y',.044,.017,level(30,16,8),J,level(.002,0,0))
 if L<2:
  m.cyl(.030*Y,'y',.033,.008,level(24,12,8),G)
  star(m,.034*Y,'y',.029,4,.004,B)
  if not L:
   for i in range(24):
    t,y,u=field(tick(i,24));m.box(.057*u,(.007,.022,.007),G,(t,y,u))
 for s in [-1,1]:
  # Pierced ceremonial windows. Glazing is omitted so the whole aperture remains open.
  o=s*.164*Z
  m.box(o*.58,(.050,.026,.182),A,'z',level(.005,.002,0))
  m.panel(o,'z',[(-.052,-.012),(-.051,.016),(-.028,.048),(-.016,.082),(.016,.082),(.028,.048),(.051,.016),(.052,-.012)],.026,A)
  if L<2:
   m.panel(o+.014*s*Z,'z',[(-.034,.008),(0,.055),(.034,.008)],.005,J)
   star(m,o+.018*s*Z+.022*Y,'z',.014,4,.006,G)
   m.box(.096*s*Z+.0138*Y,(.022,.0028,.105),J)
  c=o+.111*Y
  m.ring(c,'z',.027,.043,.032,level(36,24,12),A,level(.0028,0,0))
  if L<2:
   m.ring(c+.016*s*Z,'z',.0295,.040,.0032,level(32,22,12),J)
   m.ring(c+.018*s*Z,'z',.030,.032,.004,level(32,20,12),G)
   if not L:
    for i in range(8):
     t,v,w=radial(tick(i,8))
     m.cyl(c+.036*t+.0183*s*Z,'z',.0024,.004,8,G)
    for side in [-1,1]:
     m.cyl(c+side*.043*X,'x',.009,.029,14,B,.002)
     m.cyl(c+side*.055*X,'x',.012,.009,12,A,.001)
  if s==1:
   for sign in [-1,1]:
    m.panel(O,'y',[(sign*.036,-.150),(sign*.023,-.166),(sign*.021,-.214),(sign*.004,-.247),(sign*.003,-.265),(sign*.038,-.217)],.013,G)
   m.panel(O,'y',[(-.018,-.239),(.018,-.239),(0,-.268)],.015,G)
   if L<2:m.panel(.0075*Y,'y',[(-.009,-.241),(.009,-.241),(0,-.257)],.002,J)
  else:
   m.box(-.207*Z,(.043,.022,.094),B,'z',.004)
   m.cyl(-.237*Z,'y',.029,.027,level(22,14,8),G)
   if L<2:m.cyl(-.237*Z+.015*Y,'y',.019,.009,level(14,10,8),J)
def alidade(root):
 q=Build();bench(q);q.solid('Fixed | Felt foot',root)
 disk=empty('Scale_Y',.103*Y,root);vane=empty('Bridge_Y',.146*Y,root)
 for name,fn,p in [('Turn | Scale_Y',readout,disk),('Turn | Bridge_Y',bridge,vane)]:
  p['degrees']=[0,360];q=Build();fn(q);q.solid(name,p)
 empty('Socket_Table',O,root)
 empty('Sight_Centre',.257*Y,root)
 empty('Sight_Near',.111*Y+.164*Z,vane)
 empty('Sight_Far',.111*Y-.164*Z,vane)
 empty('Index_Tip',.268*Z,vane)
 empty('Register_24',.203*Z+.0126*Y,disk)
 empty('Socket_Use',V((0,.087,.3)),root)
