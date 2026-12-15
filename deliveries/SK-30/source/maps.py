"""Moonreach original seamless texture mill. Python 3, Pillow, numpy, scipy."""
from pathlib import Path
import json, numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
base=Path(__file__).resolve().parents[1]/'maps'
base.mkdir(exist_ok=True)
rng=np.random.default_rng(2743)
spec={
'Brass':('MAT-04','ce973f',1,.66,.4),
'Burnish':('MAT-04','f4c373',1,.78,.4),
'Light':('MAT-42','ffcc76',0,.8,1.),
'Ember':('MAT-06','b75837',0,.29,1.),
'Tide':('MAT-11','146665',0,.55,1.),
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
 f={'Brass':.57,'Burnish':.08,'Bronze':1,'Light':.04}.get(k,.24)
 patina=spots*f
 tint=1+(.025*cloud+.022*grains-.02*pock)*(.30 if k=='Light' else 1)
 col=tint[:,:,None]*cr
 if m: col+=(np.array([53,105,88])-col)*patina[:,:,None]*.84
 if k=='Ashlar':col*=1-.11*spots[:,:,None]
 if k=='Lapis':col+=np.clip((age+.12*grains-1.40)*2,0,1)[:,:,None]*[44,56,25]
 if k=='Light':col+=(np.clip((cloud+.31*age)*.57+.25,0,1))[:,:,None]*[0,21,37]
 if k=='Tide':col+=np.clip((cloud+.37*age+.07*pock-.68)*12,0,1)[:,:,None]*[47,66,21]
 if k=='Ember':col+=np.clip((cloud-.6)*3,0,1)[:,:,None]*[16,19,18]
 orm=np.stack([np.ones_like(age),1-s+patina*.155+(.032*pock+.032*grains+.027*cloud)*(.45 if k=='Light' else 1),m*(1-patina)],axis=2)
 for suf,a in (('BaseColor',col),('ORM',orm*255)):
  Image.fromarray(np.clip(a,0,255).astype('uint8')).save(base/(k+'_'+suf+'.png'))
(base/'recipes.json').write_text(json.dumps(spec,indent=1))
