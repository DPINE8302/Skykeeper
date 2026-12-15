"""Original riparian pigment and spray studies, re-creatable without source photos."""
from pathlib import Path
from math import *
import random,numpy as np
from scipy.ndimage import distance_transform_edt,gaussian_filter
from PIL import Image,ImageDraw
def rgb(name,a):
    Image.fromarray(np.clip(a,3,255).astype('uint8')).save('Maps/'+name+'.png')
def alpha(name,a):
    ix=a[:,:,3]>109
    y,x=distance_transform_edt(~ix,return_distances=False,return_indices=True)
    a[:,:,:3]=a[y,x,:3]
    rgb(name,a)
def reeds():
    r=np.random.default_rng(59407)
    y,x=np.mgrid[:448,:64]/np.array([448,64])[:,None,None]
    f=.88+.035*np.cos(2*pi*x*9)+.044*np.sin(2*pi*x*2)+.09*np.exp(-((x-.47)*33)**2)+.12*(x<.48)
    blade=f[:,:,None]*((1-y[:,:,None]**1.46)*[185,188,56]+y[:,:,None]**1.46*[61,91,47])
    w=.49*np.minimum(1.,(.058+y*2.4)**.65)*(.96+.025*np.cos(3*pi*y))
    mask=np.clip(64*(w-np.abs(x-.505)),0,1)
    alpha('MAT-17_flag',np.dstack([blade,mask*255]))
    stem=((1-y[:,:,None])*[202,176,55]+y[:,:,None]*[66,92,42])*(.91+.046*np.sin(2*pi*x*9))[:,:,None]
    rgb('MAT-17_stem',stem)
    y,x=np.mgrid[:192,:128]/np.array([192,128])[:,None,None]
    vel=.98+.17*r.normal(0,.55,x.shape)+.076*np.cos(48*pi*y)+.14*np.sin(12*pi*x+4*pi*y)-.23*y
    seed=vel[:,:,None]*[184,89,30]+np.maximum(0,.20-y[:,:,None])*[251,267,149]
    rgb('MAT-17_seed',seed)
    y,x=np.mgrid[:128,:96]/np.array([128,96])[:,None,None]
    u=x-.5;mask=np.clip(130*(.472*np.maximum(0,np.sin(pi*(.998*y+.001)))**.54*(1+.046*np.cos(21*y+21*u))-abs(u)),0,1)
    vein=(.5+.5*np.sin(46*u*(1+.8*y)))**7*y
    col=(1-y[:,:,None])*[255,223,50]+y[:,:,None]*[249,141,5]-vein[:,:,None]*[42,76,2]
    col+=np.maximum(.0,1-abs(u)*7)[:,:,None]*[22,40,52]
    alpha('MAT-17_iris',np.dstack([col,mask*255]))
if __name__=='__main__':reeds()
def willow():
    # A. Broad, wet flutes: a different bark recipe to the cypress.
    y,x=np.mgrid[0:1024,0:640]/np.array([1024,640])[:,None,None]
    r=np.random.default_rng(281)
    u=x+.028*np.sin(2*pi*(x+y))+.008*np.cos(2*pi*(3*x+2*y))+.009*np.sin(2*pi*(4*y-2*x))
    w=.81+.098*np.sin(2*pi*(u*10+y))+.06*np.cos(2*pi*(u*18+3*y))+.035*np.sin(2*pi*(u*62-y*3))
    for j in range(46):
        a=j/46+r.uniform(-.008,.008);b=r.random();br=r.uniform(.12,.45)
        dy=(y-b+.5)%1-.5;t=np.clip(1-(dy/br)**2,0,1)**.66;rr=(.0012+r.uniform(.0003,.004))*t+.00001
        delta=((u-a+.5)%1-.5)+.004*np.sin(2*pi*(4*y+r.random()))*t
        w+=t*(.174*np.exp(-((delta/rr-1.7)*.81)**2)-.396*np.exp(-(delta/rr)**2))
    bark=w[:,:,None]*[154,122,83]+r.normal(0,1.6,x.shape)[:,:,None]
    pocket=np.maximum(0,.71-w)*np.maximum(0,np.sin(2*pi*(y*2-u*4.+.25)))
    bark+=pocket[:,:,None]*[-48,15,12]
    rgb('MAT-20_trunk',bark)
    # B. Shingled, lance-shaped twigs on crown surfaces.
    rnd=random.Random(928)
    W,H=768,768;im=Image.new('RGB',(W,H),(45,87,54));d=ImageDraw.Draw(im)
    def lance(d,base,tip,radius,tone):
        tip=np.array(tip);base=np.array(base);diff=tip-base
        side=np.array([-diff[1],diff[0]])/np.linalg.norm(diff)*radius
        mid=base+.33*diff
        f=lambda v:tuple(np.clip(tone*v,1,255).astype(int))
        d.polygon([tuple(base),tuple(mid-side*.89),tuple(tip),tuple(mid+side)],f(.81))
        d.polygon([tuple(base),tuple(mid+side),tuple(tip)],f(1.06))
        d.line([tuple(base),tuple(tip)],f(1.13),1)
    for j in range(-3,28):
        for i in range(22):
            xx=(i+rnd.random())*W/22;yy=(j+rnd.uniform(-.47,.47))*H/26
            tilt=rnd.uniform(-23,23);height=rnd.uniform(46,92)
            for q in range(3):
                a=(q-1)*21+tilt;col=np.array(rnd.choice([(144,185,78),(112,166,81),(185,196,65),(132,174,60),(96,157,85)]))
                for origin in [xx-W,xx,xx+W]:
                    lance(d,(origin,yy),(origin+a,yy+height+7*q),9,col)
    im.save('Maps/MAT-17_frill.png')
    # C. Single cutout atlas with four distinct pendant chains. Tapers and gutters keep one side from bleeding into the next.
    W=320;H=1408;s=2;im=Image.new('RGBA',(4*W*s,H*s));d=ImageDraw.Draw(im)
    for slot in range(4):
        x0=slot*W
        for q in [0,2,1]:
            last=None
            for j in range(29):
                u=j/28;span=[.79,1,.58][q]*rnd.uniform(.996,1.0)
                y=6+u*span*(H-155)
                x=x0+W*.5+sin(pi*min(1,1.21*u))*(q-1)*(67+5*slot)+14*sin(pi*2.62*u+slot)
                at=np.array([x,y])*s
                if last is not None:d.line([tuple(last),tuple(at)],(123,117,58,255),max(2,int(s*(4-2*u))))
                last=at
                for side in (-1,1):
                    r=rnd.uniform(6,12.8);reach=rnd.uniform(23,47)*(1-.27*u)
                    length=rnd.uniform(79,147)*(1-u*.18);tip=at+np.array([side*reach,length])*s
                    c=np.array(rnd.choice([(143,175,66),(168,189,67),(213,215,94),(109,165,81),(93,153,93)]))
                    tint=(.84+.22*u)*rnd.uniform(.82,1.09)
                    lance(d,at,tip,r*s,c*tint)
    a=np.array(im.resize((4*W,H),Image.Resampling.LANCZOS));alpha('MAT-17_drape',a)
if __name__=='__main__':willow()
