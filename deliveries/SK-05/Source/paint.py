"""SK-05 · Lantern orchard • deterministic, original pigment & cutout maps.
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
def orchard():
    random.seed(515)
    T=Painter()
    p0=(512,530)
    for layer in range(3):
        n=(11,8,4)[layer]
        for j in range(n):
            angle=(j+random.uniform(-.12,.12))*tau/n+layer*1.41
            h=random.uniform(.81,1)*(445,355,220)[layer]
            def k(t,d=0):return (512+h*(t*cos(angle)-d*sin(angle)),527+h*(t*sin(angle)+d*cos(angle)))
            T.d.line([k(.02),k(.46),k(.8)],(107,87,32),width=9)
            col=random.choice([(104,145,27),(98,134,43),(171,177,36),(85,121,32),(132,161,36)])
            for i,(t,d) in enumerate([(.27,-.26),(.36,.24),(.55,-.21),(.6,.23),(.65,0)]):
                f=(.70+.114*i)*(.97+layer*.08)
                T.leaf(k(t),k(1 if i==4 else t+.262,d),.102*h,rgb(col,f),random.uniform(-.082,.088),.044)
    save_alpha(T.im,'MAT-17_canopy.png',320,320)
    # A smaller spray lets the outer silhouette break into recognisable apples leaves.
    T=Painter()
    rng=random.Random(391)
    T.d.line([(490,981),(511,615),(466,472),(549,170)],(131,105,52),20)
    for i,(x,y) in enumerate([(68,714),(950,629),(78,329),(869,232),(599,30)]):
        T.leaf((491,914-i*120),(x,y),120-i*8,[(142,158,49),(166,176,53),(150,172,62),(162,180,66),(189,186,69)][i],rng.uniform(-.12,.08))
    save_alpha(T.im,'MAT-17_spray.png',144,144)
def bark():
    rng=np.random.default_rng(748)
    y,x=np.mgrid[0:512,0:512]/512
    x=x*tau;y=y*tau
    # Periodic coordinates; forked seams vary with height and broaden along the flare.
    u=x+.075*np.sin(y+.5*np.cos(2*x))+.044*np.sin(3*y+4*x)+.024*np.cos(y*5-5*x)
    q=19*u+1.7*np.sin(6*u+y*2)+.6*np.sin(13*u+y*3)+.24*np.sin(80*u+2*y)
    groove=((1+np.sin(q))*.5)**7
    hair=((1+np.sin(64*u+np.sin(q)+3*np.sin(y*4+4*u)))*.5)**9
    facets=.067*np.sin(5*u-2*y)+.06*np.cos(11*u+y*3)+.1*np.cos(q)+.045*np.sin(55*u+3*y)
    val=1.06+facets-.33*groove-.15*hair+rng.normal(0,.018,u.shape)
    col=np.array([103.,78.,52.])[None,None,:]*val[:,:,None]+np.array([7,-2,-1])
    flecks=(np.sin(10*u+y*4)+np.sin(9*u-y*7)+np.cos(13*u+y*13)+np.sin(27*u-y*19)>2.2)
    col[flecks,:]=.69*col[flecks,:]+np.array([48,44,18])
    Image.fromarray(np.uint8(np.clip(col,0,255))).save(maps/'MAT-20_bark.png')
def apple():
    rng=np.random.default_rng(117)
    y,x=np.mgrid[0:128,0:256]/np.array([128,256])[:,None,None]
    a=x*tau
    bands=np.sin(16*a+1.2*np.cos(8*y+3*a))+np.cos(29*a+y*2)+.48*np.cos(64*a+6*y)
    t=1-y
    mask=np.clip(np.sin(a+1.2)+.125*bands,0,1)
    col=np.stack((155+69*t+9*bands,29+25*t+47*mask*t+3*bands,28+11*t+4*bands),axis=2)
    col=col*(.66+.34*np.minimum(1,np.sin(pi*y)*4))[:,:,None]
    speck=rng.random(x.shape)>.984;col[speck,:]=col[speck,:]*.67+[78,62,28]
    Image.fromarray(np.uint8(np.clip(col,0,255))).save(maps/'MAT-37_wax.png')
if __name__=='__main__':
    orchard();bark();apple()

def farfruit():
    # Downsampled fruit impostor, bright shoulder and wax glint, only for LODs 1–2.
    y,x=np.mgrid[-1:1:64j,-1:1:64j];r=np.hypot(x*(1+.095*y),y*1.12)
    a=((r<.87)&(y>-.81+.14*np.exp(-x*x*18)))
    light=np.exp(-((x+.38)**2+(y+.34)**2)/.22)
    dot=np.exp(-((x+.37)**2+(y+.36)**2)/.012)
    col=np.stack([163+67*light-32*y+96*dot,32+49*light+127*dot,28+23*light+85*dot,a*255],axis=2)
    canvas=Image.new('RGBA',(64,128))
    canvas.paste(Image.fromarray(np.uint8(np.clip(col,0,255))),(0,64))
    d=ImageDraw.Draw(canvas)
    d.line([(32,76),(35,48),(44,14),(46,1)],(91,68,40),4)
    d.ellipse((4,23,36,40),(112,142,32)); d.ellipse((34,14,63,27),(95,128,39))
    save_alpha(canvas,'MAT-37_far.png',64,128)
if __name__=='__main__':farfruit()

def fern_atlas():
    # Bent fern pinnae: the same tapered form for individual near blades and
    # reduced curved rachis atlas. The second blade is offset along the stem.
    T=Painter(512,1024)
    T.leaf((256,1018),(252,7),219,(139,172,55),.019,.078,True,.48)
    save_alpha(T.im,'MAT-17_pinna.png',80,160)
    T=Painter(768,2048)
    T.d.line([(384,2047),(384,42)],(124,163,44),width=38)
    for i in range(13):
        t=i/13;dx=(.56+.42*sin(pi*t)**.58)*(1-.41*t)
        for j in (-1,1):
            y=2048-2048*(.14+.774*t+(.014 if j==1 else 0))
            T.leaf((384,y),(384+j*dx*385,y-146+25*t),62-20*t,rgb((145,173,49),.7+.30*t),.068*j,.06)
    T.leaf((384,254),(384,8),45,(167,184,66),.03,.048)
    save_alpha(T.im,'MAT-17_frond.png',112,256)
    stem=np.array([[[54+int(22*sin(pi*x/32)),79+int(22*sin(pi*x/32)),29+int(12*sin(pi*x/32))] for x in range(32)] for _ in range(128)],dtype=np.uint8)
    Image.fromarray(stem).save(maps/'MAT-17_stem.png')
if __name__=='__main__':fern_atlas()
def flora_atlas():
    # Petal swatches: gradient from deep throat to near porcelain, with veins
    # radiating to the rim. Reuse a 2x2 atlas for three types and their heart.
    rng=random.Random(734);T=Painter(1024,1024)
    palette=[((85,32,120),(220,188,252)),((247,156,29),(254,225,62)),((233,195,92),(255,252,232))]
    for i,(base,tip) in enumerate(palette):
        x=512*(i%2);y=512*(i//2)
        for k in range(492):
            t=k/492
            f=(.09+.91*t**1.1) if i==0 else (.61+.39*t**.7)
            c=mix(base,tip,f)
            w=(sin(pi*t**1.8)**.36)*213*(.72+t*.36)
            for side in (-1,1):
                T.d.line([(x+256,y+504-k),(x+256+side*w,y+504-k)],rgb(c,1 if side==1 else .96))
                for p in [.18,.57,.81]:
                    start=x+256+int(side*w*p*(.91+.061*cos(.1*k)))
                    T.d.line([(start,y+504-k),(start+2,y+504-k)],rgb(c,1.07 if p==.81 else .89))
        for _ in range(19):
            a=rng.uniform(-1,1);b=rng.uniform(.14,.58)
            x0=x+256+95*a*b;y0=y+504-b*410
            T.d.line([(x0,y0),(x0+7*a,y0-14)],rgb(base,.95),3)
    T.d.ellipse((528,528,1008,1008),(173,85,9))
    for i in range(187):
        a=2.39996*i;r=15.8*sqrt(i);x=768+r*cos(a);y=768+r*sin(a)
        T.d.ellipse((x-13,y-14,x+13,y+14),fill=rng.choice([(246,180,25),(241,160,17),(231,126,9)]))
        T.d.ellipse((x-10,y-12,x+7,y+6),fill=(255,221,59))
    save_alpha(T.im,'MAT-18_silk.png',160,160)
    # LOD flowers: compact head + matching accent species on quarter tiles.
    T=Painter(1024,1024)
    for i in range(3):
        x=256+512*(i%2);y=256+512*(i//2)
        count=(5,8,10)[i]
        for k in range(count):
            a=k*tau/count;dx,dy=cos(a),sin(a)
            col=palette[i][1]
            for j in range(10):
                t=j/9; p=.9-.37*t
                T.d.ellipse((x+(30+138*t)*dx-(45+25*t)*([1.48,1,.87][i]),y+(30+138*t)*dy-(45+25*t)*([1.48,1,.87][i]),x+(30+138*t)*dx+(45+25*t)*([1.48,1,.87][i]),y+(30+138*t)*dy+(45+25*t)*([1.48,1,.87][i])),rgb(mix(palette[i][0],col,t*.65+.35)))
        T.d.ellipse((x-56,y-56,x+56,y+56),(255,192,32))
        T.d.ellipse((x-38,y-41,x+30,y+26),(255,235,94))
    save_alpha(T.im,'MAT-18_violet.png',160,160)
    rng=random.Random(45);T=Painter()
    for i in range(31):
        x0=rng.uniform(398,629);x1=rng.uniform(90,946);y1=rng.uniform(51,488)
        T.leaf((x0,1012),(x1,y1),rng.uniform(10,26),rng.choice([(108,138,49),(154,167,54),(123,153,42),(182,182,74)]),rng.uniform(-.12,.16),.014,False)
    save_alpha(T.im,'MAT-17_lance.png',160,160)
if __name__=='__main__':flora_atlas()

