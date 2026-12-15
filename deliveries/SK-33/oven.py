"""HOM-02 • bread oven. Hollow barrel vault on a chipped lime-plaster base and stone worktop."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from objects import *
def enamel(q,x,y,z,w,h,material,reps=1):
 q.start();q.verts([(x+u*w,y,z+v*h) for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]])
 q.face([0,1,2,3],material,crest_uv(q,material,[(0,0),(reps,0),(reps,1),(0,1)]))
def oven(L):
 r=stage('HOM-02',L);hi=L==0;lo=L==2
 pl=Part('BakerPlinth');shell=Part('LimeVault');mouth=Part('BrickReveal');rim=Part('OvenApron');flue=Part('Flue');logs=Part('LogBin');stamp=Part('GuildMark')
 z=.925;cx=-.22;spring=1.267
 # Solid apron, two feet separated by the dry log alcove.
 pl.box((0,-.856,.079),(2.289,1.686,.158),'scuff',.018 if hi else 0)
 pl.box((0,-.508,.486),(2.221,.968,.677),'plaster',.014 if hi else 0)
 for x,w in [(-.909,.366),(.716,.785)]:
  pl.box((x,-1.321,.475),(w,.727,.67),'plaster',.022 if hi else 0)
  if not lo:
   pl.box((x,-1.319,.172),(w+.047,.753,.117),'scuff',.012 if hi else 0,long=0)
   pl.box((x,-1.324,.759),(w+.052,.774,.096),'ashlar',.011 if hi else 0,long=0)
   if hi:
    # Missing plaster exposes stone and an irregular upper boundary, not a rectangular decal.
    left=x-w*.43;right=x+w*.44
    points=[(left,.218),(right,.218),(right,.354),(right-w*.23,.312),(right-w*.29,.337),(left+w*.23,.284),(left+w*.22,.255),(left,.259)]
    plate(pl,points,-1.693,.026,'ashlar','scuff')
    pl.box((x,-1.695,.237),(.031,.012,.03),'burn')
    pl.box((x,-1.695,.266),(w*.38,.011,.012),'scuff')
 rim.box((0,-.899 if not lo else -.90,.858),(2.4,1.798 if not lo else 1.8,.134),'dough',.019 if hi else 0,long=0,cap='ashlar')
 if not lo:
  rim.box((0,-1.714,.802),(2.31,.12,.083),'clay',.009 if hi else 0,long=0)
  pl.box((-.202,-1.317,.721),(1.108,.741,.115),'scuff',.009 if hi else 0,long=0)
  enamel(rim,-.20,-1.8,.854,1.059,.075,'frieze',5)
  # Transport stamps, kept off the usable stone top.
  for j in range(3 if hi else 1):
   x=.714+.194*(j-1) if hi else .714
   pl.box((x,-1.684,.508),(.166,.042,.204),'cream',.012 if hi else 0)
   enamel(stamp,x,-1.706,.508,.142,.168,'barley' if j!=1 else 'leaf')
  if hi:
   for xx in [-.933,-.812,.553,.970]:
    rim.cyl((xx,-1.793,.855),(xx,-1.8,.855),.018,'bronze',8)
   pl.box((-.202,-1.286,.178),(1.067,.703,.074),'cedar',.011,long=0)
  # Unlit stored billets, uneven end-grain.
  rows=[(-.58,.29),(-.402,.302),(-.227,.276),(-.055,.305),(.121,.303),(-.531,.445),(-.349,.45),(-.153,.439),(.072,.468),(-.254,.568)]
  if not hi:rows=[(-.518,.304),(-.247,.298),(.034,.328),(-.335,.516),(-.045,.513)]
  for i,(x,h) in enumerate(rows):
   rr=(.087+.007*sin(i*5.3)) if hi else .125
   logs.lathe((x,-.978+.002*i,h),[(rr*.90,0),(rr,.589+.043*sin(i*1.72)),(rr*.87,.598+.043*sin(i*1.72))] if hi else [(rr,0),(rr,.582+.043*sin(i*1.72))],['cedar','oakend'] if hi else 'cedar',8 if hi else 5,axis=-Y,phase=i*.353)
 # The central aperture is open back to the inner chamber wall.
 def point(a,rx,rz):
  return (cx+rx*cos(a),spring+rz*sin(a))
 n=16 if hi else 10 if not lo else 6
 shell.start()
 for i in range(n+1):
  a=pi*i/n
  for radius,h,depth in [(.875,.668,-1.20),(.875,.668,-.021),(.409,.298,-.021),(.409,.298,-1.20)]:
   x,high=point(a,radius,h);shell.verts([(x,depth,high)])
 for i in range(n):
  for j,m in enumerate(['plaster','plaster','burn','plaster']):
   u=4*i+j;v=4*i+(j+1)%4
   shell.face([u,v,v+4,u+4],m,smooth=j in (0,2))
 for sign in (-1,1):
  x=cx+sign*.642
  shell.box((x,-.610,(.925+spring)/2),(.466,1.176,.342),'plaster')
  if not lo:
   for i in range(2 if hi else 1):
    h=.17 if hi else .34
    mouth.box((cx+.476*sign,-1.238,.925+h*(i+.5)),(.154,.18,h-.004),'brick' if i==0 else 'clay',.009 if hi else 0)
  if hi:
   shell.box((cx+.743*sign,-1.191,1.061),(.175,.035,.15),'scuff',.009)
   enamel(stamp,cx+.743*sign,-1.210,1.061,.139,.12,'sun')
 # Actual interior masonry screen with dark heat stains.
 shell.box((cx,-.095,1.274),(.962,.19,.68),'burn')
 if not lo:
  N=11 if hi else 7
  for i in range(N):
   a=pi*i/N+.004;b=pi*(i+1)/N-.004
   inner,outer=.396,.556
   xy=[point(a,inner,.289),point(a,outer,.44),point(b,outer,.44),point(b,inner,.289)]
   plate(mouth,xy,-1.332 if i==N//2 else -1.32,.166,'ashlar' if i==N//2 else 'clay' if i%3 else 'brick','scorch')
  if hi:
   enamel(stamp,cx,-1.334,1.623,.095,.106,'barley')
   # Dark heat streaks trace the mouth, brass ears mark the baker's guild.
   for j in range(4):
    for i in range(4):
     x=cx-.318+.212*i
     shell.box((x,-.192,1.003+j*.161),(.208,.034,.154),'brick' if (j+i)%3 else 'burn',.005,long=0)
   gild(stamp,cx,-1.201,1.794,.092,1)
   leafspray(stamp,cx,-1.2004,1.697,.42,0)
  else:enamel(stamp,cx,-1.202,1.789,.133,.136,'sun')
 # Side flue capped in exposed stone, with an inset clinker stripe.
 flue.box((.802,-.388,1.459),(.482,.698,1.074),'plaster',.022 if hi else 0)
 flue.box((.802,-.388,2.031),(.579,.764,.138),'ashlar',.017 if hi else 0)
 flue.box((.765,-.797,1.064),(.581,.591,.294),'scuff',.017 if hi else 0)
 if not lo:
  flue.box((.802,-.388,1.881),(.504,.715,.105),'brick',.008 if hi else 0)
  flue.box((.802,-.388,1.83),(.526,.731,.05),'clay',.006 if hi else 0)
  if hi:
   for i in [-1,0,1]:
    flue.box((.802+i*.149,-.735,1.671),(.087,.034,.193),'scorch',.012)
    flue.box((.802+i*.149,-.748,1.675),(.066,.015,.162),'coal',.009)
   flue.box((.802,-.721,1.304),(.273,.078,.197),'cream',.012)
   enamel(stamp,.802,-.761,1.304,.239,.17,'leaf')
  else:enamel(stamp,.802,-.739,1.309,.208,.173,'leaf')
 for p in [pl,shell,mouth,rim,flue,logs,stamp]:print(p.name,p.tri());p.obj(r)
 boxcollider(r,(0,-.9,1.05),(2.4,1.8,2.1));empty('SOCKET_Crock',(.770,-1.55,.925),r)
 empty('SOCKET_ParkLid',(.308,-1.55,.925),r);empty('SOCKET_Mouth',(cx,-1.30,1.12),r);empty('SOCKET_Work',(.770,-2.26,0),r)
 finish(r,'HOM-02',L)
if __name__=='__main__':
 for L in range(3):oven(L)
