"""Standing timber. Original seamless bark tiles, growth rings and scales."""
from math import pi,sin,cos
from pathlib import Path
import numpy as np,random
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter, distance_transform_edt
def tile(name,old):
    n=512;h=1024;y,x=np.mgrid[:h,:n]/np.array([h,n])[:,None,None]
    rnd=np.random.default_rng(1204 if old else 304)
    u=x+.012*np.sin(2*pi*(2*y+2*x))+.003*np.sin(2*pi*(6*y+5*x))+.025*np.sin(2*pi*(y-x))
    for a,b in ((.29,.24),(.71,.6),(.39,.92)):
        d=np.sqrt(((x-a)/.036)**2+((y-b)/.058)**2)
        u+=np.exp(-d*d*.7)*(x-a)*.86
    c=np.array([181,147,113] if old else [153,102,61])
    z=.81+.09*np.cos(2*pi*(u*9+y))+.052*np.cos(2*pi*(21*u+2*y))+.036*np.sin(2*pi*(33*u+3*y))+.026*np.cos(2*pi*(64*u+2*y))
    for k in range(69):
        a=(k+rnd.uniform(-.26,.26))/69;b=rnd.random()
        half=rnd.uniform(.042,.43);twist=rnd.uniform(-.022,.022)
        dy=(y-b+.5)%1-.5;decay=np.maximum(.0,1-(dy/half)**2)
        w=(.0021 if k%4 else .0058)*(decay**.62)+1e-5
        q=(u-a-twist*np.sin(2*pi*dy*2)*decay+.5)%1-.5
        z-=np.exp(-(q/w)**2)*.37*decay**.24
        z+=np.exp(-((q/w-1.55)*1.48)**2)*.17*decay**.38
    for a,b in ((.29,.24),(.71,.6),(.39,.92)):
        d=np.sqrt(((x-a-.005*np.sin(2*pi*12*y))/.023)**2+((y-b)/.039)**2)
        z+=((np.sin(d*12)*.17)-.15)*np.exp(-d*d*.4)-.44*np.exp(-d*d*8)
    z+=rnd.normal(0,.012,(h,n))
    arr=z[:,:,None]*c
    if old:
        edge=np.cos(2*pi*(u*9+2*y))>.76
        arr[edge]=arr[edge]*[.92,.94,.98]+[17,20,22]
    Image.fromarray(np.clip(arr,8,250).astype('uint8')).save('Maps/MAT-20_'+name+'.png')
def heart():
    y,x=np.mgrid[-1:1:256j,-1:1:256j];a=np.arctan2(y,x)
    r=np.sqrt((x+.06)**2+(y-.05)**2)*(1+.028*np.sin(4*a)+.028*np.cos(7*a))
    z=.94+.045*np.cos(104*r)-.235*np.maximum(0,np.cos(83*r))**7-.28*np.exp(-12*r)
    for k in range(6):
        gap=np.abs(((a-k*2*pi/6-.03*np.sin(28*r)+pi)%(2*pi))-pi)
        z-=np.maximum(0,1-gap/.023)*.52*np.clip((r-.25-(k%3)*.15)*5,0,1)
    Image.fromarray(np.clip(z[:,:,None]*[232,178,103],0,255).astype('uint8')).save('Maps/MAT-20_heart.png')
def feather():
    r=random.Random(239)
    # Compact scale leaves, upturned overlapping strokes with blue-green shadows.
    w,h=512,768
    im=Image.new('RGB',(w,h),(47,95,64));d=ImageDraw.Draw(im)
    for j in range(-3,48):
        for i in range(14):
            x=(i+(j%2)*.51+r.uniform(-.31,.31))*w/14;y=j*h/42+r.uniform(-5,5)
            length=r.uniform(42,69);width=r.uniform(13,25);lean=r.uniform(-13,13)
            c=np.array(r.choice([(138,170,49),(106,142,43),(170,189,57),(91,132,62),(139,165,60),(125,154,50)]))
            for X in [x-512,x,x+512]:
                def ink(v):return tuple(np.clip(c*v,0,255).astype(int))
                d.polygon([(X,y+6),(X-width,y-length*.24),(X-width*.6+lean,y-length*.64),(X+lean,y-length),(X+lean+width*.6,y-length*.57),(X+width,y-length*.17)],ink(.8))
                d.polygon([(X,y),(X-width*.8,y-length*.31),(X+lean,y-length),(X+lean*.48,y-length*.44)],ink(1.05))
                d.line([(X-width*.76,y-length*.37),(X+lean,y-length)],ink(1.22),2)
    im.save('Maps/MAT-17_leaf.png')
    w,h=216,568;im=Image.new('RGBA',(w*3,h*3));d=ImageDraw.Draw(im)
    def lobe(at,tip,width,b):
        u=np.array(tip)-at;v=np.array([-u[1],u[0]])/np.linalg.norm(u)
        pts=[tuple(3*(at+u*t+v*s*width)) for s,t in ((0,0),(-.86,.18),(-1,.51),(-.51,.82),(0,1),(.72,.69),(1,.38),(.62,.1))]
        c=np.array((168,196,56))*b
        d.polygon(pts,tuple(np.minimum(255,c*.79).astype(int))+(255,))
        d.polygon([pts[i] for i in (0,1,2,4)],tuple(np.minimum(255,c).astype(int))+(255,))
        d.line([pts[2],pts[4]],tuple(np.minimum(255,c*1.26).astype(int))+(255,),width=4)
    for j in range(14,-1,-1):
        t=j/15;at=np.array([109+4*sin(j*1.1),554-437*t])
        for sign in (-1,1):
            reach=(55+24*sin(pi*t))*(1-t**4)*r.uniform(.81,1.11)
            end=at+np.array([sign*reach,-r.uniform(79,142)])
            lobe(at,end,13,.58+.34*t)
            for k in range(7,-1,-1):
                q=at+(end-at)*k/8;dx=(1 if k%2 else -.23)*sign*r.uniform(6,19)
                lobe(q,q+[dx,-r.uniform(22,55)],r.uniform(4.4,10),(.69+.45*t)*r.uniform(.81,1))
        lobe(at,at+np.array([2,-90]),14,.72+.51*t)
    im=im.resize((w,h),Image.Resampling.LANCZOS);a=np.array(im);mask=a[:,:,3]<110;iy,ix=distance_transform_edt(mask,return_distances=False,return_indices=True);a[:,:,:3]=a[iy,ix,:3]
    Image.fromarray(a).save('Maps/MAT-17_spray.png')
if __name__=='__main__':
    tile('trunk',0);tile('worn',1);heart();feather()
