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
    if n not in ['MAT-03','MAT-04','MAT-07','MAT-08']:return
    arr=np.clip((np.array(b)*colour[...,None]),0,255).round().astype('u1')
    dx=(np.roll(hh,1,1)-np.roll(hh,-1,1))*strength
    dy=(np.roll(hh,-1,0)-np.roll(hh,1,0))*strength
    N=np.stack((dx,dy,np.ones_like(dy)),-1);N/=np.linalg.norm(N,axis=2)[...,None]
    Image.fromarray(arr).save(P/f'{n}_BaseColor.png',compress_level=7)
    Image.fromarray(np.rint((N+1)*127.5).astype('u1')).save(P/f'{n}_Normal.png',compress_level=7)
for n,s in [('MAT-01',768),('MAT-05',1024),('MAT-03',256),('MAT-04',205),('MAT-08',256)]:
    y,x=np.mgrid[:s,:s]/s
    if n=='MAT-01':
        bedding=field(5,9)+field(8,27,.45)+field(18,42,.24)+field(90,130,.10)
        stone=field(8,9)+field(15,19,.44)+field(40,47,.32)+field(80,80,.18)+field(196,196,.10)
        fossil=np.clip((field(70,70)+field(148,148,.6)+.38*bedding-1.35)*2.6,0,1)
        pore=np.clip((field(260,260)+field(97,128,.52)-2.0)*2.5,0,1)
        sem=1+.042*bedding+.037*stone-.13*fossil-.19*pore+.014*field(319,377)
        save(n,(227,207,172),sem,stone+.34*bedding-.45*fossil-.9*pore,.112)
    elif n=='MAT-05':
        k=field(4,3,.007)+field(13,7,.002)+field(60,10,.0008)
        stains=field(10,5)
        knots=np.zeros_like(x)
        for i,j,r in [(.12,.29,.036),(.424,.71,.032),(.832,.18,.02),(.76,.94,.03),(.59,.22,.019),(.078,.55,.014)]:
            U=(x-i+.5)%1-.5;V=(y-j+.5)%1-.5;d=np.hypot(U,V*.47)/r
            k-=np.sign(U)*np.exp(-d*d)*.23*r
            knots+=np.exp(-d*d*10)+.25*np.exp(-d*d)*np.cos(d*32)
        line=(x+k)*51
        ripple=(1-np.cos(2*np.pi*line))**5/32
        fine=field(190,9)+field(340,32,.48)
        fibres=np.clip(field(460,44)-.9,0,2)
        colour=1+.065*stains-.13*ripple+.028*fine-.28*knots-.08*fibres+.036*np.cos(2*np.pi*(x+k)*122)+field(318,289,.011)
        save(n,(149,89,53),colour,.22*fine-.30*ripple-.25*fibres-.8*knots,.20)
    else:
        metal=n!='MAT-03'
        p=field(5,5)+field(19,19,.45)+field(68,74,.24)
        hair=field(170,5) if metal else field(144,137)
        save(n,{'MAT-03':(36,71,136),'MAT-04':(206,151,63),'MAT-08':(136,97,54)}[n],1.+.038*p+.025*hair,p+.6*hair,.055)

# Riftsawn granary pine. Fewer knots than fruitwood, tuft near each shoulder.
n='MAT-07';s=768;y,x=np.mgrid[:s,:s]/s
k=field(4,3,.006)+field(8,7,.002)+field(45,10,.00055)
stain=field(6,9);knots=np.zeros_like(k)
for i,j,r in [(.186,.31,.026),(.68,.712,.039)]:
    U=(x-i+.5)%1-.5;V=(y-j+.5)%1-.5;d=np.hypot(U,V*.49)/r
    k-=np.sign(U)*np.exp(-d*d*.96)*.23*r
    knots+=np.exp(-d*d*2.4)+.17*np.exp(-d*d)*np.sin(19*d)
line=(x+k)*38+field(18,3,.13)
ring=((1+np.cos(2*np.pi*line))*.5)**7
fine=field(240,12)+field(350,61,.48)
fibres=np.clip(field(340,32,.89)-1.15,0,2)
colour=1+.056*stain-.168*ring+.046*fine-.45*knots-.069*fibres+.039*np.sin(2*np.pi*(x+k)*76)+field(251,265,.014)
save(n,(189,140,87),colour,.18*fine-.42*ring-.31*fibres-.78*knots,.15)

