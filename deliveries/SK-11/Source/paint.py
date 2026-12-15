"""SK-11 · Cloudwood C1 • deterministic, original pigment & cutout maps.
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
def briar():
    # Single asymmetrical, dark-glazed, toothed leaflet.
    p=Painter(768,1024);p.d.line([(364,1024),(381,898)],(138,129,61),29)
    p.leaf((379,963),(376,37),322,(124,172,72),.026,.095,True,.39)
    save_alpha(p.im,'MAT-17_leaf.png',96,128)
    rng=random.Random(1131)
    def compound(p,pt,shade):
        mid=(111,116,54)
        p.d.line([pt(0,0),pt(0,.26),pt(.01,.49)],rgb(mid,shade),width=13)
        for x,y,off,t,w,f in [(-.03,.17,-.49,.44,.127,.78),(.03,.19,.492,.407,.136,.93),(-.018,.32,-.392,.714,.135,.97),(.008,.35,.38,.753,.131,.91),(.01,.397,.056,.97,.188,1.07)]:
            p.leaf(pt(x,y),pt(off,t),w*math.dist(pt(0,0),pt(0,1)),rgb((121,171,74),shade*f),rng.uniform(-.05,.046),.08,True,.39)
    p=Painter()
    compound(p,lambda x,y:(512+x*945,1024-y*1020),1.02)
    save_alpha(p.im,'MAT-17_trio.png',160,160)
    p=Painter()
    for a,d,L,shade in [(-.85,.19,492,.83),(.81,.19,510,.79),(-.18,.44,540,.95),(.12,.61,587,.93),(-.71,.33,582,.8),(.85,.32,514,.86),(-.51,.63,531,1.05),(.62,.63,508,.98),(.01,.86,498,1.03)]:
        compound(p,lambda x,y:(519+L*(x*cos(a)+y*sin(a)),1018-543*d+L*(x*sin(a)-y*cos(a))),shade)
    p.d.line([(501,1024),(515,930),(519,600)],(137,104,51),width=20)
    save_alpha(p.im,'MAT-17_panicle.png',256,256)
    # Cupped snow-white flowers like the path edge in 03-Cloudwood-Player.
    p=Painter();d=p.d
    def dot(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),c)
    for i in range(5):
        a=i*tau/5-.406;L=rng.uniform(443,482)
        def pt(t,s=0):
            x=L*t;y=(sin(pi*t)**.54*(.65+.64*t))*155*s
            return 512+x*cos(a)-y*sin(a),512+x*sin(a)+y*cos(a)
        for k in range(44):
            t,u=k/44,(k+1)/44
            for j in [-1,1]:
                d.polygon([pt(t),pt(t,j),pt(u,j),pt(u)],rgb(mix((218,146,119),(255,250,233),min(1,t*1.6)),.96 if j>0 else 1.03))
        for m in (-.75,-.33,.46):d.line([pt(t/20,m) for t in range(4,15)],(255,245,212),width=5)
    dot(512,512,117,(227,150,48))
    for i in range(27):
        r=math.sqrt((i+1)/27)*120;a=2.3999*i
        x=512+cos(a)*r;y=512+sin(a)*r
        dot(x,y,18,(255,207,67));dot(x-5,y-6,9,(255,247,145))
    save_alpha(p.im,'MAT-17_bloom.png',96,96)
    p=Painter();d=p.d
    for i in (-1,1):
        p.leaf((512,280),(512+i*356,142),103,(133,163,65),.034)
    d.line([(512,0),(518,147),(503,282)],(127,96,52),38)
    for j in range(5):
        n=(3,4,4,3,2)[j]
        for i in range(n):
            u,v=504+(i-(n-1)*.5)*154+rng.uniform(-14,14),264+j*151+rng.uniform(-16,16)
            c=random.choice([(62,42,73),(54,47,74),(61,39,77),(66,33,68),(85,37,72)])
            for k in range(24):
                t=k/24; dot(u-32*t,v-44*t,114-87*t,rgb(mix(c,(157,147,200),t**2*.78),.46+.64*min(1,t*3)))
            dot(u-41,v-50,13,(220,206,237))
    save_alpha(p.im,'MAT-17_berry.png',96,96)
    y,x=np.mgrid[0:128,0:96];x=x*tau/96;y=y*tau/128
    a=.92+.1*np.cos(x*5+.12*np.sin(y))+.16*np.sin(x*8+np.sin(3*y))**12+.04*np.sin(x*17+np.sin(y*3))
    Image.fromarray((a[:,:,None]*[166,105,69]).astype('uint8')).save(maps/'MAT-17_cane.png')
if __name__=='__main__':briar()
