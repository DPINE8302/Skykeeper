"""OPT-04. A removable lens on a mechanical receiver, not a beam emitter."""
def prism(root):
 m=Build();a=pi/8
 # Stacked chamfered ashlar: regular octagonal dimension across flats, not across corners.
 def octagon(profile,mat):
  m.revolve(O,'y',[(r/cos(a),z) for r,z in profile],8,mat,a,False)
 octagon([(0,0),(.967,0),(1,.031),(1,.107),(.961,.144),(.909,.144),(.89,.174),(.849,.410),(.901,.448),(.901,.484),(.87,.52),(0,.52)],[I,I,I,I,B,A,I,A,I,I,I])
 if L<2:
  for j in range(8):
   q=tick(j,8);u=sin(q)*X+cos(q)*Z;v=cos(q)*X-sin(q)*Z
   # Square stone facing block with lapis tablet.
   m.box(.879*u+.292*Y,(.577,.213,.049),I,(v,Y,u),.023)
   if j%2==0:cameo(m,.908*u+.292*Y,.09,(v,Y,u))
   else:m.box(.907*u+.292*Y,(.374,.151,.021),J,(v,Y,u),.036)
   if L==0:
    for side in (-1,1):
     m.box(.87*u+.286*Y+side*.306*v,(.023,.238,.025),A,(v,Y,u))
 else:
  for j in range(4):
   q=tick(j,4);u=sin(q)*X+cos(q)*Z;v=cos(q)*X-sin(q)*Z
   cameo(m,.903*u+.297*Y,.09,(v,Y,u))
 n=level(48,24,16)
 m.revolve(O,'y',[(0,.511),(.575,.511),(.575,.546),(.57,.592),(.481,.592),(.415,.731),(.36,.743),(0,.743)],n,[A,B,A,J,A,G,B])
 if not L:
  for j in range(16):
   q=tick(j,16);u=sin(q)*X+cos(q)*Z
   m.cyl(.535*u+.601*Y,'y',.026,.028,6,G,smooth=False)
 m.solid('OPT-04 | Fixed ashlar and cup',root)
 yaw=empty('Receiver_Y',par=root)
 empty('Aim_Prism',(0,1.4,0),yaw,'ARROWS')
 empty('Socket_Interaction',(0,.863,-.83),yaw,'ARROWS')
 m=Build()
 m.ring((0,.540,0),'y',.612,.856,.035,n,B,level(.007,0,0))
 # Ring studs are deliberately off the beam centreline.
 for i in range(4):
  q=tick(i+.5,4);u=sin(q)*X+cos(q)*Z;v=cos(q)*X-sin(q)*Z;o=.743*u
  profile=[(0,.529),(.119,.529),(.119,.591),(.122,.618),(.104,.632),(.094,.698),(.071,.733),(.071,1.026),(.113,1.054),(.113,1.16),(.079,1.205),(.079,1.254),(.091,1.262),(.02,1.37),(0,1.393)]
  if L:profile=[(0,.529),(.116,.529),(.115,.628),(.069,.702),(.069,1.043),(.116,1.049),(.116,1.16),(0,1.393)]
  m.revolve(o,'y',profile,level(20,12,8),level([B,A,G,B,A,G,A,B,A,G,A,B,A,G],[B,A,B,A,G,B,A],[B,A,B,A,G,B,A]))
  if not L:
   for h in (.755,1.001):
    m.cyl(o+h*Y,'y',.081,.038,16,G,.006)
   m.cyl(o+.111*u+1.111*Y,(v,Y,u),.052,.036,8,B,smooth=False)
   m.cyl(o+.13*u+1.111*Y,(v,Y,u),.034,.021,6,G,smooth=False)
 # Small gap to fixed cup; outer bronze post feet stay inside flat circular apron on yaw.
 m.ring((0,1.099,0),'y',.632,.765,.103,n,A,level(.014,0,0))
 if L<2:
  m.ring((0,1.099,0),'y',.763,.773,.044,n,J)
  for i in range(4):
   q=tick(i,4);u=sin(q)*X+cos(q)*Z;v=cos(q)*X-sin(q)*Z
   m.panel(.772*u+1.1*Y,(v,Y,u),[(0,-.092),(.125,0),(0,.092),(-.125,0)],.022,G)
 if L==0:
  for i in range(24):
   q=tick(i+.5,24);u=sin(q)*X+cos(q)*Z
   m.cyl(.699*u+1.152*Y,'y',.014,.014,8,G,smooth=False)
 m.solid('OPT-04 | Guard and register',yaw)
 # The keeper can remove the lens in S-09. Its geometry is isolated under this socket.
 socket=empty('Socket_Crystal',(0,.743,0),yaw)
 m=Build()
 levels=[(0,.002,0),(.284,.002,0),(.425,.192,0),(.472,.539,.5),(.445,.886,0),(.315,.992,.5),(0,1.257,0)]
 rings=[]
 for r,y,off in levels:
  rings.append([m.vert(V((r*cos(tick(i+off,8)+pi/8),y,-r*sin(tick(i+off,8)+pi/8)))) for i in range(8)] if r else [m.vert(y*Y)]*8)
 def tri(a,b,c,shift):
  p,q,r=[V(m.v[k]) for k in (a,b,c)];u=(q-p).normalized();v=(q-p).cross(r-p).normalized().cross(u)
  m.face([a,b,c],[((w-p).dot(u)+shift,(w-p).dot(v)+.4*shift) for w in [p,q,r]],'Glass')
 for i in range(len(levels)-1):
  for a in range(8):
   l=rings[i];h=rings[i+1];z=(a+1)%8
   if levels[i+1][2]>levels[i][2]:
    tri(l[a],l[z],h[a],i*.45+a*.17)
    tri(l[z],h[z],h[a],i*.67+a*.23)
   else:
    if l[a]!=l[z]:tri(l[a],l[z],h[z],i*.36+a*.13)
    if h[a]!=h[z]:tri(l[a],h[z],h[a],i*.16+a*.31)
 m.solid('OPT-04 | Removable crystal',socket)
