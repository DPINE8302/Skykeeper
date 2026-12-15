"""AGR-03 · hand-pinned orchard A-frame with seven pine treads and side stays."""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from meshkit import *
def dw(z):return .244-.053*(z-.046)/2.365
def dp(z):return .290-.245*(z-.046)/2.365
def ladder(L):
 R=stage(3,L);hi=L==0;mid=L==1;lo=L==2
 f=Part('Stiles');d=Part('Pinwork');r=Part('Treads')
 for sx in [-1,1]:
  for sy in [-1,1]:
   x=sx*.244;y=sy*.29
   d.box((x,y,.060),(.112,.120,.120),'gold' if not lo else 'toast',.015 if hi else 0)
   f.beam((x,y,.046),(sx*.191,sy*.045,2.411),.086,.087,'pine',.011 if not lo else 0,wx=.898,dx=.87)
   if hi:
    d.box((x,y,.020),(.104,.118,.040),'bronze',.008)
    d.box((x,y,.107),(.112,.118,.012),'blue')
    d.cyl((x,y+sy*.054,.072),(x,y+sy*.060,.072),.016,'bronze',8)
  # Side stay and supporting pins on both outer cheeks.
  z1=.958;ex=sx*(dw(z1)+.047)
  if not lo:
   f.beam((ex,-dp(z1),z1),(ex,dp(z1),z1),.026,.044,'toast',.006 if hi else 0)
   for side in [-1,1]:
    d.cyl((ex-.019*sx,side*dp(z1),z1),(ex+.024*sx,side*dp(z1),z1),.024,'gold',8 if hi else 5)
   if hi:
    d.cyl((ex+.010*sx,0,z1),(ex+.023*sx,0,z1),.031,'gold',8)
    d.cyl((ex+.02*sx,0,z1),(ex+.026*sx,0,z1),.019,'blue',8)
  if not lo:
   d.box((sx*.193,0,2.434),(.098,.205,.128),'gold',.012 if hi else 0,long=1)
   d.cyl((sx*.239,0,2.429),(sx*.264,0,2.429),.041,'bronze',10 if hi else 6)
   if hi:
    d.cyl((sx*.261,0,2.429),(sx*.27,0,2.429),.025,'gold',8)
    d.box((sx*.194,-.107,2.434),(.073,.012,.082),'blue',.005,long=1)
    d.cyl((sx*.194,-.11,2.434),(sx*.194,-.12,2.434),.019,'gold',8)
 f.box((0,0,2.443),(.428,.18,.114),'pine',.018 if hi else 0,long=0,cap='end' if hi else None)
 if not lo:
  for z in [.40,1.45]:
   f.box((0,dp(z),z),(2*dw(z),.048,.082),'toast',.008 if hi else 0,long=0)
  f.beam((-dw(.4),dp(.4),.4),(dw(1.45),dp(1.45),1.45),.055,.035,'pine',.007 if hi else 0)
 if hi:
  d.box((0,-.09,2.441),(.211,.007,.087),'blue')
  d.coin((0,-.094,2.441),.052,10)
  for k in [-1,1]: d.cyl((k*.087,-.09,2.44),(k*.087,-.098,2.44),.009,'gold',8)
 for step in range(1,8):
  z=.30*step; x=dw(z);y=-dp(z)
  r.box((0,y,z-.026),(x*2,.108,.052),'pine' if step%3!=0 else 'toast',.008 if hi else 0,long=0,cap='end' if hi else None)
  if not lo:
   for sx in [-1,1]:
    d.cyl((x*sx,y-.039,z-.026),(x*sx,y-.064,z-.026),.018,'gold',8 if hi else 5)
    if hi:
     d.cyl(((x+.026)*sx,y,z-.026),((x+.051)*sx,y,z-.026),.019,'bronze',8)
     d.cyl(((x+.049)*sx,y,z-.026),((x+.054)*sx,y,z-.026),.013,'gold',6)
   if hi:
    for v in [-.018,.018]:
     r.box((0,y+v,z-.0006),(2*x-.11,.005,.002),'toast' if step%3!=0 else 'pine',long=0)
  empty(f'SOCKET_Rung{step:02d}',(0,y,z),R)
 f.obj(R);d.obj(R);r.obj(R)
 col=empty('COL_Box',(0,0,1.25),R);col['size_xyz_gltf']=[.6,2.5,.7];col['collision']='obstruction until climb state; trigger and body logic by CORE'
 R['placement']='TRE-02 local x=0, y=0, z=+1.70 m facing +Z. Keep this item upright.'
 finish(R,3,L)
if __name__=='__main__':
 for l in [0,1,2]:ladder(l)

