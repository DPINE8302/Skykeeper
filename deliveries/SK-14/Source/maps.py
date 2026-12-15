"""Original tileable Albedo and tangent normals. Python 3.12, numpy, scipy, Pillow."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
P=Path(__file__).resolve().parents[1]/'Maps';P.mkdir(exist_ok=True)
np.random.seed(172)
def field(i,j,amp=1):
    a=np.random.standard_normal((j,i))
    return amp*map_coordinates(a,[y*j,x*i],order=3,mode='grid-wrap')
def save(n,b,colour,hh,strength):
    arr=np.clip((np.array(b)*colour[...,None]),0,255).round().astype('u1')
    dx=(np.roll(hh,1,1)-np.roll(hh,-1,1))*strength
    dy=(np.roll(hh,-1,0)-np.roll(hh,1,0))*strength
    N=np.stack((dx,dy,np.ones_like(dy)),-1);N/=np.linalg.norm(N,axis=2)[...,None]
    Image.fromarray(arr).save(P/f'{n}_BaseColor.png',compress_level=7)
    Image.fromarray(np.rint((N+1)*127.5).astype('u1')).save(P/f'{n}_Normal.png',compress_level=7)
for n,s in [('MAT-01',768),('MAT-03',256),('MAT-04',205),('MAT-06',512),('MAT-32',1024)]:
    y,x=np.mgrid[:s,:s]/s
    if n=='MAT-01':
        bedding=field(5,9)+field(8,27,.45)+field(18,42,.24)+field(90,130,.10)
        stone=field(8,9)+field(15,19,.44)+field(40,47,.32)+field(80,80,.18)+field(196,196,.10)
        fossil=np.clip((field(70,70)+field(148,148,.6)+.38*bedding-1.35)*2.6,0,1)
        pore=np.clip((field(260,260)+field(97,128,.52)-2.0)*2.5,0,1)
        sem=1+.042*bedding+.037*stone-.13*fossil-.19*pore+.014*field(319,377)
        save(n,(227,207,172),sem,stone+.34*bedding-.45*fossil-.9*pore,.112)
    elif n=='MAT-06':
        # Wheel-thrown lime specks and firing clouds in a vermilion slip.
        cache=field(6,5)+field(13,17,.5)
        coarse=field(58,72)+field(27,126,.34)
        sand=field(249,247)
        calcite=np.clip(coarse+.5*sand-2.11,0,1.)
        clay=np.clip(.993+.045*cache+.027*coarse+.023*sand+.22*calcite,.68,1.34)
        save(n,(183,88,55),clay,.14*cache+.67*coarse+.5*sand-.34*calcite,.139)
    elif n=='MAT-32':
        chalk=field(9,10)+field(21,14,.62)
        cut=field(159,136)+field(324,280,.5)
        sand=field(520,480)
        pores=np.clip((-cut+.18*sand)-1.92,0,1.)
        save(n,(242,226,189),.971+.029*chalk+.017*cut+.009*sand-.107*pores,cut*.49+sand*.27-pores*1.8,.107)
    else:
        metal=n!='MAT-03'
        p=field(5,5)+field(19,19,.45)+field(68,74,.24)
        hair=field(170,5) if metal else field(144,137)
        save(n,{'MAT-03':(36,71,136),'MAT-04':(206,151,63),'MAT-08':(136,97,54)}[n],1.+.038*p+.025*hair,p+.6*hair,.055)


