"""The Procession • AST-03. Three connected, height-stepped orbit arms and an independent index."""
from pathlib import Path
P=Path(__file__).resolve().parent
for script in ['foundation','atlas','export','engrave','orbits']:exec((P/(script+'.py')).read_text())
def radialXZ(a):return (X*cos(a)-Z*sin(a),Y,X*sin(a)+Z*cos(a))
def ball(m,c,r,k,n,h):
 profile=[(r*sin(pi*i/h),-r*cos(pi*i/h))for i in range(h+1)]
 m.revolve(c,'y',profile,n,k)
def anchor(m):
 # Cut stone supports a star field and the annular register.
 if L==0:
  profile=[(0,0),(.466,0),(.492,.023),(.492,.092),(.469,.118),(.430,.119),(.421,.151),(.376,.179),(.322,.412),(.352,.442),(.351,.482),(.315,.501),(.206,.502),(.206,.526),(.156,.568),(.145,.663),(.21,.712),(.239,.735),(.419,.74),(.43,.768),(0,.772)]
  mat=[I,I,I,I,B,G,I,J,A,G,I,I,G,A,B,A,G,A,B,A]
 elif L==1:
  profile=[(0,0),(.49,0),(.49,.10),(.426,.122),(.374,.17),(.324,.423),(.353,.442),(.35,.492),(.205,.519),(.152,.662),(.229,.724),(.423,.748),(0,.762)]
  mat=[I,I,G,I,J,A,G,I,A,A,G,B]
 else:
  profile=[(0,0),(.492,0),(.492,.111),(.371,.166),(.326,.444),(.35,.489),(.152,.557),(.152,.675),(.419,.754),(0,.77)]
  mat=[I,I,I,J,A,G,A,A,B]
 m.revolve(O,'y',profile,level(28,20,12),mat)
 if L<2:
  for i in range(8):
   a=i*pi/4;t,y,u=radialXZ(a);ax=(t,(Y-.23*u).normalized(),(.23*Y+u).normalized())
   v,d,w=ax
   m.box(.362*u+.297*Y,(.048,.29,.035),A,ax,.009)
   m.box(.449*u+.113*Y,(.098,.070,.129),I,(t,y,u),.014)
   if not L:
    m.cyl(.369*u+.421*Y,ax,.026,.045,10,G)
    m.cyl(.499*u+.109*Y,(t,y,u),.024,.034,8,G)
   t,y,u=radialXZ(a+pi/8);d=(Y-.23*u).normalized();w=(.23*Y+u).normalized()
   c=.352*u+.298*Y;ax=(t,d,w)
   if i%2:star(m,c,ax,.082,4,.017,G)
   else:
    m.cyl(c,ax,.072,.013,level(22,12,8),G)
    if not L:
     m.cyl(c+.009*w,ax,.062,.010,21,B)
     m.cyl(c+.014*w,ax,.050,.009,20,I)
     # A cut moon, never used as a puzzle answer.
     if i!=0:m.cyl(c+.019*w+.017*t*(1 if i==2 else -1),ax,.045,.006,18,J)
  if not L:
   for i in range(32):
    t,y,u=radialXZ(tick(i,32));m.box(.228*u+.709*Y,(.023,.047,.061),G,(t,y,u),.004)
 # Front turned register, exact .7 m rim radius.
 n=level(44,36,16)
 m.revolve(O,'y',[(0,.746),(.667,.746),(.70,.765),(.70,.8),(.682,.818),(.632,.818),(.629,.811),(.454,.811),(.448,.818),(.117,.818),(0,.818)] if not L else [(0,.75),(.7,.75),(.7,.81),(.627,.811),(.452,.811),(0,.813)],n,[B,A,G,A,G,A,J,G,A,B] if not L else [B,G,A,J,A])
 if L<2:
  for i in range(24):
   t,y,u=radialXZ(tick(i,24))
   major=i%3==0
   m.box(u*.567+.812*Y,(.010 if major else .005,.004,.094 if major else .051),G,(t,y,u))
   if major:
    m.box(.487*u+.8125*Y,(.036,.036,.005),G,((t+u).normalized(),(t-u).normalized(),Y))
   if not L:
    m.cyl(.669*radialXZ(tick(i+.50,24))[2]+.819*Y,'y',.009,.009,6,B)
    m.box(.693*u+.783*Y,(.041,.019,.012),B,(t,y,u),.006)
    for j in [1,2,3]:
     t1,y1,u1=radialXZ(tick(i+j*.25,24));m.box(.607*u1+.812*Y,(.003,.003,.022),A,(t1,y,u1))
  if not L:
   for i in range(0,24,3):
    t,y,u=radialXZ(tick(i,24))
    # Read from outside the dial.
    letter(m,str(i).zfill(2),.661*u+.819*Y,.033,(t,-u,y),B,.003)
 # Fixed spindle, ray fan between the inner orbit and the star.
 m.cyl(1.062*Y,'y',.034,.514,level(24,16,8),B)
 m.cyl(1.132*Y,'y',.078,.055,level(24,14,8),G,level(.008,0,0))
 S=star_h*Y
 if L<2:
  for i in range(level(20,12,6)):
   v,w,z=radial(tick(i,level(20,12,6)))
   end=.201 if i%2==0 else .174
   m.panel(S,(v,w,z),[(.103,-.019),(end,0),(.103,.019)],.013,G)
 ball(m,S,.144,'Light',level(24,18,10),level(14,10,6))
 if L<2:
  for i in range(level(4,2,1)):
   t,y,u=radialXZ(pi*i/level(4,2,1))
   m.ring(S,(t,y,u),.140,.148,.006,level(28,20,12),G)
  m.ring(S,'y',.141,.148,.010,level(28,20,12),G)
 m.revolve(O,'y',[(0,1.493),(.039,1.495),(.039,1.519),(.019,1.531),(.014,1.56),(0,1.60)],level(16,10,6),[B,G,A,G,G])
def orbit(m,i,r,h,planet,R,a):
 t,y,u=radialXZ(radians(a));ax=(t,y,u)
 m.ring(O,'y',.048,.083,.049,level(20,18,10),A,level(.005,0,0))
 m.box((r+.058)*.5*u,(.029,.022,r-.051),A,ax,.005 if not L else 0)
 if L<2:
  m.ring(O,'y',r-.007,r+.007,.011,level(42,26,12),G)
  m.cyl(.097*u,'y',.021,.036,level(10,8,6),G)
  if not L:
   m.cyl(.106*u,'y',.009,.052,10,B)
   m.box(u*(.073+r)*.5+.0111*Y,(.011,.0026,r-.085),B,ax)
   # Arm counterweight opposite each orbit, outside spindle and clear of the next tier.
   m.box(-.11*u,(.025,.018,.095),A,ax)
   m.cyl(-.164*u,'y',.029,.036,10,B)
   m.cyl(-.164*u+.020*Y,'y',.019,.009,8,G)
  m.cyl(u*r,'y',.033,.039,level(14,8,6),G)
 d=planet-h
 m.cyl(u*r+Y*(d*.5),'y',.014,d,level(12,8,6),A)
 if L<2:
  m.cyl(u*r+Y*(d-R),'y',.031,.036,level(12,10,6),G,.003 if not L else 0)
  m.cyl(u*r+Y*(.041),'y',.021,.022,level(12,8,6),B)
 c=u*r+d*Y
 rows=level(10,8,5) if i==0 else level(14,10,6)
 k=['Ember','Tide',I][i]
 def mat(v,j):
  if not L and i==2:return (B,I,I,'Ember',I,I,G,A,I,I,'Ember',G,I,B)[v]
  if i==2 and v in [rows//3,rows*2//3]:return A
  if i==1 and j%6==0 and v==rows//2:return J
  return k
 ball(m,c,R,mat,level(20,14,9),rows)
 if L<2:
  m.ring(c,'y',R-.004,R+.003,.005,level(24,16,8),G)
  m.cyl(c+(R-.001)*Y,'y',.013,.016,level(12,8,6),A)
  if i==1 and not L:
   for q in range(3):
    v,w,z=radialXZ(pi*q/3)
    m.ring(c,(v,w,z),R-.003,R+.002,.004,24,G)
  if i==2:
   skew=V((0,.96,.28));m.ring(c,(X,skew.cross(X),skew),.090,.101,.004,level(30,18,9),G)
def index(m):
 # Twin point reads the outer register; pointer is a separately movable ring.
 m.ring(O,'y',.048,.091,.027,level(24,16,8),B)
 m.box(.274*Z,(.030,.016,.417),A)
 m.panel(O,'y',[(-.042,-.429),(-.016,-.586),(0,-.618),(.016,-.586),(.042,-.429),(0,-.467)],.013,G)
 if not L:
  m.panel(.006*Y,'y',[(-.017,-.460),(0,-.584),(.017,-.46),(0,-.475)],.005,J)
  m.cyl(.310*Z,'y',.028,.024,12,G)
  m.cyl(.310*Z,'y',.017,.033,10,J)
def model(root):
 q=Build();anchor(q);q.solid('Fixed | astral drum',root)
 for i,(name,r,h,y,R,a)in enumerate(paths):
  p=empty(name,h*Y,root);p['degrees']=[0,360]
  centre=radialXZ(radians(a))[2]*r+(y-h)*Y
  empty('Centre_'+name[:-2],centre,p)
  q=Build();orbit(q,i,r,h,y,R,a);q.solid('Turn | '+name,p)
 p=empty(reader,.854*Y,root);p['degrees']=[0,360]
 q=Build();index(q);q.solid('Turn | '+reader,p)
 empty('Index_Tip',.618*Z,p)
 empty('Sight_Centre',star_h*Y,root);empty('Socket_Floor',O,root)
 empty('Socket_Use',(0,.789,.699),root)
for L in range(3):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 root=empty('AST-03_LOD'+str(L));root['asset']='AST-03';root['units']='m'
 model(root);export(root,L)
