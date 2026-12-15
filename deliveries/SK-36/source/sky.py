"""Star disc • motion about local Z, +Y is zero on the raised register."""
import random
def starbase(m):
 n=level(64,40,24)
 m.revolve(O,'z',[(0,-.100),(.226,-.1),(.264,-.079),(.493,-.079),(.555,-.094),(.697,-.094),(.724,-.070),(.75,-.062),(.75,.031),(.735,.051),(.711,.051),(.703,.046),(.635,.046),(.621,.054),(.604,.054),(.595,.043),(.595,-.045),(.544,-.049),(0,-.049)]if not L else [(0,-.10),(.22,-.10),(.257,-.087),(.727,-.085),(.75,-.06),(.75,.045),(.714,.048),(.63,.047),(.595,.051),(.595,-.045),(0,-.045)]if L==1 else [(0,-.1),(.75,-.1),(.75,.045),(.705,.046),(.638,.046),(.601,.048),(.601,-.045),(0,-.045)],n,[B,A,J,G,B,A,G,A,G,A,G,I,G,A,G,B,B,B]if not L else [B,A,B,G,A,A,I,A,B,B]if L==1 else [B,A,G,I,B,A,B])
 if L<2:
  for i in range(12):
   a=pi*.5-tick(i,12);u,v,z=radial(a)
   # Large cardinal studs and fine quadrant lines.
   m.cyl(.728*u+.054*Z,'z',.016,.015,level(12,8,6),A)
   if not L:
    m.box(.728*u+.062*Z,(.018,.003,.003),B,(u,v,Z))
    letter(m,str(i or 12),.669*u+.047*Z,.047,'z',J,.004)
    for j in range(4):
     x,y,_=radial(a-(j+1)*TAU/60)
     m.box(x*.613+.055*Z,(.018,.005,.003),G,(x,y,Z))
    m.box(.741*u-.022*Z,(.015,.042,.072),B,(u,v,Z),.004)
    star(m,.339*u-.08*Z,'z',.049 if i%3 else .089,4,.009,A)
    m.cyl(.612*u-.095*Z,'z',.021,.009,10,G)
   else:
    m.box(u*.674+.048*Z,(.036,.012,.005),B,(u,v,Z))
   m.box(u*.616+.056*Z,(.032,.014,.006),B,(u,v,Z))
  if not L:
   m.ring(-.081*Z,'z',.437,.452,.013,52,A)
   star(m,-.097*Z,'z',.141,8,.005,G)
def nightface(m):
 # Engraved grid sits low behind the raised star lines. Paths are authored, not astronomical data.
 n=level(60,36,16)
 m.revolve(O,'z',[(0,-.033),(.558,-.033),(.582,-.024),(.582,.011),(.572,.022),(.551,.022),(.545,.017),(0,.017)]if L<2 else [(0,-.033),(.579,-.033),(.579,.019),(.551,.019),(0,.019)],n,[B,A,B,G,A,G,J] if L<2 else [B,A,G,J])
 if L<2:
  for r in ([.116,.206,.301,.405,.503] if L==0 else [.202,.301,.503]):m.ring(.0173*Z,'z',r-.0014,r+.0014,.0022,level(48,24,12),A)
  for k in range(12 if not L else 6):
   u,v,z=radial(tick(k,12 if not L else 6))
   m.box(.314*u+.0173*Z,(.46,.0027,.0021),A,(u,v,z))
  # Inclined path along an offset ecliptic.
  m.ring(.019*Z-.072*Y+.067*X,'z',.407,.415,.002,level(60,30,12),G)
  if not L:
   for i in range(36):
    a=tick(i,36);u,v,z=radial(a)
    m.box(u*.562+.0226*Z,(.014,.004,.003),B,(u,v,z))
 # Each path is an original miniature emblem: drum, skiff, pine, distant light, waterfall and crown.
 traces=[[(-.400,.208),(-.302,.283),(-.206,.225),(-.239,.138),(-.350,.132),(-.400,.208)],
 [(-.063,.415),(.057,.343),(.199,.399),(.141,.31),(.017,.276),(-.063,.415)],
 [(.421,.175),(.314,.212),(.267,.116),(.339,.049),(.30,-.079),(.444,-.122)],
 [(.218,-.220),(.326,-.284),(.153,-.293),(.173,-.411),(.024,-.322)],
 [(-.387,-.251),(-.287,-.295),(-.245,-.413),(-.155,-.365),(-.114,-.233),(-.154,-.141)],
 [(-.107,.086),(-.029,.178),(.060,.113),(.157,.142),(.136,-.032),(.039,-.098),(-.087,-.118)]]
 for j,trace in enumerate(traces):
  prev=None
  for i,(x,y) in enumerate(trace):
   c=V((x,y,.0223))
   if prev is not None:
    d=(c-prev).normalized();m.box((c+prev)*.5,(max(.006,(c-prev).length-.005),.006 if L<2 else .009,.004),G,(d,Z.cross(d),Z))
   prev=c
   if i and (x,y)==trace[0]:continue
   if i==0:
    star(m,c+.004*Z,'z',.044 if j!=5 else .032,4,.008,G)
    if L<2:m.cyl(c+.010*Z,'z',.012,.011,level(10,6,4),M,.002)
   elif L<2:
    m.cyl(c+.003*Z,'z',.009 if i%2 else .012,.009,level(10,6,4),M if i%2 else G)
 if not L:
  rng=random.Random(619)
  for i in range(75):
   a=TAU*rng.random();u,v,z=radial(a);r=.09+.440*sqrt(rng.random())
   if min(hypot(u.x*r-x,u.y*r-y)for tr in traces for x,y in tr)<.029:continue
   m.cyl(r*u+.0181*Z,'z',.0027+rng.random()*.0027,.003,5,M if i%4 else A)
def skycursor(m):
 m.ring(O,'z',.032,.082,.037,level(28,18,8),A,level(.005,0,0))
 # Openwork two-ribbed pointer. Looking through the gap leaves the sky visible.
 for s in [-1,1]:
  m.panel(O,'z',[(.059*s,.031),(.031*s,.073),(.012*s,.506),(.001*s,.627),(.029*s,.548)],.014,A)
  if L<2:
   m.panel(.007*Z,'z',[(.050*s,.067),(.034*s,.092),(.019*s,.442)],.003,G)
 m.panel(O,'z',[(-.038,-.048),(-.053,-.19),(0,-.261),(.053,-.19),(.038,-.048)],.021,A)
 if L<2:
  m.ring(.017*Z,'z',.036,.065,.008,level(24,14,8),G)
  star(m,-.166*Y+.012*Z,'z',.048,4,.006,J)
  m.cyl(.499*Y,'z',.028,.02,12,G)
  m.cyl(.499*Y+.012*Z,'z',.017,.013,10,J)
def disc(root):
 q=Build();starbase(q);q.solid('Fixed | Crown register',root)
 sky=empty('Sky_Z',O,root);ptr=empty('Cursor_Z',.079*Z,root)
 for p in [sky,ptr]:p['degrees']=[0,360]
 q=Build();nightface(q);q.solid('Turn | Sky_Z',sky)
 q=Build();skycursor(q)
 if L==2:q.ring(O,'z',.030,.048,.042,8,G)
 q.solid('Turn | Cursor_Z',ptr)
 empty('Socket_Wall',-.1*Z,root);empty('Socket_Use',V((0,-.694,.047)),root)
 empty('Sight_Centre',.017*Z,root);empty('Reader_Tip',.627*Y,ptr)
 empty('Skiff',V((-.063,.415,.0263)),sky)
