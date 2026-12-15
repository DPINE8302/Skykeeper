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
for n,s in [('MAT-02',1024),('MAT-05',1024),('MAT-05_End',256),('MAT-04',205),('MAT-08',256),('MAT-03',256)]:
    y,x=np.mgrid[:s,:s]/s
    if n=='MAT-02':
        # Strata run parallel to U. A dark recess is baked into the carved lower face.
        beds=field(6,59)+.7*field(12,137)+.33*field(39,226)
        weather=field(7,8)+.5*field(14,31)+.4*field(51,71)
        grit=field(354,470)
        pores=np.clip((field(97,143)+grit*.3)-1.58,0,1)
        limestone=.986+.032*beds+.034*weather+.025*grit-.163*pores
        save(n,(194,161,115),limestone,beds*.46+grit*.32-.84*pores,.128)
    elif n=='MAT-05':
        pull=field(5,5,.0053)+field(21,8,.00094)
        knot=np.zeros_like(x)
        for a,b,r in [(.15,.29,.026),(.25,.69,.04),(.82,.72,.037),(.63,.23,.045),(.47,.52,.016)]:
            U=(x-a+.5)%1-.5;V=(y-b+.5)%1-.5;d=np.hypot(U,V*.59)/r
            pull-=np.sign(U)*np.exp(-d*d)*.26*r
            knot+=np.exp(-d*d*8)+.26*np.exp(-d*d)*np.cos(d*26)
        thread=(x+pull)*2*np.pi
        wave=(1-np.cos(thread*52))**6/64
        fibre=field(203,19)+field(432,42,.35)
        crack=np.clip(field(455,41)-.997,0,1.4)
        colour=1+.067*field(12,4)-.166*wave+.033*fibre-.37*knot-.12*crack+.037*np.sin(thread*122)
        save(n,(146,86,51),colour,.17*fibre-.27*wave-.21*crack-.68*knot,.177)
    elif n=='MAT-05_End':
        dist=np.hypot(x-.5,(y-.5)*1.08)+field(8,9,.003)
        line=np.cos(2*np.pi*dist*20)
        dots=field(121,124)
        save(n,(138,82,45),.96+.076*line+.065*dots,.24*line+.15*dots,.108)
    else:
        metal=n!='MAT-03'
        p=field(5,5)+field(19,19,.45)+field(68,74,.24)
        hair=field(170,5) if metal else field(144,137)
        save(n,{'MAT-03':(36,71,136),'MAT-04':(206,151,63),'MAT-08':(136,97,54)}[n],1.+.038*p+.025*hair,p+.6*hair,.055)


