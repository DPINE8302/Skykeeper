"""Kiln textures. Original local painting with deterministic glaze, firing and hammer marks."""
from pathlib import Path
import math,os
import numpy as np
from PIL import Image
os.chdir(Path(__file__).resolve().parent)
Path('out/maps').mkdir(exist_ok=True,parents=True)
M={
 'plaster':('32','LimeWash','#f2e2bd',0,.20,512),
 'scuff':('32','Plinth','#eacfa0',0,.20,256),
 'scorch':('32','HoodShade','#bd8654',0,.20,192),
 'biscuit':('31','WheatSlip','#edd7a4',0,.62,160),
 'barley':('31','Sheaf','#224982',0,.62,192),
 'leaf':('31','Baumé','#e9cf9a',0,.61,192),
 'dough':('01','DustyStone','#b48658',0,.30,384),
 'cedar':('05','Cedar','#93532d',0,.23,192),
 'oakend':('05','Firewood','#d19351',0,.21,128),
 'tile':('31','Eggshell','#f0d4a0',0,.59,160),
 'cream':('31','Alabaster','#ffe5ba',0,.57,128),
 'blue':('31','Cobalt','#2d5998',0,.62,128),
 'sun':('31','Floret','#fae2ae',0,.61,160),
 'frieze':('31','Frieze','#224c86',0,.62,160),
 'hammer':('31','CopperSlip','#ba5d2e',0,.65,192),
 'burn':('31','FlameDarkened','#6b3525',0,.42,96),
 'rim':('31','InsideSlip','#ffe2b0',0,.55,96),
 'gold':('04','Brass','#e3a044',1,.62,96),
 'bronze':('08','Bronze','#966041',1,.44,96),
 'clay':('06','BareClay','#bb6541',0,.22,128),
 'brick':('06','FireBrick','#813e2c',0,.18,128),
 'coal':('30','Char','#39252d',0,.15,96),
 'iron':('30','Iron','#493e48',.72,.36,128),
 'ashlar':('01','Shell','#dfbb8a',0,.31,192),
 'blueglass':('31','MilkBlue','#78a5c3',0,.53,128)}
def make():
 rng=np.random.default_rng(271)
 for key,(ref,name,col,metal,smooth,res) in M.items():
  c=np.array(list(bytes.fromhex(col[1:])),float)
  y,x=np.mgrid[0:res,0:res]/res;u=x-.5;v=y-.5;r=np.hypot(u,v);theta=np.arctan2(v,u)
  a=x*math.tau;b=y*math.tau
  S,C,E=np.sin,np.cos,np.exp;g=rng.normal(size=x.shape)
  surf=1.+g*.013+.018*C(2*a+b)+.022*S(3*b+S(a))+.012*C(7*a+S(3*b))
  rgb=np.broadcast_to(c,(res,res,3)).copy()
  if key in ('plaster','scuff','scorch'):
   surf+=.04*S(6*a+S(b))+.02*C(12*b+7*a)+.013*S(35*a+S(b*23))+.015*g-.15*(g>2.76)
   if key=='scuff':
    scars=np.abs(.36*S(4*b+5*a)+.38*S(9*a+b)+.27*C(5*b+S(17*a)))
    surf-=.106*(scars>.799)+.051*(scars>.663)+.046*E(-((scars-.54)/.044)**2)
    rgb[scars>.886]=np.array([186,154,105])
   if key=='scorch':surf+=.09*S(3*b+S(a))+.07*S(5*a+S(b))
  if key=='cedar':
   rings=11.5*a+.21*S(b*2+a)+.52*S(5*a+2*b)
   surf+=.077*S(rings)+.051*S(3*rings)+.026*g-.14*E(-(S(rings*.5)/.14)**2)
  if key=='oakend':
   surf+=.085*C(88*np.hypot(S(a*.5),S(b*.5))+.9*S(2*a-b))+.03*g
  if key=='dough':
   surf+=.033*g+.024*C(10*b+3*a)+.024*S(5*a+S(b))-.23*(g>2.56)
   dust=np.clip((S(4*a+S(7*b))+S(9*b+S(a))+.46*g-1.01)*.3,0,.62)
   rgb+=(np.array([243,232,202])-rgb)*dust[:,:,None]
  if key in ('barley','leaf'):
   mark=np.zeros_like(x,dtype=bool)
   for sign in (-1,1):
    bend=.30 if key=='barley' else .36
    mark|=(abs(u-sign*bend*(v+.32)**2)<.014)&(v>-.4)&(v<.30)
    for i in range(4):
     y0=-.266+.135*i;x0=sign*bend*(y0+.32)**2
     h=sign*(u-x0);z=v-y0
     along=(.17*h+.128*z)/.0453;perp=(.128*h-.17*z)/.213
     mark|=(along>0)&(along<1)&(abs(perp)<.042*S(np.clip(along,0,1)*math.pi)**.55)
   mark|=(abs(v)>.432)|(abs(abs(v)-.387)<.009)
   gold=np.array([241,181,66]);cobalt=np.array([36,73,140])
   rgb[mark]=gold if key=='barley' else cobalt
   rgb[(u*u+(v-.222)**2<.067**2)&(abs(u)>.008)]=np.array([205,130,33])
  if key in ('tile','cream','blue','blueglass','rim'):
   surf+=.012*C(32*b+.5*S(a))+.012*S(13*a+S(b))-.19*(g>2.76)
   surf-=.04*E(-(C(4*a+.12*S(7*b))/.11)**2)
  if key in ('sun','frieze'):
   gold=np.array([237,176,66]);blue=np.array([33,79,149])
   if key=='sun':
    mark=(abs(r-.427)<.012)|(abs(r-.371)<.006)
    for j in range(8):
     ang=math.pi*.25*j
     h=u*C(ang)+v*S(ang);w=u*S(ang)-v*C(ang)
     petal=((h-.211)/.131)**2+(w/(.050 if j%2 else .063))**2<1
     mark|=petal&~((abs(w)<.005)&(h<.208))
    rgb[mark]=blue;rgb[(r<.065)|(abs(r-.35)<.009)]=gold
   else:
    mark=(abs(v)>.415)|(abs(abs(v)-.348)<.017)
    vx=np.abs(u)-.25
    mark|=(np.abs(np.hypot(vx,v*.63)-.178)<.028)|(np.hypot(vx,v*.66)<.071)
    mark|=(abs(u)<.04*(1-abs(v)*4))
    rgb[mark]=gold
  if key in ('ashlar','clay','brick','coal','burn'):
   surf+=.036*S(6*a+2*b)+.033*S(9*b+S(a))+.025*g-.19*(g>2.49)
   if key in ('burn','coal'):surf+=.14*S(2*a+S(4*b))+.1*S(5*a+S(b))
  if key=='hammer':
   # Independent copper-red ceramic dots left by a rounded paddle during forming.
   for j in range(12):
    for i in range(12):
     cx=(i+.23+.5*(j%2)+rng.random()*.19)/12;cy=(j+.12+rng.random()*.31)/12
     R=(.039+rng.random()*.009)
     h=(x-cx+.5)%1-.5;w=(y-cy+.5)%1-.5;d=np.hypot(h,w)/R
     surf+=np.where(d<1,(-.09+.11*C(d*4+.7)+2.4*w)*S(d*math.pi),0)
   surf+=.021*g+.022*C(31*b+.49*S(9*a))
  if key in ('iron','gold','bronze'):
   surf+=.047*S(a+2*b)+.046*S(3*b+S(7*a))+.022*C(37*a+3*b)+.03*g
   surf+=.055*E(-(C(4*b+.2*S(3*a))/.20)**2)
  Image.fromarray(np.clip(rgb*surf[:,:,None],0,255).astype(np.uint8)).save('out/maps/'+key+'.png')
if __name__=='__main__':make()
