"""Cloudwood. Ivy and wisteria pigment plates."""
from math import pi,sin,cos
from pathlib import Path
import numpy as np,random
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter, distance_transform_edt
def tile(name,old):
    n=64 if old else 512;h=128 if old else 1024;y,x=np.mgrid[:h,:n]/np.array([h,n])[:,None,None]
    rnd=np.random.default_rng(4108 if old else 4107)
    u=x+.012*np.sin(2*pi*(2*y+2*x))+.003*np.sin(2*pi*(6*y+5*x))+.025*np.sin(2*pi*(y-x))
    for a,b in ((.29,.24),(.71,.6),(.39,.92)):
        d=np.sqrt(((x-a)/.036)**2+((y-b)/.058)**2)
        u+=np.exp(-d*d*.7)*(x-a)*.86
    c=np.array([156,128,90] if old else [145,112,79])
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
def ink(c,f=1):
    return tuple(np.clip(np.array(c)*f,6,249).astype(int))
def save_mask(im,name,w,h):
    # Downsample, bleed visible RGB into a narrow gutter and leave alpha unchanged.
    a=np.array(im.resize((w,h),Image.Resampling.LANCZOS))
    dist,idx=distance_transform_edt(a[:,:,3]<110,return_indices=True)
    a[:,:,:3]=a[idx[0],idx[1],:3]
    a[dist>12,:3]=[61,101,52]
    Image.fromarray(a).save('Maps/MAT-'+('18' if name in ['bells','bloom','wisfar'] else '17')+'_'+name+'.png')
def ivy_plate():
    # Four asymmetric lobed leaves. A golden line in the paler juvenile margin.
    w,h=288,320;ss=3;r=random.Random(417)
    im=Image.new('RGBA',(4*w*ss,h*ss))
    for j in range(4):
        tile=Image.new('RGBA',(w*ss,h*ss));d=ImageDraw.Draw(tile)
        tone=np.array([(89,151,66),(130,180,51),(51,131,78),(165,190,57)][j])
        origin=np.array([146.,238.])
        pts=[(-5,265),(-43,281),(-62,270),(-102,281),(-93,240),(-79,212),
             (-109,211),(-128,172),(-137,133),(-83,137),(-58,150),
             (-52,114),(-33,77),(-11,52),(4,12),(29,54),(53,83),(59,126),(55,146),
             (88,124),(130,123),(113,167),(105,198),(71,219),(93,240),(99,269),(45,256),(21,275)]
        pts=[np.array((a+144.+r.uniform(-5,5),b+r.uniform(-6,6))) for a,b in pts]
        def v(p):return tuple(p*ss)
        d.line([v(np.array([144.,321.])),v(origin)],ink(tone*.73),ss*8)
        d.line([v(np.array([141.,319.])),v(origin)],ink(tone*1.13),ss*2)
        for i,b in enumerate(pts):
            p=pts[(i+1)%len(pts)];mid=origin*.49+.51*b
            light=.74+.26*(1.-p[1]/300.)+.098*cos(i*1.27+j)+.087*(i<14)
            d.polygon([v(origin),v(b),v(p)],ink(tone,light))
            d.polygon([v(mid),v(b),v(p)],ink(tone,light*1.105))
            d.line([v(p),v(b)],ink([193,214,111],.81 if j==3 else .56),ss*(3 if j==3 else 1))
        for i in [3,8,14,20,25]:
            p=pts[i];D=p-origin
            d.line([v(origin),v(origin+D*.92)],ink([196,221,126],.84),ss*3)
            for k in range(1,5):
                for s in [-1,1]:
                    edge=pts[(i+s*(4-k))%len(pts)];base=origin+k*.153*D
                    tip=base*.6+.4*(p*.07+edge*.93)
                    d.line([v(base),v(tip)],ink([181,199,91],.83),ss)
        im.paste(tile,(j*w*ss,0))
    save_mask(im,'ivy',4*w,h)
if __name__=='__main__':
    tile('cane',False);ivy_plate()
    tile('pad',True)

def wisteria_plates():
    ss=3;r=random.Random(418)
    def blossom(c,x,y,w,h,tone,v):
        # An individual hanging flower, a broad standard over two folded wings.
        def one(points,f):c.polygon([((x+a*w)*ss,(y+b*h)*ss) for a,b in points],ink(tone,f))
        one([(0,-1),(.82,-.39),(.74,.52),(.25,1),(-.67,.65),(-.72,-.322)],.6)
        one([(-.1,-.73),(.85,-.56),(.97,.16),(.45,.62),(.08,.085)],.94)
        one([(.18,-.89),(-.47,-.74),(-1.,-.06),(-.461,.42),(.11,.23)],1.16)
        one([(-.471,.05),(.005,-.14),(.374,.139),(.352,.865),(.014,.982),(-.28,.57)],.88)
        one([(-.37,-.175),(-.03,-.263),(.23,-.087),(.088,.14),(-.17,.076)],1.31)
        if v:
            a,b=ss*x,ss*y;radius=.11*w*ss
            c.ellipse((a-radius,b-radius,a+radius,b+radius),(249,214,108))
    w,h=168,496
    img=Image.new('RGBA',(w*4*ss,h*ss));d=ImageDraw.Draw(img)
    hues=[(181,113,202),(214,148,224),(148,114,210),(219,161,211)]
    for i in range(4):
        x0=i*w+w*.5
        d.line([(ss*x0,ss*3),(ss*x0,ss*(h-28))],(91,85,61),2*ss)
        for j in range(15,-1,-1):
            t=j/16;R=(1.-t**1.09)
            y=35+t*(h-50)
            hue=np.array(hues[i])*r.uniform(.91,1.08)
            if j>11:hue=hue*.57+.43*np.array([237,196,245])
            for sign in [-1,1,0]:
                if j>12 and sign==1:continue
                if j==15 and sign:continue
                x=x0+sign*39*R+sin(i*6+j*7)*8
                z=y+9*sin(j*.61+sign*1.73)
                blossom(d,x,z,10+22*R,13+18*R,hue*(.793 if sign else 1.04),not sign)
    save_mask(img.transpose(Image.Transpose.FLIP_TOP_BOTTOM),'bells',4*w,h)
    w=h=120
    im=Image.new('RGBA',(4*w*ss,h*ss));d=ImageDraw.Draw(im)
    for i in range(4):blossom(d,i*w+59,60,57,56,np.array(hues[i])*1.13,True)
    save_mask(im,'bloom',4*w,h)
    w,h=264,370
    im=Image.new('RGBA',(w*3*ss,h*ss));d=ImageDraw.Draw(im)
    for j in range(3):
        u=j*w+w*.5
        d.line([(u*ss,ss*(h-2)),(u*ss,ss*101)],(134,144,59),5*ss)
        for i in range(5):
            t=i/4
            for sign in ([-1,1] if i!=4 else [0]):
                at=np.array([u,321-207*t+6*sign])
                tip=at+np.array([sign*(116-39*t),-53-53*t+8*cos(i*1.72+j)])
                D=tip-at;N=np.array([-D[1],D[0]])/np.linalg.norm(D)
                br=29+5*sin(i+.45*sign+j)
                points=[tuple((at+D*dy+br*N*dx)*ss) for dx,dy in [(0,0),(-.76,.226),(-1,.52),(-.48,.78),(0,1),(.77,.784),(.951,.446),(.55,.128)]]
                tint=np.array([(113,156,44),(184,184,54),(67,132,56)][j])*(.77+.38*t)*r.uniform(.88,1.14)
                d.polygon(points,ink(tint,.85))
                d.polygon(points[:5],ink(tint,1.08))
                d.line([points[0],points[4]],ink(tint,1.36),ss*2)
                d.line(points[2:5],ink(tint,1.25),ss*2)
    save_mask(im,'leaf',3*w,h)
if __name__=='__main__':wisteria_plates()
