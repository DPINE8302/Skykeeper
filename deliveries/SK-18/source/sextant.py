"""AST-10 / portable Moonreach horizon instrument. Angles read 0–80 on the face, not a simulated solution."""
def model(root):
 O0=V((0,.086,0));limit=math.asin(.16/.236);base=-pi/2
 empty('Sight_Centre',O0,root,'ARROWS')
 empty('Socket_Grip',(-.059,-.010,-.04),root)
 empty('Socket_Use',(.012,-.107,.039),root)
 empty('Horizon_Point',(.114,.126,0),root,'ARROWS')
 empty('Reading_Zero',O0+radial(base-radians(40))[0]*.22+.005*Z,root)
 arm=empty('Index_Z',O0,root);arm.rotation_euler.y=radians(-10)
 empty('Needle_Tip',(0,-.226,.014),arm)
 wheel=empty('Adjust_Z',(0,-.169,.026),arm)
 arm['range_deg']=[-40,40];wheel['range_deg']=[0,360]
 m=Build()
 # Open A-shaped cast body. The visual horizon tube is nonfunctional, not coupled to the moving arm.
 for side in [-1,1]:
  u,v,z=radial(base+side*radians(38.5))
  m.panel(O0-.008*Z,(u,v,z),[(0,-.014),(.197,-.009),(.213,-.010),(.213,.01),(.157,.009),(.058,.007),(.030,.014),(0,.014)],.019,A)
  if L<2:
   m.panel(O0+.0011*Z,(u,v,z),[(.036,0),(.069,-.0038),(.178,-.004),(.19,0),(.178,.004),(.069,.0038)],.002,J)
   for f in (.033,.191):pin(m,O0+f*u+.0017*Z,.004,.0024,8)
  if L==0:
   # Twin harp-like braces leave the plate open against the sky.
   m.panel(O0-.009*Z,'z',[(side*x,y) for x,y in [(.004,-.11),(.058,-.061),(.061,-.064),(.033,-.096),(.008,-.122),(.004,-.122)]],.009,B)
 m.box(O0-.105*Y-.008*Z,(.166,.014,.015),A,'z',level(.003,.002,0))
 if L<2:m.ring(O0-.105*Y-.007*Z,'z',.012,.017,.015,level(20,12,8),G)
 if not L:
  # A smaller parallel arc ties the open frame and repeats the index at half radius.
  arc(m,O0,.079,.085,-.0115,-.001,A,base-radians(39),base+radians(39),38)
  arc(m,O0,.133,.138,-.012,-.001,G,base-radians(39),base+radians(39),38)
  for i in range(7):
   u,v,z=radial(base+radians(-30+10*i))
   m.panel(O0+.00025*Z,(u,v,z),[(.078,0),(.082,-.0029),(.086,0),(.082,.0029)],.003,J)
   m.box(O0+.1355*u-.0007*Z,(.005,.0018,.0015),B,(u,v,z))
  for sign in (-1,1):
   pin(m,O0+sign*.052*X-.105*Y-.00025*Z,.004,.003,10)
  star(m,O0-.105*Y+.0009*Z,'z',.011,4,.002,G)
 # Grip at rear left. The rear envelope is fixed by the central padded contact.
 u,v,z=radial(base-radians(31.7))
 m.box(O0+.113*u-.027*Z,(.097,.026,.026),B,(u,v,Z),level(.005,.004,0))
 if L<2:
  for f in (.069,.157):
   m.box(O0+f*u-.024*Z,(.009,.031,.026),A,(u,v,Z),.002)
  if not L:
   for i in range(7):
    m.box(O0+(.080+i*.0105)*u-.028*Z,(.0028,.027,.0226),J,(u,v,Z))
 # Visible arc with a truly recessed register. Centreline of the 41 cuts is independent of LOD.
 arc(m,O0,.187,.236,-.019,-.002,B,base-limit,base+limit,level(58,34,16))
 if L<2:
  arc(m,O0,.19,.215,-.003,.0018,J,base-limit,base+limit,level(58,34,16))
  arc(m,O0,.184,.191,-.014,.003,G,base-limit,base+limit,level(58,34,16))
  arc(m,O0,.231,.235,-.004,.003,G,base-limit,base+limit,level(58,34,16))
  cut=[(base-limit,0)]
  for i in range(41):cut+=notch(base+radians(i*2-40),.0063 if i%5==0 else .0035)
  cut.append((base+limit,0))
  cut_arc(m,O0,.214,.231,-.003,.0026,A,cut,.00145)
  for i in range(9):
   a=base+radians(i*10-40)
   u,v,z=radial(a)
   if L==0:letter(m,str(i*10).zfill(2),O0+u*.203+.0023*Z,.0107,(v,-u,Z),I,.00148)
   else:m.box(O0+u*.204+.002*Z,(.011,.0026,.001),G,(u,v,Z))
   m.box(O0+u*.191+.003*Z,(.007,.0017,.0008),B,(u,v,Z))
 else:arc(m,O0,.194,.217,-.003,.001,J,base-limit,base+limit,16)
 # Gimballed centre on a twin-sided bridge and two upright brackets.
 m.cyl(O0-.013*Z,'z',.026,.032,level(30,18,10),B,level(.003,0,0))
 for sign in [-1,1]:
  m.box(O0+sign*.038*X+.010*Y-.006*Z,(.011,.047,.014),A,'z',level(.002,0,0))
 m.box(O0+.003*Y-.006*Z,(.09,.014,.014),A,'z',level(.002,0,0))
 c=V((0,.126,0))
 n=level(24,16,8)
 m.revolve(c,'x',[(0,-.116),(.011,-.116),(.011,-.104),(.014,-.102),(.014,-.077),(.018,-.074),(.018,.061),(.021,.064),(.021,.092),(.024,.094),(.024,.109),(.021,.112),(0,.112)] if not L else [(0,-.116),(.013,-.116),(.013,-.078),(.018,-.078),(.018,.075),(.024,.077),(.024,.11),(0,.11)],n,[B,A,G,B,G,J,A,A,G,G,A,B] if not L else [B,A,G,J,A,A,B])
 m.cyl(c+.112*X,'x',.019,.004,n,J)
 if L<2:
  m.cyl(c-.116*X,'x',.008,.002,14,J)
  for i in [-.062,-.052,-.038,.038,.052]:
   m.cyl(c+i*X,'x',.021,.006,n,G,level(.0009,0,0))
  if not L:
   m.cyl(c+.115*X,'x',.014,.002,24,M)
   star(m,c+.018*Z,'z',.012,4,.002,G)
   for sign in (-1,1):
    pin(m,O0+sign*.038*X+.002*Z,.004,.0026,10)
   for i in range(12):
    a=i*pi/6;u,v,z=radial(a);m.cyl(O0+.019*u-.029*Z,'z',.002,.002,8,G)
 m.solid('Frame | calibrated sweep',root)
 h=Build()
 h.panel(.011*Z,'z',[(-.012,.004),(.012,.004),(.007,-.108),(.008,-.164),(.012,-.180),(-.012,-.180),(-.008,-.164),(-.007,-.108)],.010,A)
 # Window in the index shoe frames each register number without covering it.
 for side in [-1,1]:
  h.panel(.011*Z,'z',[(side*x,y) for x,y in [(.008,-.178),(.0126,-.178),(.0116,-.213),(.0085,-.213)]],.008,G)
 h.panel(.011*Z,'z',[(-.0116,-.212),(.0116,-.212),(0,-.226)],.008,G)
 h.cyl(.012*Z,'z',.021,.012,level(28,16,8),G,level(.0014,0,0))
 h.cyl(.019*Z,'z',.014,.006,level(24,16,8),J)
 if L<2:
  h.panel(.0165*Z,'z',[(0,-.024),(.0038,-.043),(.0026,-.146),(0,-.154),(-.0026,-.146),(-.0038,-.043)],.0017,J)
  h.panel(.0154*Z,'z',[(0,-.224),(.003,-.213),(-.003,-.213)],.0017,J)
  star(h,.022*Z,'z',.010,4,.0014,I)
 h.solid('Turn | index arm',arm)
 r=Build()
 r.cyl(.001*Z,'z',.012,.016,level(30,18,10),B,level(.001,0,0))
 r.cyl(.010*Z,'z',.010,.008,level(24,14,8),G,level(.0012,0,0))
 if L<2:
  r.box(.0137*Z,(.013,.0017,.0006),J)
 if not L:
  for i in range(16):
   u,v,z=radial(i*pi/8);r.box(.012*u+.001*Z,(.0016,.0018,.011),A,(u,v,z))
 r.solid('Turn | adjustment',wheel)
