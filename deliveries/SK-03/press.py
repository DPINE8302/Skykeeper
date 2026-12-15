"""Screw press • profile informed by Sheet-01, distinguished by a paired-horn apron, arching drainage run and lapis guild marks."""
import sys, os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from meshkit import *
def press(L):
 R=stage(1,L);hi=L==0;mid=L==1;far=L==2
 f=Part('Frame');d=Part('Cradle');v=Part('Vat')
 p=Part('Platen',(0,.17,1.35));s=Part('Screw',(0,.17,2.3))
 pitch=.089;stroke=.356
 for sign in [-1,1]:
  x=.79*sign
  for side in [-1,1]:
   y=.17+side*.63
   if not far:
    d.box((x,y,.15),(.42,.4,.30),'stone',.043 if hi else 0)
    if hi:d.box((x,y,.291),(.4,.374,.052),'stone',0)
   f.beam((x,y,.415 if not far else .14),(.69*sign,.17+side*.061,1.63),.217,.181,'pine',.022 if hi else 0,cap='end' if hi else None,wx=.85)
   if hi:
    f.beam((x,y,.413),(x-.01*sign,y-.05*side,.535),.245,.215,'toast')
    f.cyl((x,y+side*.077,.473),(x,y+side*.131,.473),.028,'gold',6)
  if not far:
   d.box((x,.17,.383),(.286,1.616,.162),'toast',.015 if hi else 0,long=1,cap='end' if hi else None)
   if hi:
    d.box((x,-.608,.385),(.297,.077,.176),'gold')
    d.box((x,-.65,.385),(.156,.019,.086),'bronze')
    for a in [-1,1]:
     d.cyl((x+.117*a,-.638,.385),(x+.117*a,-.661,.385),.015,'gold',6)
  else:d.box((sign*.84,.165,.13),(.32,1.67,.26),'stone')
 if not far:
  for k in [-1,1]:
   d.box((0,.17+k*.36,.355),(1.572,.204,.147),'pine',.015 if hi else 0,long=0)
  d.lathe((0,.17,0),[(.592,.406),(.631,.44),(.631,.50),(.608,.517)] if hi else [(.61,.42),(.61,.51)],'stone',16 if hi else 12)
  d.box((0,-.635,.402),(.315,.73,.083),'stone',.015 if hi else 0,long=1)
  for a in [-1,1]:
   d.box((a*.138,-.616,.465),(.069,.762,.078),'stone',long=1)
  if hi:
   d.box((0,-.642,.447),(.207,.713,.012),'bronze',long=1)
   for k in [-1,1]:d.box((k*.133,-.94,.465),(.066,.044,.08),'gold',long=1)
 else:
  d.box((0,.17,.394),(1.70,.9,.18),'pine',long=0)
  d.box((0,-.657,.43),(.323,.686,.104),'stone')
 f.box((0,.17,1.725),(2,.367,.21),'pine',.026 if hi else 0,long=0,cap='end' if hi else None)
 if not far:
  for a in [-1,1]:
   f.box((a*.717,.17,1.725),(.21,.39,.232),'gold',.021 if hi else 0,long=0)
   if hi:
    f.box((a*.717,-.030,1.725),(.131,.019,.131),'blue',.01,long=1)
    f.cyl((a*.717,-.03,1.725),(a*.717,-.064,1.725),.055,'gold',8)
    f.cyl((a*.717,.35,1.725),(a*.717,.396,1.725),.049,'gold',8)
    f.beam((a*.72,.143,1.317),(a*.47,.143,1.66),.12,.117,'toast')
  f.box((0,.17,1.719),(.256,.397,.244),'bronze',.011 if hi else 0)
  if hi:f.coin((0,-.029,1.725),.112)
 if hi:
  # water-cooled ashlar bed; independent tapered staves with functional drainage slots
  for i in range(22):
   a=i*tau/22
   v.beam((.4695*sin(a),.17-.4695*cos(a),.50),(.498*sin(a),.17-.498*cos(a),1.022+(i%3-1)*.004),.131,.076,'toast' if i%7==2 else 'pine',0,V((cos(a),sin(a),0)),cap='end',wx=1.06)
 elif mid:v.lathe((0,.17,0),[(.51,.51),(.538,1.023),(.462,1.023),(.44,.51)],'pine',16,cap=False)
 else:v.lathe((0,.17,0),[(.51,.475),(.54,1.025),(.444,1.025)],'pine',9,cap=False)
 for z,r in [( .60,.55),(.928,.57)]:
  if hi:v.lathe((0,.17,z),[(r-.045,-.058),(r,-.053),(r,.052),(r-.045,.058)],'gold',16,cap=False)
  else:v.lathe((0,.17,z),[(r,-.045),(r,.045)],'gold',14 if mid else 8,cap=False)
  if hi:
   v.lathe((0,.17,z),[(r+.003,-.021),(r+.003,.021)],'blue',16,cap=False)
   for i in range(6):
    angle=i*tau/6;e=V((sin(angle),-cos(angle),0));c=V((0,.17,z))
    if z>.7 and not i:continue
    v.cyl(c+e*(r-.003),c+e*(r+.011),.019,'gold',5)
 if hi:v.coin((0,.17-.573,.928),.083)
 # Floating shoe below thrust bearing, stationary relative to screw angle.
 p.lathe((0,.17,0),[(.406,1.35),(.432,1.364),(.432,1.433),(.402,1.448)] if hi else [(.419,1.35),(.419,1.445)],'toast',14 if hi else 10 if mid else 6)
 if not far:p.lathe((0,.17,0),[(.18,1.445),(.13,1.465),(.13,1.495)],'gold',8)
 s.lathe((0,.17,0),[(.074,1.462),(.074,2.4)],'bronze',10 if hi else 8 if mid else 5,smooth=True)
 if hi or mid:
  # Thread vanishes into the spindle. 8 turns × 89 mm. 4-turn travel.
  n=(8 if hi else 6)*8
  s.start()
  for i in range(n+1):
   a=tau*8*i/n;z=1.502+pitch*8*i/n
   s.verts([(r*cos(a),.17+r*sin(a),z+k) for r,k in [(.071,-.029),(.100,0),(.071,.028)]])
  for i in range(n):
   for h in [0,1]:
    j=i*3+h;s.face([j,j+3,j+4,j+1],'gold' if hi else 'bronze',smooth=True)
  s.face([0,1,2],'bronze');s.face([n*3+2,n*3+1,n*3],'bronze')
 if not far:
  s.lathe((0,.17,0),[(.107,2.213),(.128,2.229),(.128,2.355),(.107,2.372)] if hi else [(.124,2.215),(.124,2.37)],'gold',10 if hi else 8)
 s.cyl((-.701,.17,2.30),(.701,.17,2.30),.043,'pine' if not far else 'gold',10 if hi else 7 if mid else 4)
 for k in [-1,1]:
  axis=V((k,0,0));c=(0,.17,2.3)
  if hi:
   s.lathe(c,[(.064,.123),(.064,.163),(.048,.181),(.046,.527),(.055,.56),(.055,.611)],['gold','gold','toast','gold','gold'],8,axis,False,smooth=True)
  s.lathe(c,[(.051,.606),(.088,.64),(.088,.708),(.044,.76)] if hi else [(.071,.617),(.071,.743)],'gold',8 if hi else 6 if mid else 4,axis,smooth=True)
 for a in [f,d,v,p,s]:
  o=a.obj(R)
  if a==s:
   o['pitch_m']=pitch;o['stroke_m']=stroke;o['turns']=4
  if a==p:o['stroke_m']=stroke
 empty('SOCKET_Feed',(0,-.192,1.147),R);empty('SOCKET_Runoff',(0,-1,.43),R)
 empty('SOCKET_Wind',(0,.17,2.3),R)
 col=empty('COL_Box',(0,.17,.918),R);col['size_xyz_gltf']=[2.,1.836,1.65];col['collision']='world obstruction; valve swept zone separate'
 empty('SOCKET_ServiceStep',(.77,-.485,.55),R)
 finish(R,1,L)
if __name__=='__main__':
 for l in [0,1,2]:press(l)

