"""SK-09 • Pippa • deterministic surface tiles. Author with NumPy + Pillow. No external inputs."""
import os,math
import numpy as np
from PIL import Image
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
Path("out/maps").mkdir(exist_ok=True,parents=True)
# ID, label, swatch, material response, physical repeat and role
M={'glass':('09','Glazing','#8fc6cb',0,.89,256),
'wick':('38','Charcoal','#343540',0,.24,64),
'flare':('42','Light','#ffcc76',0,.8,256),
'pine':('07','Pine','#bd8c57',0,.26,384),
'toast':('07','Heartwood','#9e5f36',0,.26,384),
'end':('07','Cut','#ab8e6d',0,.26,128),
'stone':('01','Ashlar','#e3cfac',0,.31,384),
'gold':('04','Brass','#ce973f',1,.66,102),
'blue':('03','Lapis','#244788',0,.68,128),
'bronze':('08','Bronze','#886136',1,.44,128),
'fruit':('37','Apple','#b53b26',0,.45,51),
'leaf':('17','Leaf','#497740',0,.19,64),
'weave':('07','SplitPine','#bd8c57',0,.26,128),
'braid':('12','Hemp','#b18855',0,.19,64),
'cloth':('10','Linen','#ead8ae',0,.12,128)}
def make():
  rng=np.random.default_rng(10882)
  for key,(n,tag,hue,metal,smooth,res) in M.items():
    c=np.array(list(bytes.fromhex(hue[1:])),float)
    y,x=np.mgrid[0:res,0:res]/res
    a=x*math.tau;b=y*math.tau;g=rng.normal(size=x.shape)
    t=1+g*.018; extra=0
    S=np.sin;C=np.cos;E=np.exp
    def band(v,w):return E(-v*v/(w*w))
    if key in ['pine','toast']:
      # Long direction V, low density eccentric knots, restrained earlywood ridges
      l=a+.024*S(2*b+a)+.044*S(3*a-b)+.015*S(8*a+b)
      for u,v in [(.247,.24),(.788,.66),(.534,.875)]:
        dx=x-u;dy=y-v
        zone=band(dx,.046)*band(dy,.085)
        l+=.11*zone*S(53*dx)
        d=np.hypot(dx,dy*.58)
        t+=(-.21+.17*C(460*d))*zone
      f=26*l+1.9*S(7*l)+.3*S(2*b)
      t+=.033*S(3*l)+.053*S(8*l)+.08*S(f)+.028*S(2*f)+.021*S(91*l)
      t+=.048*S(13*l)*S(b)-.25*band(S(f*.5),.19)*(.5+.5*S(3*b+5*l))+.05*S(4*a-b)
      t+=.09*band(S(f*.5-.25),.25)
      t+=.12*band(C(6*a),.15)*band(S(3*b),.37)
      extra=np.stack([0*t,-2*S(f),-4*S(f)],2)
    if key=='end':
      t+=.11*S(90*np.hypot(S(.5*a),S(.5*b))+.5*S(2*b))+g*.018
    if key=='stone':
      t+=.033*S(3*a+b)+.032*C(2*b+S(a))+.04*S(5*b+S(a*3-b))+.017*S(12*b+3*a)+.01*g-.18*(g>2.55)
    if key in ('gold','bronze','blue'):
      t+=.07*S(2*a-b)+.05*S(3*b+S(7*a))+.033*S(41*b+S(a))+.017*g
      t+=.07*band(C(4*b+.2*S(3*a)),.2)
      if key=='gold':extra=np.stack([t*17,t*11,t*9],2)
    if key=='fruit':
      t+=.13*C(b)+.05*S(6*a+b)+.045*S(9*a)+g*.022
      extra=np.stack([22+4*S(b),20*band(C(b*.5),.4),t*-9],2)+((g>2.12)*.25)[:,:,None]*[109,136,80]
    if key=='leaf':t+=.12*S(2*b)+.2*C(a)+.06*C(5*a-2*b)
    if key=='weave':
      # each row overlaps the next; alternate raised stakes
      row=(y*12)%1;offset=.5*(np.floor(y*12)%2)
      r=(x*10+offset)%1
      t+=.13*S(np.pi*row)+.09*C(10*a+offset*math.tau)-.38*band(row,.14)-.12*band(r-.5,.09)+.052*S(41*b+.2*S(10*a))
    if key=='braid':
      t+=.16*S(5*b+3*a)-.21*band(C(2.5*b+1.5*a),.20)+.085*S(20*b+12*a)
    if key=='cloth':
      t+=.03*S(50*a)+.03*S(60*b)+.036*S(5*a)+.015*g
    img=np.clip(c*t[:,:,None]+extra,0,255).astype(np.uint8)
    Image.fromarray(img[::-1]).save(f'out/maps/{key}.png')
if __name__=='__main__':make()


