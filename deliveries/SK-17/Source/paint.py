"""SK-17 · Cloudwood C1 • deterministic, original pigment & cutout maps.
Run from pack with Python 3 + numpy, scipy, pillow. UV convention: top of PNG = v0.
"""
from pathlib import Path
import math, random
from math import sin,cos,pi,tau,sqrt
from PIL import Image, ImageDraw
import numpy as np
from scipy.ndimage import distance_transform_edt
maps=Path('Maps');maps.mkdir(exist_ok=True)
def rgb(c,f=1):
    return tuple(round(max(0,min(255,x*f))) for x in c)
def mix(a,b,t):
    return tuple(x*(1-t)+y*t for x,y in zip(a,b))
def save_alpha(img,file,w,h):
    im=np.array(img.resize((w,h),Image.Resampling.LANCZOS))
    # Expand edge pigment into transparent pixels for mip filtering.
    near=distance_transform_edt(im[:,:,3]<96,return_distances=False,return_indices=True)
    mask=im[:,:,3]<96
    im[mask,:3]=im[near[0],near[1]][mask,:3]
    Image.fromarray(im).save(maps/file)
class Painter:
    def __init__(self,w=1024,h=1024):
        self.im=Image.new('RGBA',(w,h))
        self.d=ImageDraw.Draw(self.im)
    def leaf(self,a,b,w,c,sway=.04,teeth=.03,lines=True,venation=0.3):
        u,v=b[0]-a[0],b[1]-a[1]
        L=math.hypot(u,v); nx,ny=-v/L,u/L
        def pt(t,s=0):
            p=max(0,sin(pi*t))**.75*(1.08-.16*t)*w
            off=s*p*(1+teeth*cos(t*tau*11))+sway*L*sin(pi*t)
            return (a[0]+t*u+nx*off,a[1]+t*v+ny*off)
        for i in range(24):
            t=i/24; t2=(i+1)/24
            val=.65+.46*t+.12*sin(pi*t)
            for j,m in ((1,.87),(-1,1.05)):
                self.d.polygon([pt(t),pt(t,j),pt(t2,j),pt(t2)],rgb(c,m*val))
            self.d.line([pt(t),pt(t2)],rgb(mix(c,(251,226,126),venation),val),max(1,round(.055*w)))
        if lines:
            for k in range(1,6):
                for j in [-1,1]:
                    t=k*.128
                    self.d.line([pt(t),pt(t+.075,j*.53),pt(t+.138,j*.89)],rgb(c,(1.12 if j<0 else .97)*(.78+.42*t)),max(1,round(.032*w)))
            self.d.line([pt(i/24,-.92) for i in range(7,24)],rgb(mix(c,(249,234,145),.26)),max(1,round(.027*w)))
def grass():
    # UV v=1 meets the soil, v=0 terminates at the tip.
    for role,half,colors in [
        ('culm',.41,[(74,75,28),(125,139,47),(199,159,62),(238,189,76),(248,185,69)]),
        ('blade',.42,[(65,69,29),(99,117,39),(139,146,48),(197,162,51),(238,190,66)])]:
        p=Painter(144,1024)
        for y in range(1024):
            h=(1023-y)/1023
            n=min(3,int(h*4));pig=mix(colors[n],colors[n+1],4*h-n)
            wid=(half-.14*h) if role=='culm' else half*(.67+.36*sin(pi*h)-.49*h**5)
            cx=70+1.3*sin(tau*h)
            for j in range(-18,19):
                x=j/18
                g=.98+.068*cos(30*x+cos(7*h))+.11*math.exp(-20*x*x)+.065*(x<0)-.18*abs(x)
                if role=='culm' and min(abs(h-.32),abs(h-.65))<.008:g*=.78
                p.d.line([(cx+144*wid*x,y),(cx+144*wid*(x+.061),y)],rgb(pig,g))
        save_alpha(p.im,'MAT-16_'+role+'.png',40,256)
    rng=random.Random(487)
    p=Painter(768,1728)
    # A grain head with fine projecting awns, staggered florets and a thick seed midrib.
    p.d.line([(387,1728),(369,1034),(385,421)],(218,141,42),55)
    for j in range(14):
        s=(1,-1)[j%2];t=j/14
        root=(382+rng.uniform(-20,20),1660-84*j)
        off=s*(132+rng.uniform(-19,24))*(1-.48*t)
        tip=(root[0]+off,root[1]-rng.uniform(254,342))
        p.d.line([tip,(tip[0]+.56*off,tip[1]-119),(tip[0]+off,tip[1]-202)],(251,184,62),10)
        p.leaf(root,tip,rng.uniform(62,83)*(1-.34*t),rng.choice([(255,198,71),(233,150,37),(249,172,43),(255,201,73)]),.045*s,0,False,.42)
        if j%3==1:p.leaf(root,(tip[0]+s*130,tip[1]+56),36,(234,148,39),.043*s,0,False,.49)
    p.leaf((384,549),(358,121),58,(255,206,82),.022,0,False)
    p.d.line([(361,181),(319,18)],(249,194,83),12)
    save_alpha(p.im,'MAT-16_ear.png',104,232)
if __name__=='__main__':grass()
def wood():
    # Seamless circumferential fissures, tapering as the root narrows.
    a,b=np.mgrid[0:768,0:384];u=b/384;v=a/768;A=tau*u;B=tau*v
    wave=u+.019*np.sin(B*2+A)+.017*np.sin(B-A*2)+.009*np.sin(3*B+5*A)
    grain=wave*13+.12*np.sin(3*B+.61*np.cos(7*A))+v
    dark=np.maximum(.0,np.cos(tau*grain))**18
    cut=dark*(.42+.58*np.cos(A*2-B*2.5)**2)
    curl=np.sin(tau*grain+1.36)
    ridge=np.cos(tau*wave*7)+.34*np.cos(tau*wave*4+2*B)+.23*np.cos(tau*grain*3+B)
    # Sharper raised bark ridges and split sections under the flare.
    vein=np.maximum(0,np.cos(8*tau*wave+np.sin(A*4+B)))**12
    pore=np.sin(88*tau*wave+3*B)**8
    tone=.89+.108*curl+.216*ridge-.38*cut+.066*np.sin(43*tau*wave+2*B)-vein*.12-pore*.06
    base=np.clip(tone[:,:,None]*np.array([158,113,76])+np.array([7,3,0]),8,255)
    # Lenticels and pared scars do not cross an island edge.
    rng=random.Random(403)
    im=Image.fromarray(base.astype('uint8'));d=ImageDraw.Draw(im)
    for i in range(156):
        x=rng.randrange(13,362);y=rng.randrange(15,747)
        z=rng.uniform(.45,1.22)
        c=tuple(np.clip(base[y,x]*z,3,250).astype('uint8'))
        d.line([(x-3,y+1),(x-1,y),(x+5,y+1)],c,width=2)
    for x,y,l in [(67,129,67),(144,264,39),(178,688,37),(287,559,59),(342,322,47),(45,420,31)]:
        for i in range(6):
            w=(6-i)*1.72
            def point(t):return x+math.sin(t*pi)*2.7+math.sin(t*tau)*1.25,y+l*t
            pts=[point(j/18) for j in range(19)]
            left=[(p-w*math.sin(j*pi/18)**.76,q) for j,(p,q) in enumerate(pts)]
            right=[(p+w*math.sin(j*pi/18)**.76,q) for j,(p,q) in enumerate(pts)]
            d.polygon(left+right[::-1],[(187,133,80),(97,61,41),(140,84,51),(87,57,42),(78,51,38),(49,39,30)][i])
    im.save(maps/'MAT-20_ridge.png')
    # Cross-sectional cork at old, healed branch breaks.
    y,x=np.mgrid[-1:1:160j,-1:1:160j]
    a=np.arctan2(y,x);r=np.sqrt((x+.06)**2+(y-.14)**2)
    veins=(r+.042*np.sin(3*a+1.7*r)+.012*np.cos(8*a))*6.3
    value=1-.16*np.cos(tau*veins)**10+.09*np.sin(6*a)-.21*r-.25*np.exp(-r*r*90)
    for u in (-2.6,-.52,.88,1.64):
        value-=.30*np.exp(-((a-u)*r*65)**2)*np.sqrt(np.clip((r-.33)*2,0,1))
    Image.fromarray(np.clip(value[:,:,None]*np.array([245,186,117]),0,255).astype('uint8')).save(maps/'MAT-20_cork.png')
if __name__=='__main__':wood()
