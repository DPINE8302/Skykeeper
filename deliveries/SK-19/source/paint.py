"""Print SHP-05's 512 px/m canvas to its own coordinate chart; all pigments and marks original."""
import math, os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
os.chdir(Path(__file__).resolve().parents[1])
W,H=3072,4096
rng=np.random.default_rng(5019)
cloth=Image.new('RGB',(W,H))
for j in range(0,H,96):
    p=np.arange(W,dtype='f')[None,:];q=np.arange(j,min(j+96,H),dtype='f')[:,None]
    x=(p+.5)/512-1.18;y=10-(q+.5)/512
    a=x-1.945;b=y-5.695
    ang=np.arctan2(b,a)
    # Ochre split sun screened through a woven cotton duck.
    radius=np.hypot(a,b);d=radius+.002*np.sin(92*ang)+.0015*np.sin(155*ang)
    pigment=(d<1.164)&(abs(a)>.063)
    stripe=(d>1.174)&(d<1.192)&(abs(a)>.063)
    lit=1+.009*np.sin(p*1.76)+.009*np.sin(q*1.49)+.012*np.sin(1.65*(p+q))
    lit+=.014*rng.normal(size=lit.shape)+.007*np.sin(x*46+np.sin(y*2))+.005*np.sin(18*y)
    lit+=.015*np.sin(3*x+np.sin(4*y))+.015*np.sin(5*y-2*x)
    base=np.array([243,223,176])[None,None,:]
    ink=np.where((a>0)[:,:,None],[249,168,34],[230,139,23])
    rad=(np.cos(ang*24)*.02+1+.011*np.sin(17*radius)-.055*d)
    rgb=np.where(pigment[:,:,None],ink*rad[:,:,None],base)
    rgb=np.where(stripe[:,:,None],[205,130,48],rgb)
    # Five vertical seam darts, three horizontal reinforcement courses, two needle lines on each.
    for gap,along in [(abs((x+.05+.12*(y-6)+.517)%1.034-.517),y),(abs((y-.15*x+.48)%1.61-.805),x)]:
        lit*=np.where(gap<.022,.944,1)
        lit*=np.where(gap<.004,.924,1)
        lit*=np.where((gap>.011)&(gap<.015)&((along%.024)<.015),.845,1)
        lit*=np.where((gap>.022)&(gap<.029),1.04,1)
    lit*=1-.028*np.exp(-((x-2.72)**2+.24*(y-3.65)**2)*3)
    cloth.paste(Image.fromarray(np.uint8(np.clip(rgb*lit[:,:,None],0,255))),(0,j))
cloth.save('maps/sailprint.jpg',quality=94,subsampling=0)

