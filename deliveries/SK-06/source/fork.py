"""OPT-02: cast bronze saddle and two-stage hand drive. All vectors in metres."""
def cameo(m,o,r,ax='z'):
 # Recessed lapis split-sun tile: a pair of half-discs divided by the flat keel.
 a,b0,d=axes(ax);o=V(o)
 m.box(o,(2.78*r,2.18*r,.024),J,ax,.018)
 if L==2:return
 for sign in (-1,1):
  arc=[(sign*(cos(i*pi/10-pi/2)*.87+.045)*r,sin(i*pi/10-pi/2)*.87*r) for i in range(11)]
  m.panel(o+d*.017,ax,arc,.012,A if sign==1 else G)
 if L==0:
  for i in (-1,1):
   m.box(o+i*1.38*r*a+d*.012,(.015,2.18*r,.024),G,ax)
   m.box(o+i*1.09*r*b0+d*.012,(2.84*r,.016,.024),G,ax)
def wheel(m,xc,r,drum,detail):
 n=level(40,24,12);h=(xc,0,0);edge=level(.014,0,0)
 m.ring(h,'x',r*.80,r,.092,n,A,edge)
 if L<2:
  m.ring((xc+.048,0,0),'x',r*.835,r*.887,.014,n,J)
  m.ring((1.243,0,0),'x',drum-.041,drum,.070,n,B)
  if not L:
   for f in (-1,1):m.ring((1.243+f*.039,0,0),'x',drum-.032,drum+.015,.009,n,A)
  m.cyl((1.267,0,0),'x',.146,.158,24,B,.015)
 else:m.cyl((1.267,0,0),'x',.11,.158,8,B)
 m.cyl((xc+.016,0,0),'x',.118,.117,level(20,14,8),G,edge)
 m.cyl((xc+.090,0,0),'x',.068,.044,6,B,0,smooth=False)
 for i in range(6 if L<2 else 4):
  a=tick(i,6 if L<2 else 4)
  u=cos(a)*Y+sin(a)*Z;v=-sin(a)*Y+cos(a)*Z
  m.box(xc*X+u*r*.457,(r*.77,r*.104,.056),A,(u,v,X),level(.015,0,0))
  if L==0:m.cyl((xc+.055)*X+u*r*.923,'x',.018,.022,6,G,smooth=False)
 if L==0 and detail:
  for i in range(36):
   a=tick(i,36);u=cos(a)*Y+sin(a)*Z;v=-sin(a)*Y+cos(a)*Z
   m.box((xc+.061)*X+u*r*.86,(.04 if i%3==0 else .019,.011,.009),G,(u,v,X))
def fork(parent):
 f=Build();f.box((0,.09,0),(3,.18,1.50),I,e=.15)
 f.box((0,.218,0),(2.91,.078,1.43),B,e=.14)
 f.box((0,.29,0),(2.73,.092,1.32),I,e=.1)
 if L<2:
  for x in (-1.21,1.21):
   for z in (-.49,.49):
    f.cyl((x,.347,z),'y',.069,.04,6,G,smooth=False)
 f.cyl((0,.37,0),'y',.643,.076,level(36,24,12),B,level(.015,0,0))
 f.solid('OPT-02 | Fixed footing',parent)
 yaw=empty('Yaw_Y',par=parent);yaw['proposed_deg']='-30:30'
 tilt=empty('Tilt_X',(0,3.42,0),yaw);tilt['elevation_degrees']='5:42';tilt['sign']='elevation = -local X Euler (glTF)'
 empty('Socket_Dish',(0,0,.53),tilt,'ARROWS');empty('Aim_Fork',(0,0,.99),tilt,'ARROWS')
 drive=empty('Handwheel_X',(0,1.27,0),yaw)
 empty('Socket_Use',(1.50,1.27,0),yaw,'ARROWS')
 m=Build();e=level(.014,0,0)
 m.cyl((0,.442,0),'y',.646,.064,level(40,24,12),A,e)
 m.box((0,.564,0),(2.45,.19,.85),B,e=.114)
 m.box((0,.677,0),(2.47,.048,.873),G,e=.113)
 # U-shaped buttresses, a cast web and service inlay.
 side=[(-1.14,.63),(-1.116,3.16),(-1.042,3.21),(-.774,3.20),(-.715,3.14),(-.682,1.44),(-.583,1.155),(-.405,1.02),(-.209,.93),(0,.93)]
 pos=side+[(-x,y) for x,y in reversed(side[:-1])]
 m.panel(O,'z',pos,.39,B)
 for z in (-1,1):
  ax=(X,Y,Z) if z==1 else (-X,Y,-Z)
  cameo(m,(0,.797,z*.209),.102,ax)
 for sgn in (-1,1):
  xx=.91*sgn
  m.box((xx,.822,0),(.58,.265,.69),B,e=.059)
  m.box((xx,.97,0),(.56,.064,.62),A,e=.047)
  m.box((xx,1.073,0),(.455,.153,.481),B,e=.047)
  m.box((xx,3.032,0),(.47,.10,.50),A,e=.046)
  m.ring((xx,3.42,0),'x',.157,.355,.413,level(36,20,12),B,e)
  if L<2:
   m.box((xx,3.160,0),(.406,.182,.38),B,e=.031)
   for d in (-1,1):
    m.ring((xx+d*.215,3.42,0),'x',.161,.282,.044,level(32,16,8),A)
    m.box((xx,2.065,d*.198),(.241,1.734,.025),J,e=.093)
    m.panel(V((xx,2.064,d*.216)),'z',[(0,-.55),(-.041,.0),(0,.55),(.041,0)],.013,A)
    for i in (-1,1):
     m.box((xx+i*.153,2.064,d*.201),(.023,1.76,.033),A)
    if L==0:
     for i in (-1,1):
      m.cyl((xx,2.065+i*.699,d*.22),'z',.044,.031,8,G,smooth=False)
     for i in (-1,1):
      for k in (-1,1):m.cyl((xx+i*.182,.82,d*.351),'z',.038,.033,6,A,smooth=False)
   if not L and sgn==-1:
    for i in range(8):
     a=tick(i,8);m.cyl((-1.132,3.42+cos(a)*.308,sin(a)*.308),'x',.028,.041,6,G,smooth=False)
 # Lower shaft bracket, two tangent lines for a belt between the pulleys.
 m.ring((1.155,1.27,0),'x',.164,.196,.18,level(20,16,12),B,level(.007,0,0))
 if L<2:
  for sign in (-1,1):
   s=(.458-.246)/2.15;c=sqrt(1-s*s)
   p=V((1.243,1.27-.260*s,sign*c*.260));q=V((1.243,3.42-.472*s,sign*c*.472))
   u=(q-p).normalized();m.box((p+q)*.5,(.049,(p-q).length,.022),B,(X,u,X.cross(u)))
 m.solid('OPT-02 | Arch and belt',yaw)
 m=Build();m.cyl((.034,0,0),'x',.137,2.588,level(28,16,8),B,e)
 m.revolve(O,'z',[(0,-.28),(.18,-.28),(.24,-.226),(.24,.221),(.215,.269),(.202,.421),(.299,.448),(.305,.53),(0,.53)],level(32,20,10),[B,A,B,G,B,A,A,B])
 if L<2:
  for side in (-1,1):
   for q in (.355,.604):
    m.cyl((side*q,0,0),'x',.19,.082,level(24,14,6),A,e)
  m.cyl((-1.255,0,0),'x',.219,.10,level(28,16,6),A,e)
  m.cyl((-1.34,0,0),'x',.118,.089,8,B,smooth=False)
  m.cyl((0,0,-.283),'z',.142,.024,level(24,12,6),J)
 wheel(m,1.36,.58,.458,True);m.solid('OPT-02 | Index and spindle',tilt)
 h=Build();wheel(h,1.36,.365,.246,False)
 h.cyl((1.433,-.335,0),'x',.049,.134,level(16,10,6),G,e)
 h.solid('OPT-02 | Tuning wheel',drive)
