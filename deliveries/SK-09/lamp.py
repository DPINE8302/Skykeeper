"""SK-09 · Lantern cottage wick light. Brass reservoir, aperture, canopy and loop."""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from meshkit import *
def lamp(L):
 R=stage('LMP-01',L);hi=L==0;mid=L==1;lo=L==2
 shell=Part('Crown');body=Part('Reservoir');cage=Part('Mullions');pane=Part('Glazing')
 flame=Part('Flame',(0,0,.144));wheel=Part('Wheel',(0,-.076,.111));ring=Part('CarryLoop',(0,0,.404))
 # Eight-sided silhouette. Widest bands stay at 120 mm radius.
 n=16 if hi else 8
 body.lathe((0,0,0),[(.073,0),(.079,.006),(.079,.015),(.101,.025),(.12,.035),(.12,.048),(.11,.053),(.107,.066),(.093,.07)] if hi else [(.078,0),(.12,.032),(.12,.05),(.093,.069)] if mid else [(.08,0),(.12,.04),(.093,.067)],'gold',n)
 if not lo:
  body.lathe((0,0,0),[(.113,.052),(.113,.064)],'blue',16 if hi else 8,cap=False)
  body.lathe((0,0,0),[(.062,.069),(.062,.084),(.042,.107),(.030,.109),(.028,.118),(.016,.121)] if hi else [(.051,.066),(.052,.095),(.017,.12)],'bronze',12 if hi else 8)
  if hi:body.lathe((0,0,0),[(.052,.091),(.048,.103),(.042,.105)],'gold',16,cap=False)
  body.cyl((0,0,.113),(0,0,.136),.016,'gold',12 if hi else 6)
 else:body.lathe((0,0,0),[(.051,.066),(.012,.138)],'bronze',5)
 if not lo:body.cyl((0,0,.133),(0,0,.152),.006,'wick',8 if hi else 5)
 # Guarded correction wheel within the frame; spin only, no translation.
 if not lo:
  wheel.cyl((0,-.026,.111),(0,-.102,.111),.0045,'bronze',8 if hi else 5)
  wheel.lathe((0,-.083,.111),[(.014,0),(.019,.003),(.019,.014),(.013,.017)] if hi else [(.017,0),(.017,.016)],'gold',10 if hi else 6,-Y)
  if hi:
   wheel.cyl((0,-.099,.111),(0,-.103,.111),.011,'blue',8)
   wheel.cyl((0,-.102,.111),(0,-.105,.111),.004,'gold',8)
   # Small maintenance hatch sits inside the frame; knob is visible outside the glass
 # Sixteen facets on the glazing, alternate pinned uprights.
 if not lo:
  for i in range(8):
   a=tau*(i+.5)/8;x=.097*cos(a);y=.097*sin(a)
   cage.cyl((x,y,.062),(x,y,.273),.0076,'gold',8 if hi else 4)
   if hi:
    for z in [.067,.255]:
     cage.cyl((x,y,z),(x,y,z+.018),.011,'bronze',6)
  # Pane interrupted at the adjustment wheel. Two open leaves on the front.
  for i in range(8):
   ang=lambda a:V((.095*cos(a),.095*sin(a),0))
   e=ang(tau*(i+.5)/8);d=ang(tau*(i+1.5)/8)
   if i!=5:
    pane.start();pane.verts([e+.065*Z,d+.065*Z,d+.272*Z,e+.272*Z])
    pane.face([0,1,2,3],'glass')
   else:
    for low,high in [(.065,.088),(.134,.272)]:
     pane.start();pane.verts([e+low*Z,d+low*Z,d+high*Z,e+high*Z])
     pane.face([0,1,2,3],'glass')
    cage.beam(e+.135*Z,d+.135*Z,.004,.006,'gold')
    if hi:
     for sign in [-1,1]:
      cage.cyl((.025*sign,-.089,.087),(.025*sign,-.089,.134),.003,'gold',5)
 else:
  for i in range(4):
   a=tau*(i+.5)/4;x=.093*cos(a);y=.093*sin(a)
   cage.beam((x,y,.054),(x,y,.28),.014,.014,'gold')
 # Rolled brass eaves, lapis trim and vented louvres
 canopy=[(.102,.265),(.119,.271),(.12,.284),(.113,.293),(.096,.299),(.087,.317),(.073,.334),(.046,.348),(.031,.351),(.03,.365)] if hi else [(.103,.265),(.12,.278),(.097,.296),(.073,.329),(.03,.361)] if mid else [(.106,.263),(.12,.283),(.03,.351)]
 shell.lathe((0,0,0),canopy,'gold',n,smooth=hi)
 if not lo:
  shell.lathe((0,0,0),[(.12,.266),(.12,.277)],'bronze',n,cap=False)
  shell.lathe((0,0,0),[(.104,.296),(.092,.313)],'blue',n,cap=False)
  shell.cyl((0,0,.35),(0,0,.378),.021,'bronze',10 if hi else 6)
  shell.cyl((0,0,.367),(0,0,.381),.025,'gold',10 if hi else 6)
  if hi:
   # Pressed directional flutes and seam bosses
   for i in range(8):
    a=tau*(i+.5)/8;d=V((cos(a),sin(a),0))
    shell.tube([r*d+z*Z for r,z in [(.106,.296),(.09,.32),(.074,.336),(.041,.35)]],.0033,'gold',5,Z)
    shell.cyl(.115*d+.28*Z,.123*d+.28*Z,.0047,'bronze',5)
    body.cyl(.114*d+.043*Z,.123*d+.043*Z,.0047,'bronze',5)
    shell.cyl(.028*d+.357*Z,.031*d+.357*Z,.004,'wick',6)
 else:shell.cyl((0,0,.34),(0,0,.377),.023,'gold',4)
 m=20 if hi else 12 if mid else 8
 ring.tube([(.036*cos(tau*i/m),0,.404+.036*sin(tau*i/m)) for i in range(m)],.010,'gold',8 if not lo else 4,closed=True)
 # Off-axis loft catches a lean without intersecting the chimney. Flame is its own object, not light painted on glass.
 flame.lathe((0,0,.144),[(.006,0),(.019,.015),(.022,.032),(.012,.052),(.006,.068),(.001,.089)] if hi else [(.005,0),(.019,.023),(.014,.048),(.001,.084)] if mid else [(.011,0),(.017,.032),(.001,.09)],'flare',10 if hi else 6 if mid else 4,smooth=True)
 for q in flame.v:q.x+=.011*sin(4.2*q.z/.089)*(q.z/.089)
 for p in [shell,body,cage,pane,flame,wheel,ring]:p.obj(R)
 empty('SOCKET_Wick',(0,0,.144),R);empty('SOCKET_Hang',(0,0,.44),R);empty('SOCKET_Carry',(0,0,.424),R)
 R['collision']='Loose item; no solid proxy. Foot rests on plane z=0.'
 finish(R,'LMP-01',L)
if __name__=='__main__':
 for l in range(3):lamp(l)

