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

# A separate moving-leaf atlas. Regions at 512 px/m: face A+B, axial end cuts, shared trim rails.
for chan in ['BaseColor','Normal']:
    base=np.asarray(Image.open(P/f'MAT-05_{chan}.png'))
    atlas=np.concatenate((np.concatenate((base,np.roll(base,317,axis=1)),axis=1),
        np.concatenate((base,np.roll(base,317,axis=1)),axis=1)),axis=0)
    # Local end-grain ribbons in the unused band near the top of the map.
    yy,xx=np.mgrid[:170,:2048]
    ring=np.hypot((xx%98)-43.,yy*1.4-83)
    if chan=='BaseColor':
        grain=np.sin(.70*ring+np.cos(xx*.16))*.067+np.sin(ring*1.97)*.03
        atlas[:170]=np.clip(np.array((159,100,62))*(1.+grain[...,None]),0,255)
        # Tend understated edge highlights around the boards' reserved faces.
        for j in (0,1024):
            for i in range(9):
                pos=round((.089+.186*i)*512)+j
                atlas[795:2048,pos-3:pos+3]=np.minimum(255,1.12*atlas[795:2048,pos-3:pos+3]).astype(np.uint8)
    else:
        atlas[:170]=np.array((128,128,255))
    Image.fromarray(atlas).save(P/f'MAT-05_Leaf_{chan}.png',compress_level=6)
