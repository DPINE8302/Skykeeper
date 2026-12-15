"""Sunspire original seamless texture mill. Python 3, Pillow, numpy, scipy."""
from pathlib import Path
import json, numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
base=Path(__file__).resolve().parents[1]/'maps'
base.mkdir(exist_ok=True)
rng=np.random.default_rng(619)
spec={
'Brass':('MAT-04','ce973f',1,.66,.4),
'Burnish':('MAT-04','f4c373',1,.78,.4),
'Bowl':('MAT-04','ecd4a0',1,.82,.4),
'Bronze':('MAT-08','886136',1,.44,.5),
'Ashlar':('MAT-01','e3cfac',0,.31,1.5),
'Lapis':('MAT-03','244788',0,.68,.5),
}
def noise(sig):
 a=gaussian_filter(rng.standard_normal((n,n)),sig,mode='wrap')
 return (a-a.mean())/a.std()
for k,(id,h,m,s,tile) in spec.items():
 n=round(tile*512)
 cr=np.array(list(bytes.fromhex(h)),float)
 grains=noise((.36,4)) if m else noise(.8)
 cloud=noise(n/13)
 pock=noise(1.3); age=noise(n/22)
 spots=np.clip((cloud*.42+pock*.32+age*.45-1.03)*2,0,1)
 p=spec[k]
 f={'Brass':.83,'Burnish':.15,'Bronze':1,'Bowl':.04}.get(k,.24)
 patina=spots*f
 tint=1+(.025*cloud+.022*grains-.02*pock)*(.30 if k=='Bowl' else 1)
 col=tint[:,:,None]*cr
 if m: col+=(np.array([53,105,88])-col)*patina[:,:,None]*.84
 if k=='Ashlar':col*=1-.11*spots[:,:,None]
 if k=='Lapis':col+=np.clip((age+.12*grains-1.40)*2,0,1)[:,:,None]*[44,56,25]
 orm=np.stack([np.ones_like(age),1-s+patina*.155+(.032*pock+.032*grains+.027*cloud)*(.45 if k=='Bowl' else 1),m*(1-patina)],axis=2)
 for suf,a in (('BaseColor',col),('ORM',orm*255)):
  Image.fromarray(np.clip(a,0,255).astype('uint8')).save(base/(k+'_'+suf+'.png'))
(base/'recipes.json').write_text(json.dumps(spec,indent=1))
# Cut-glass colour study. The painterly reflected bands are an albedo treatment, not simulated ray tracing.
u,v=np.meshgrid(np.arange(512)/512,np.arange(512)/512)
def wave(a,b,q):return np.sin((a*u+b*v+q)*2*np.pi)
spectrum=np.array([[31,61,145],[82,117,210],[165,146,240],[128,206,248],[182,234,246],[241,249,248],[254,187,148],[129,150,235],[14,110,183]])
p=.45+.21*wave(1,-1,.13)+.16*wave(2,1,.1)+.064*wave(-2,3,.37)
stripe=np.abs(wave(2,-1,.09))<.15
p+=stripe*.08
a=np.stack([np.interp(p,np.linspace(.07,.88,len(spectrum)),spectrum[:,i]) for i in range(3)],2)
a+=22*(np.abs(wave(2,3,.11))<.07)[:,:,None]
Image.fromarray(np.clip(a,0,255).astype('uint8')).save(base/'Prism_BaseColor.png')
