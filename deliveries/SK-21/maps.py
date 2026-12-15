"""SK-21 • Pippa • deterministic surface tiles. Author with NumPy + Pillow. No external inputs."""
import os,math
import numpy as np
from PIL import Image
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
Path("out/maps").mkdir(exist_ok=True,parents=True)
# ID, label, swatch, material response, physical repeat and role
M={'reed':('12','Rush','#be853f',0,.21,128),'straw':('12','Straw','#e1ad58',0,.19,128),'grove':('31','Laurel','#efdcaf',0,.67,160),'oak':('05','Oak','#925633',0,.28,512),
'cut':('05','EndGrain','#b8895d',0,.26,128),
'honey':('05','HandWornOak','#ad6a36',0,.32,384),
'gold':('04','Brass','#ce973f',1,.66,102),
'blue':('03','Lapis','#244788',0,.68,128),
'bronze':('08','Bronze','#886136',1,.44,128),
'cloth':('10','Oatmeal','#ead8ae',0,.12,256),
'denim':('10','Indigo','#234884',0,.19,128),
'thread':('10','GoldThread','#e0ac41',0,.18,128),
'crest':('10','ScionStitch','#22467e',0,.14,192),
'clay':('06','FiredFoot','#af6849',0,.24,128),
'ivory':('31','Slip','#f1d7a4',0,.62,128),
'cobalt':('31','Cobalt','#2d5998',0,.62,128),
'vine':('31','LeafGlaze','#f1d7a4',0,.62,160),
'leather':('23','Leather','#643e29',0,.30,128),
'braid':('12','Hemp','#b18855',0,.19,128),
'iron':('30','Iron','#4c4c50',1,.42,128),
'apple':('37','Autumn','#b53b26',0,.25,96),
'oats':('35','Beeswax','#edbc73',0,.34,128),
'ashlar':('01','Ashlar','#e3cfac',0,.31,256)}
def make():
  rng=np.random.default_rng(10882)
  for key,(n,tag,hue,metal,smooth,res) in M.items():
    c=np.array(list(bytes.fromhex(hue[1:])),float)
    y,x=np.mgrid[0:res,0:res]/res
    a=x*math.tau;b=y*math.tau;g=rng.normal(size=x.shape)
    t=1+g*.018; extra=0
    S=np.sin;C=np.cos;E=np.exp
    def band(v,w):return E(-v*v/(w*w))
    if key in ['oak','honey']:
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
    if key=='cut':
      t+=.11*S(90*np.hypot(S(.5*a),S(.5*b))+.5*S(2*b))+g*.018
    if key=='ashlar':
      t+=.033*S(3*a+b)+.032*C(2*b+S(a))+.04*S(5*b+S(a*3-b))+.017*S(12*b+3*a)+.01*g-.18*(g>2.55)
    if key in ('gold','bronze','blue'):
      t+=.07*S(2*a-b)+.05*S(3*b+S(7*a))+.033*S(41*b+S(a))+.017*g
      t+=.07*band(C(4*b+.2*S(3*a)),.2)
      if key=='gold':extra=np.stack([t*17,t*11,t*9],2)
    if key=='apple':
      t+=.13*C(b)+.05*S(6*a+b)+.045*S(9*a)+g*.022
      extra=np.stack([22+4*S(b),20*band(C(b*.5),.4),t*-9],2)+((g>2.12)*.25)[:,:,None]*[109,136,80]
    if key=='braid':
      t+=.16*S(5*b+3*a)-.21*band(C(2.5*b+1.5*a),.20)+.085*S(20*b+12*a)
    if key in ('cloth','thread','denim','crest'):
      t+=.03*S(50*a)+.03*S(60*b)+.036*S(5*a)+.015*g
    if key in ('crest','vine'):
      # Independent Skykeeper motif: two asymmetrical shoots around a split sunrise.
      X=x-.5;Y=y
      def organic(start,end,w):
        x0,y0=start;dx,dy=end[0]-x0,end[1]-y0;length=math.hypot(dx,dy)
        a=np.clip(((X-x0)*dx+(Y-y0)*dy)/length**2,0,1)
        d=abs((X-x0)*dy-(Y-y0)*dx)/length
        return (a>0)&(a<1)&(d<w*S(a*np.pi)**.69)
      mark=(abs(X-.045*S(8*Y))<.011)&(Y>.083)&(Y<.65)
      for j in range(4):
        for sign in (-1,1):
          y0=.08+.119*j+.043*(sign>0);x0=.045*math.sin(8*y0)
          q=sign*(.38-j*.042)
          mark|=organic((x0,y0),(q,.125+y0),.035)
          mark|=organic((x0*.55+q*.45,y0+.058),(q*.71,y0+.179),.022)
      mark|=(((X*.74)**2+(Y-.742)**2)<.084**2)&(abs(X)>.011)
      mark|=(abs(X)<.010)&(Y>.589)&(Y<.852)
      for sign in (-1,1):
        mark|=organic((sign*.103,.639),(sign*.25,.795),.028)
      mark|=(abs(Y-.039)<.009)|(abs(Y-.946)<.008)|(abs(Y-.976)<.013)
      col=np.array([224,178,62] if key=='crest' else [45,89,152])
      if key=='crest':mark|=(abs(abs(X)-.438)<.011)|(abs(abs(X)-.402)<.004)
      t+=.026*S(13*a+b*.8)
      extra=mark[:,:,None]*(col-c)[None,None,:]*t[:,:,None]
    if key in ('ivory','cobalt','vine','clay'):
      t+=.021*C(24*b+S(a))+.006*C(32*a+13*b)+.023*S(3*a+b)
    if key in ('reed','straw'):
      t+=.048*S(12*a+S(3*b))+.064*S(41*a)+.021*S(6*b+S(4*a))-.13*band(S(6*a+.18*S(b)),.12)
    if key=='grove':
      # A continuous ring of cobalt leaves under the slip.
      X=x;Y=y
      Y0=.50+.105*S(a)
      mark=abs(Y-Y0)<.023
      for i in range(6):
        x0=(i+.13)/6
        sign=1 if i%2 else -1
        y0=.50+.105*math.sin(math.tau*x0);dx=.121;dy=.093*sign-.03
        frac=(X-x0)/dx
        mark|=(frac>0)&(frac<1)&(abs(Y-(y0+dy*frac+sign*.112*frac))<.084*S(np.clip(frac,0,1)*np.pi)**.72)
      mark|=(abs(Y-.092)<.018)|(abs(Y-.889)<.016)|(Y<.036)|(Y>.965)
      col=np.array([35,72,135]);extra=mark[:,:,None]*(col-c)[None,None,:]*t[:,:,None]
      t+=.012*S(37*b+.53*S(a))
    img=np.clip(c*t[:,:,None]+extra,0,255).astype(np.uint8)
    Image.fromarray(img[::-1]).save(f'out/maps/{key}.png')
if __name__=='__main__':make()




