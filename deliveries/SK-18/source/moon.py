"""AST-05: eight discrete lunar silhouettes, independent reading arm, 56 machined ticks."""
def lunar(m,o,phase,r):
 n=level(16,10,6)
 if phase==0:return
 if phase==4:
  m.cyl(o,'z',r,.00184,2*n,I);return
 # The lit side of the waxing disc is on the right in its local frame.
 direction=1 if phase<4 else -1
 theta=min(phase,8-phase)*pi/4.
 pts=[(direction*r*cos(t*pi/n-pi*.5),r*sin(t*pi/n-pi*.5)) for t in range(n+1)]
 pts+=[(direction*r*cos(theta)*cos(t*pi/n-pi*.5),r*sin(t*pi/n-pi*.5)) for t in range(n-1,0,-1)]
 # For a half phase straight terminator, use one chord rather than redundant collinear samples.
 if phase in (2,6):pts=pts[:n+1]
 m.panel(o,'z',pts,.0018,I)
def model(root):
 empty('Sight_Centre',O,root,'ARROWS')
 empty('Socket_Wall',(0,0,-.05),root,'ARROWS')
 empty('Socket_Use',(0,-.224,.046),root)
 empty('Index_North',(0,.269,.031),root)
 disk=empty('Moon_Z',par=root);hand=empty('Reader_Z',par=root)
 disk['relative_turn_deg']=360;hand['relative_turn_deg']=360
 hand.rotation_euler.y=radians(-22.5)
 empty('Phase_Full',(0,-.183,.013),disk)
 empty('Needle_Tip',(0,.264,.039),hand)
 fixed=Build();n=level(88,44,24)
 fixed.revolve(O,'z',[(0,-.05),(.29,-.05),(.293,-.046),(.338,-.046),(.35,-.036),(.35,-.022),(.342,-.017),(.346,-.012),(.346,.001),(.333,.009),(.266,.009),(.261,-.009),(0,-.009)] if not L else [(0,-.05),(.318,-.05),(.35,-.034),(.35,.002),(.328,.009),(.265,.009),(.262,-.009),(0,-.009)],n,
  [B,G,B,A,B,G,B,G,A,J,B,B] if not L else [B,A,B,A,J,B,B])
 fixed.ring(O+.016*Z,'z',.319,.333,.018,n,A,level(.003,0,0))
 fixed.ring(O+.014*Z,'z',.263,.275,.014,n,G,level(.0015,0,0))
 if L<2:
  fixed.ring(O+.009*Z,'z',.273,.296,.0035,n,J)
  ticks=56
  angles=sum([notch(tick(i,ticks),(0.009 if i%(ticks//8)==0 else .0058)) for i in range(ticks)],[])
  cut_arc(fixed,O,.296,.32,.008,.019,A,angles,.0024,True)
  for i in range(8):
   a=pi/2-i*pi/4;u,v,z=radial(a)
   pin(fixed,u*.326+.0256*Z,.00486,.0045,8)
   if not L and i:letter(fixed,str(i*7).zfill(2),u*.285+.011*Z,.0158,(-v,u,Z),G,.0018)
 else:fixed.ring(.013*Z,'z',.296,.322,.009,20,A)
 # A fixed north cut selects the phase; its underside remains outside the moving plate.
 fixed.panel(.027*Z,'z',[(-.022,.324),(.022,.324),(.016,.285),(0,.261),(-.016,.285)],.008,G)
 fixed.panel(.031*Z,'z',[(-.005,.307),(.005,.307),(0,.276)],.002,J)
 if L==0:
  for i in range(8):
   u,v,z=radial(i*pi/4+pi/8)
   fixed.cyl(u*.309-.0475*Z,"z",.008,.0038,10,B)
   fixed.box(u*.309-.049*Z,(.008,.0015,.0015),G,(u,v,Z))
 fixed.solid('Case | 56-cut scale',root)
 dial=Build()
 dial.cyl(-.001*Z,'z',.256,.01,level(80,48,28),J,level(.002,0,0))
 if L<2:
  for r in (.116,.244):dial.ring(.0043*Z,'z',r,r+.003,.0022,level(64,40,20),G)
  dial.ring(.004*Z,'z',.08,.087,.004,level(48,28,12),A)
  for i in range(8):
   u,v,z=radial(i*pi/4+pi/8)
   if L==0:
    star(dial,.171*u+.0046*Z,(u,v,z),.013,d=.0024)
    for f in [.12,.138,.209,.23]:dial.cyl(f*u+.0045*Z,'z',.0026,.002,6,G)
    dial.panel(.0045*Z,'z',[(p.x,p.y)for p in [.030*u,.046*u-.012*v,.105*u,.046*u+.012*v]],.002,G)
   else:dial.cyl(.172*u+.0045*Z,'z',.007,.0022,6,G)
 for i in range(8):
  u,v,z=radial(pi/2-i*pi/4)
  c=.183*u
  dial.cyl(c+.0061*Z,'z',.054,.005,level(32,20,8),A)
  dial.cyl(c+.00925*Z,'z',.0476,.002,level(28,16,8),J)
  lunar(dial,c+.0107*Z,i,.0455)
 if L<2:
  dial.cyl(.005*Z,'z',.059,.006,32 if not L else 20,M)
  if not L:
   for i in range(16):
    u,v,z=radial(i*pi/8)
    dial.box(u*.068+.005*Z,(.017,.0023,.003),G,(u,v,z))
 dial.solid('Turn | eight phase wheel',disk)
 h=Build()
 h.panel(.038*Z,'z',[(-.009,-.107),(.009,-.107),(.008,.192),(.016,.211),(0,.264),(-.016,.211),(-.008,.192)],.006,A)
 if L<2:
  h.panel(.041*Z,'z',[(-.003,-.074),(.003,-.074),(.003,.213),(0,.244),(-.003,.213)],.002,J)
 h.cyl(-.094*Y+.039*Z,'z',.017,.009,level(20,12,8),G)
 h.cyl(.0315*Z,'z',.032,.029,level(32,16,8),B)
 h.cyl((.04535 if L<2 else .046)*Z,'z',.028,.008,level(24,16,8),G,level(.002,0,0))
 if L<2:star(h,.049*Z,'z',.020,d=.002,mat=J)
 h.solid('Turn | waterline hand',hand)
