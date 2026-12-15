"""Hull wash house. Original swept grain, leather, mineral and textile definitions."""
from pathlib import Path
import math,os
import numpy as np
from PIL import Image
os.chdir(Path(__file__).resolve().parent)
Path('out/maps').mkdir(exist_ok=True,parents=True)
M={
 'oak':('05','Oak','#925633',0,.28,512),
 'end':('05','OakSockets','#c4874b',0,.25,128),
 'shine':('05','Burnished','#bd7739',0,.43,256),
 'pine':('07','Pine','#bd8c57',0,.26,384),
 'grey':('07','CutEnd','#b49c80',0,.19,128),
 'pineleg':('07','RainDark','#876347',0,.29,192),
 'dark':('05','Soaked','#713823',0,.19,192),
 'tide':('05','Mineral','#985c39',0,.21,256),
 'blue':('03','Lapis','#244788',0,.68,128),
 'gold':('04','Brass','#d39a3c',1,.66,96),
 'bronze':('08','Bronze','#886136',1,.44,96),
 'pot':('31','HarbourWare','#edd6aa',0,.62,160),
 'edge':('31','Cobalt','#2d5998',0,.62,128),
 'salt':('31','LimeScale','#aad1bf',0,.34,128),
 'clay':('06','BareFoot','#b75837',0,.29,96),
 'cream':('35','WashBar','#ffdfa6',0,.38,96),
 'leather':('23','SealBrown','#643e29',0,.32,128),
 'rub':('23','HeelGrain','#b5662d',0,.41,128),
 'old':('23','JointPatina','#452a22',0,.28,128),
 'mud':('36','Mud','#694932',0,.12,128),
 'linen':('10','Bleached','#ead8ae',0,.12,128),
 'indigo':('10','Indigo','#2a5389',0,.12,128),
 'or':('10','GoldThread','#e2a93f',0,.18,128)}
def make():
 rng=np.random.default_rng(451)
 for key,(ref,name,col,metal,smooth,res) in M.items():
  c=np.array(list(bytes.fromhex(col[1:])),float);rgb=np.broadcast_to(c,(res,res,3)).copy()
  y,x=np.mgrid[0:res,0:res]/res;u=x-.5;v=y-.5;a=x*math.tau;b=y*math.tau
  S,C,E=np.sin,np.cos,np.exp;g=rng.normal(size=x.shape)
  surf=1.+g*.013+.018*C(2*a+b)+.022*S(3*b+S(a))+.012*C(7*a+S(3*b))
  if ref in ('05','07'):
   t=np.hypot(S((a-1.7)*.5),S((b-.7)*.5)*.62)
   if key in ('grey','end'):surf+=.079*C(65*np.hypot(S(a*.5),S(b*.5))+.54*S(2*a-b))+.027*g
   else:
    rings=a*max(8,int(res/22))+.43*S(b+S(a*3))+.49*S(4*a+2*b)+2.8*E(-(t/.19)**2)
    surf+=.072*S(rings)+.039*S(2*rings)+.019*g-.161*E(-(S(rings*.5)/.135)**2)
    if key in ('pine','oak'):surf-=.25*E(-(t/.049)**2)+.12*E(-((t-.069)/.007)**2)
    if key in ('dark','pineleg'):surf+=.09*S(3*a+1.4*S(b))-.14*(g>2.3)
    if key=='tide':
     # Mineral lines gather at the low point of each run.
     drip=S(a*8+S(b)*.46)**12 * np.clip(.39+.41*S(b+S(a*3))+.1*g,0,1)
     rgb+=(np.array([234,230,187])-rgb)*drip[:,:,None]
  if key in ('gold','bronze'):surf+=.06*S(a+2*b)+.048*S(3*b+S(7*a))+.02*C(37*a+3*b)+.028*g
  if ref in ('23','36'):
   surf+=.044*g+.054*C(4*a+3*b+S(a))-.093*E(-(S(b*9+.48*C(4*a))/.16)**2)
   if key=='mud':
    surf-=.174*(g>1.9)+.088*S(a*3+S(2*b)*3)
  if ref=='31':
   surf+=.018*g-.13*(g>2.8)+.024*S(10*a+S(12*b))
   if key=='salt':
    surf+=.129*S(4*b+1.2*S(3*a))+.061*C(32*a+g)+.028*g
  if ref=='10':
   surf+=.086*C(59*a)+.061*S(54*b)+.06*C(39*a+37*b+S(a))
  Image.fromarray(np.clip(rgb*surf[:,:,None],0,255).astype(np.uint8)).save('out/maps/'+key+'.png')
if __name__=='__main__':make()
