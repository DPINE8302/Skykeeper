"""AST-07 • the first measure of daylight. A flared masonry throat, two swinging witness rings."""
def anchorage(m,s):
 # Faceted stone cradle with a stepped carved crown. All measurements in metres.
 m.box(1.444*s*Y,(.300,.112,.250),I,'z',.012)
 m.box(1.343*s*Y-.010*Z,(.260,.144,.196),A,'z',.021)
 m.box(1.222*s*Y-.017*Z,(.281,.128,.209),B,'z',.014)
 m.box(1.168*s*Y-.019*Z,(.288,.052,.199),A,'z',.008)
 o=1.293*s*Y
 if L<2:
  m.box(o+.088*Z,(.231,.214,.010),J,'z',.022)
  for y,span,h in [(1.455,.30,.015),(1.399,.296,.016),(1.378,.274,.012),(1.192,.289,.018),(1.145,.282,.014)]:
   m.box(y*s*Y-.003*Z,(span,h,.242 if y>1.39 else .205),A,'z',.003)
  m.ring(o+.098*Z,'z',.081,.099,.020,level(32,16,12),A,level(.003,0,0))
  m.cyl(o+.099*Z,'z',.079,.011,level(28,16,8),B)
  m.cyl(o+.104*Z,'z',.070,.008,level(28,16,8),J)
  star(m,o+.109*Z,'z',.068,8 if s>0 else 4,.011,G)
  m.cyl(o+.117*Z,'z',.022,.012,level(16,10,6),M,level(.003,0,0))
  if not L:
   for j in range(4):
    a=j*pi*.5+pi*.25;t,v,_=radial(a)
    star(m,o+.126*t+.095*Z,'z',.014,4,.006,A)
   m.ring(o+.115*Z,'z',.021,.029,.009,24,G)
   m.ring(o-.111*Z,'z',.059,.076,.011,28,G)
   m.cyl(o-.114*Z,'z',.054,.01,24,J)
   star(m,o-.121*Z,'z',.046,4,.007,A)
   for n in range(11):
    a=pi*(n/10-.5);m.cyl(o+.089*(cos(a)*Y*s+sin(a)*X)+.108*Z,'z',.0035,.004,6,B)
 else:
  m.cyl(o+.097*Z,'z',.101,.019,12,J)
  star(m,o+.108*Z,'z',.080,4,.010,G)
def jamb(m,sign):
 # Horizontal section in local X, −Z. Each substrate runs the full length of the daylight path.
 s=sign
 q=[(.014,-.012),(.040,-.047),(.093,-.048),(.111,.067),(.057,.067),(.014,.012)]
 m.panel(O,'y',[(s*x,z)for x,z in q],2.33,B)
 m.box(.107*s*X-.0225*Z,(.075,2.30,.147),A,'z',.009)
 m.box(.127*s*X-.024*Z,(.031,2.32,.176),B,'z',.008)
 m.box(.112*s*X-.111*Z,(.051,2.285,.008),J)
 m.box(.088*s*X+.053*Z,(.047,2.30,.006),J)
 if L==2:
  m.box(.051*s*X+.048*Z,(.014,2.30,.007),G)
  return
 m.box(.051*s*X+.048*Z,(.012,2.265,.009),G)
 m.box(.119*s*X+.056*Z,(.011,2.277,.012),G)
 m.box(.067*s*X+.055*Z,(.004,2.267,.006),A)
 # Front index: one large slash per 100 mm; quarter slashes are kept only at LOD0.
 for j in range(-44,45):
  if abs(j)<6 or (L and j%4):continue
  mark=j%4==0
  z=.057 if mark else .0564
  m.box(V((s*(.088 if mark else .079),j*.025,z)),(.033 if mark else .012,.006 if mark else .0028,.0025),G)
 for d in [-1,1]:
  o=.132*s*X+.649*d*Y-.007*Z
  m.cyl(o,'y',.016,.957,level(12,8,6),A)
  for h in [.171,.658,1.097]:
   t=.132*s*X+d*h*Y-.007*Z
   m.cyl(t,'y',.018,.034,level(12,8,6),G,.003)
  if not L:
   # Shield and two folded corner leaves at each end of the long jamb.
   c=.132*s*X+d*.176*Y+.055*Z
   m.panel(c,'z',[(-.014,-.033),(.014,-.033),(.014,.033),(0,.057),(-.014,.033)],.033,A)
   pin(m,c+.018*Z,.009,.007,10)
   for j in range(1,5):
    y=d*(.224+.2*j)
    letter(m,str(2*j),V((.089*s,y,.0568)),.024,'z',I,.0023)
   for j in range(5):
    y=d*(.220+.210*j);t=.106*s*X+y*Y-.117*Z
    star(m,t,'z',.013,4,.006,G)
   for j in range(4):
    y=d*(.239+.218*j);o=.146*s*X+y*Y-.02*Z
    m.box(o,(.003,.151,.114),A,'z',.001)
    m.box(o+.002*s*X,(.002,.137,.094),J)
    star(m,o+.003*s*X,'x',.038,4,.0018,G)
def outer(m):
 # A cut, stepped race at radius 88-130 mm. Central channel remains hollow.
 n=level(44,28,16)
 m.ring(O,'z',.086,.130,.019,n,A,level(.002,.001,0))
 if L<2:
  m.ring(.010*Z,'z',.097,.120,.004,n,J)
  for j in range(level(24,12,8)):
   u,v,z=radial(tick(j,level(24,12,8)))
   m.box(.108*u+.0122*Z,(.021 if not j%2 else .010,.003,.0025),G,(u,v,z))
   if not L and j%3==0:
    m.cyl(.125*u+.010*Z,'z',.003,.003,6,B)
 for a in [0,pi]:
  u,v,z=radial(pi/2+a)
  m.panel(.011*Z,(u,v,z),[(.079,0),(.108,-.012),(.131,0),(.108,.012)],.007,G)
  m.cyl(.109*u+.015*Z,'z',.005,.003,level(12,8,6),M)
def inner(m):
 m.ring(O,'z',.033,.066,.016,level(32,20,12),A,level(.002,.001,0))
 if L<2:
  m.ring(.008*Z,'z',.039,.059,.004,level(32,20,12),J)
  for j in range(0,12):
   u,v,z=radial(tick(j,12));m.cyl(.047*u+.010*Z,'z',.003,.003,6,G)
 for s in [-1,1]:
  m.panel(.007*Z,'z',[(0,.021*s),(-.010,.048*s),(.010,.048*s)],.008,G)
  m.panel(.008*Z,'z',[(0,.070*s),(-.009,.053*s),(.009,.053*s)],.006,M)
def slit(root):
 m=Build()
 for d in [-1,1]:jamb(m,d);anchorage(m,d)
 m.solid('Fixed | Meridian opening',root)
 a=empty('Halo_Z',.085*Z,root);c=empty('Witness_Z',.110*Z,root)
 for p,fn in [(a,outer),(c,inner)]:
  p['degrees']=[0,360];m=Build();fn(m);m.solid('Turn | '+p.name,p)
 empty('Sight_Centre',O,root);empty('Socket_Back',-.125*Z,root)
 empty('Socket_Sill',-1.50*Y,root);empty('Socket_Use',V((.131,-.176,.072)),root)
 empty('Halo_Index',.079*Y+.011*Z,a);empty('Witness_Index',.070*Y+.008*Z,c)
