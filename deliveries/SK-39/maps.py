"""Pippa's orchard palette. Analytic wear, end grain and hand-drawn packet marks; no vendor textures."""
from pathlib import Path
import math,os
import numpy as np
from PIL import Image,ImageDraw
os.chdir(Path(__file__).resolve().parent)
Path('out/maps').mkdir(exist_ok=True,parents=True)
M={
 'pine':('07','Pine','#bd8c57',0,.26,384),
 'light':('07','SunPine','#dfb675',0,.25,256),
 'oil':('07','Oiled','#955d32',0,.37,256),
 'grey':('07','EndGrey','#b49c80',0,.2,128),
 'feet':('07','Waterline','#80553d',0,.21,128),
 'rub':('07','Rubbed','#e0a356',0,.48,128),
 'air':('07','DriedStrips','#d8a35f',0,.26,192),
 'blue':('03','Lapis','#244788',0,.68,128),
 'gold':('04','Brass','#ce973f',1,.66,96),
 'bronze':('08','Bronze','#886136',1,.44,96),
 'rind':('37','Rind','#b53b26',0,.45,96),
 'pulp':('37','DriedApple','#ffd278',0,.19,96),
 'seed':('37','Grain','#bb8839',0,.18,128),
 'sprout':('17','Sprout','#497740',0,.19,96),
 'label':('22','LotCard','#dfc899',0,.09,128),
 'cloud':('22','Cloudwood','#efd9ac',0,.09,128),
 'stamp':('22','AppleLot','#f6db98',0,.09,128)}
def make():
 rng=np.random.default_rng(3901)
 for key,(ref,name,col,metal,smooth,res) in M.items():
  c=np.array(list(bytes.fromhex(col[1:])),float);rgb=np.broadcast_to(c,(res,res,3)).copy()
  y,x=np.mgrid[0:res,0:res]/res;u=x-.5;v=y-.5;a=x*math.tau;b=y*math.tau
  S,C,E=np.sin,np.cos,np.exp;g=rng.normal(size=x.shape)
  surf=1.+g*.013+.018*C(2*a+b)+.022*S(3*b+S(a))+.012*C(7*a+S(3*b))
  if ref=='07':
   t=np.hypot(S((a-1.7)*.5),S((b-.7)*.5)*.62)
   if key=='grey':surf+=.07*C(62*np.hypot(S(a*.5),S(b*.5))+.6*S(2*a-b))+.033*g
   else:
    rings=a*max(8,int(res/22))+.43*S(b+S(a*3))+.49*S(4*a+2*b)+2.8*E(-(t/.19)**2)
    surf+=.047*S(rings)+.029*S(2*rings)+.009*g-.111*E(-(S(rings*.5)/.135)**2)
    if key=='pine':surf-=.25*E(-(t/.049)**2)+.12*E(-((t-.069)/.007)**2)
    if key=='light':surf-=.051*E(-(S(12*a+S(b))/.38)**2)*S(b*3)
    if key=='air':
     # Dark amber juice splashes soak into the slats in partial rings.
     spot=np.hypot(S(a*.5+1.2),S(b*.5))+.006*g;surf-=.22*E(-((spot-.308)/.02)**2)+.10*(spot<.28)
    if key=='oil':surf+=.063*E(-(S(5*a+S(2*b)*.1)/.081)**2)*(C(3*b+S(6*a))>.4)
    if key=='feet':surf+=.07*S(a+S(b*3))+.054*g-.119*E(-((S(b+.21*C(3*a))-.3)/.34)**2)
  if ref=='37':surf+=.031*g+.04*S(12*a+S(2*b))
  if key=='seed':
   for j in range(19):
    for i in range(15):
     dx=(x-(i+j%2*.5+rng.uniform(-.25,.25))/15+.5)%1-.5
     dy=(y-(j+rng.uniform(-.25,.25))/19+.5)%1-.5
     a0=rng.random()*3;h=(dx*C(a0)+dy*S(a0))/.031;w=(dy*C(a0)-dx*S(a0))/.017
     surf+=np.where(h*h+w*w<=1,.118+.18*w-.136*(abs(w)<.08)+.13*rng.random(),0)
  if key in ('gold','bronze'):surf+=.07*S(a+2*b)+.048*S(3*b+S(7*a))+.02*C(37*a+3*b)+.03*g
  image=Image.fromarray(np.clip(rgb*surf[:,:,None],0,255).astype(np.uint8))
  if ref=='22':
   d=ImageDraw.Draw(image);ink='#22417a' if key!='label' else '#875432';green='#457557'
   d.rectangle((3,3,124,124),outline=ink,width=4)
   d.line((13,104,115,104),fill=ink,width=3)
   if key=='cloud':
    for x,y in [(67,27),(46,43),(84,46),(33,65),(97,64)]:d.ellipse((x-17,y-14,x+17,y+14),fill=ink)
    d.polygon([(45,101),(63,77),(36,60),(63,67),(65,38),(71,71),(94,60),(73,81),(87,101)],fill=ink)
   elif key=='stamp':
    for x in [49,78]:d.ellipse((x-27,37,x+27,96),fill='#b8432b')
    d.line((62,48,60,21),fill=ink,width=6);d.ellipse((65,14,102,28),fill=green)
   else:
    d.line((44,94,75,15),fill=ink,width=4)
    for i in range(3):
     x=51+i*8;y=77-20*i
     d.polygon([(x,y),(x-25,y-13),(x-24,y-26),(x-3,y-14)],fill=green)
     d.polygon([(x,y),(x+19,y-8),(x+35,y-4),(x+17,y+5)],fill=green)
  image.save('out/maps/'+key+'.png')
if __name__=='__main__':make()
