"""Kai • Bellwake oak trim. Deterministic, all-original numerical painting.
Run with ordinary Python, numpy, scipy, Pillow. No image inputs.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter

OUT = Path(__file__).resolve().parent.parent / "maps"
OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(4839)
tau = np.pi * 2
def array(n):
    global npx, X,Y
    npx=n
    Y,X=np.indices((n,n),dtype=np.float32)/n
def noise(nx,ny):
    field = rng.normal(size=(ny,nx)).astype('f')
    return map_coordinates(field,(Y*ny,X*nx),order=3,mode='grid-wrap')
def image(name,a):
    Image.fromarray(np.clip(a+0.5,0,255).astype(np.uint8)).save(OUT/('MAT-05_'+name+'.png'),compress_level=5)
def tone(name,d,h):
    # Chestnut/amber highlights, minced umber recesses, target 925633.
    d=d-d.mean()
    a=np.stack([146+1.12*d,86+0.87*d,51+0.53*d+np.maximum(d,0)*.07],axis=-1)
    image(name+'_color',a)
    y=(np.roll(h,-1,0)-np.roll(h,1,0))*.5
    x=(np.roll(h,-1,1)-np.roll(h,1,1))*.5
    n=np.stack([-x,y,np.ones_like(y)],axis=-1)
    n/=np.linalg.norm(n,axis=2,keepdims=True)
    image(name+'_normal',127.5*(n+1))
def grain():
    array(1024)
    g=Y+noise(3,6)*.009+noise(9,8)*.0019
    rings=np.zeros_like(Y); pits=np.zeros_like(Y)
    for u,v,w,h in [(.28,.19,.106,.025),(.82,.34,.061,.019),(.42,.54,.075,.017),(.53,.878,.112,.023),(.025,.69,.07,.015),(.67,.074,.056,.016)]:
        dx=((X-u+.5)%1-.5)/w;dy=((Y-v+.5)%1-.5)/h
        d=(dx**2+dy**2)**.5
        g-=dy*h*(1.8*np.exp(-d**2*.78))
        rings+=np.exp(-d*d*1.1)*(np.cos(16*d-0.44*dx)*13-12)
        pits+=np.maximum(0,1-d*1.6)**.7
    rough=noise(8,28)
    micro=noise(160,580)
    phase=tau*(g*52+.15*rough+.038*noise(18,100))
    # Broad bands, interrupted washes and drawn narrow pores.
    fade=np.clip(.58+.4*noise(5,31),0,1)
    growth=np.maximum(0,np.cos(phase))**8
    fibre=np.maximum(0,np.cos(tau*(g*162+.07*noise(18,62))))**4
    pore=np.clip(noise(28,513)-.85,0,2)*fade
    cracks=np.zeros_like(X)
    for k in range(58):
        c=rng.uniform(0,1);v=rng.uniform(0,1);l=rng.uniform(.027,.25)
        dis=np.abs(((X-c+.5)%1)-.5)/l
        curve=(g-v+np.sin(tau*(X+rng.random())*3)*rng.uniform(.0005,.0027)+.5)%1-.5
        cracks+=np.clip(1-abs(curve)*rng.uniform(540,1700)-dis**2,0,1)
    d=11*noise(3,11)+6*rough+5*np.sin(phase)+4*noise(8,66)-21*growth*fade-13*fibre*fade-12*pore+3*micro+1.5*noise(1000,1000)+rings-45*pits-64*cracks
    h=gaussian_filter(rough*.12-.2*growth*fade-.12*fibre-.12*pore+.048*micro+.01*rings-.43*pits-1.4*cracks,.55,mode='wrap')
    tone('Long',d,h)
def endcut():
    array(512)
    x=X-.5;y=Y-.5
    r=np.sqrt((x*.94)**2+(y*1.09)**2)
    ang=np.arctan2(y,x)
    phase=tau*(r*49+noise(7,7)*.16+noise(60,60)*.035+np.cos(ang*7)*r*.85)
    rings=np.maximum(np.cos(phase),0)**6
    split=np.zeros_like(X)
    for k in range(17):
        phase2=(ang-rng.random()*tau+rng.uniform(-.14,.14)*np.sin(r*17)+np.pi)%tau-np.pi
        gap=np.maximum(0,1-np.abs(phase2)*r*370)
        split+=np.clip(gap-25*(rng.uniform(.04,.4)-r).clip(0),0,1)
    micro=noise(250,250)
    d=8*noise(8,8)-19*rings+9*np.sin(phase)+4*micro-42*split-34*np.exp(-r*26)
    h=gaussian_filter(-.28*rings+.04*micro-.67*split,.5)
    tone('End',d,h)
grain();endcut()
