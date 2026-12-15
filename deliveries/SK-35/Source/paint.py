"""Cloudwood. Bark, needle boughs, cones and broadleaf stems."""
from math import pi,sin,cos
from pathlib import Path
import numpy as np,random
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter, distance_transform_edt
def tile(name,old):
    n=640;h=1024;y,x=np.mgrid[:h,:n]/np.array([h,n])[:,None,None]
    rnd=np.random.default_rng(3508 if old else 3504)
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
    Image.fromarray(a).save('Maps/MAT-17_'+name+'.png')
def fir():
    r=random.Random(4443);W,H=464,760
    canvas=Image.new("RGBA",(3*W,2*H))
    for v in range(3):
        im=Image.new('RGBA',(2*W,2*H));d=ImageDraw.Draw(im)
        def stroke(a,b,half,c,edge=True):
            delta=b-a;side=np.array([-delta[1],delta[0]])/np.linalg.norm(delta)
            pts=[tuple((a+delta*u+half*side*t)*2) for u,t in [(0,-.52),(.41,-1),(.81,-.66),(1,0),(.71,.73),(.36,.87),(0,.52)]]
            d.polygon(pts,ink(c,.84))
            if edge:
                d.polygon([pts[i] for i in [0,1,2,3]]+[tuple(2*(a+delta*.47))],ink(c,1.09))
        stem=lambda t:np.array([232+v*7*sin(t*4+v),751-643*t])
        def shoot(a,b,radius,hue):
            D=b-a;side=np.array([-D[1],D[0]])/np.linalg.norm(D)
            stroke(a,b,.45*radius,hue*.61)
            for i in range(11):
                t=i/11
                h=radius*(.91+.16*sin(t*3.1))*(1-t*.48)
                for s in [-1,1]:
                    at=a+t*D
                    tip=at+(.1+r.random()*.105)*D+side*s*h*r.uniform(.49,1.02)
                    stroke(at,tip,h*r.uniform(.135,.245),hue*(.7+.58*t)*r.uniform(.89,1.15))
            stroke(a+.78*D,b+.115*D,.24*radius,hue*1.21)
        for s in [-1,1]:
            for i in range(14):
                t=(i+r.uniform(0,.57))/15;at=stem(t);span=(145-72*t+38*sin(t*pi*1.5))*r.uniform(.82,1.07)
                b=at+np.array([s*span,-r.uniform(64,160)*(1-t*.33)])
                hue=np.array([(68,137,96),(116,167,67),(103,153,59)][v])*r.uniform(.73,1.06)
                shade=hue*np.array([.64+.66*t,.81+.39*t,1.09-.18*t])
                shoot(at,b,r.uniform(27,45),shade)
        for i in range(11):
            t=i/11;shoot(stem(t),stem(t)+np.array([29*sin(i*3.33),-149]),r.uniform(34,62),np.array([130,175,70])*(.69+.46*t))
        canvas.paste(im.resize((W,2*H),Image.Resampling.LANCZOS),(v*W,0))
    # Explicit rectangular gutter at the atlas edges.
    a=np.array(canvas)
    for i in range(3):
        a[:,i*W:i*W+4,3]=0;a[:,(i+1)*W-4:(i+1)*W,3]=0
    a[:6,:,3]=0;a[-6:,:,3]=0
    save_mask(Image.fromarray(a),'herring',3*W,H)
    # Shingles with alternating shoulders and a single warm edge.
    im=Image.new('RGB',(320,480),(90,42,20));d=ImageDraw.Draw(im)
    for j in range(-1,12):
        for i in range(-1,10):
            x=(i+(j%2)*.5)*40;y=445-44*j
            c=np.array([210,128,48])*r.uniform(.87,1.17)
            d.polygon([(x-21,y-28),(x+21,y-28),(x+20,y+20),(x+15,y+27),(x,y+35),(x-16,y+25)],ink(c,.68))
            d.polygon([(x-18,y-19),(x+18,y-19),(x+16,y+19),(x,y+31),(x-16,y+19)],ink(c,.91))
            d.polygon([(x-16,y+18),(x,y+30),(x+16,y+18),(x+4,y+6)],ink(c,1.19))
            d.line([(x-16,y+19),(x,y+29),(x+1,y+27)],ink(c,1.49),width=3)
    im.save('Maps/MAT-20_cone.png')
if __name__=='__main__':
    tile('trunk',False);fir()
def hazel():
    # Three brush clusters of broad, toothed cordate leaves with paired side veins.
    w,h=384,416;ss=3
    allsprays=Image.new('RGBA',(3*w*ss,h*ss));r=random.Random(835)
    for v in range(3):
        f=Image.new('RGBA',(w*ss,h*ss));d=ImageDraw.Draw(f)
        def one(a,b,width,col):
            D=b-a;N=np.array([-D[1],D[0]])/np.linalg.norm(D)
            def pt(t,s):return tuple(ss*(a+D*t+N*width*(s+.071*sin(4.8*t))))
            def border(t):
                if t>=1:return 0
                return (.69*(1-t)**.89+.59*sin(pi*t)**.73)
            left=[];right=[]
            for i in range(25):
                t=i/24;edge=border(t)*(.904 if i%2 else 1.)
                left.append(pt(t,-edge));right.append(pt(t,edge))
            for edge,l in [(left,1.03),(right,.85)]:
                d.polygon([pt(-.06,0),pt(-.11,.38*np.sign(l-1))]+edge+[pt(.53,.032)],ink(col,l))
            d.line([pt(0,0),pt(.4,.015),pt(.95,0)],ink(col,1.28),3)
            for i in range(5):
                t=.035+i*.143
                for s in (-1,1):
                    d.line([pt(t,0),pt(t+.12,.47*s*border(t+.16)),pt(t+.24,.88*s*border(t+.24))],ink(col,1.16 if s<0 else .975),2)
            d.line(left[7:21],ink(col,1.17),2)
        def twig(at,tip,span,tone,n):
            D=tip-at;N=np.array([-D[1],D[0]])/np.linalg.norm(D)
            d.line([tuple(at*ss),tuple(tip*ss)],(123,119,46),width=ss*4)
            for j in range(n):
                t=j/n*.81+.085
                for s in (-1,1):
                    p=at+D*t
                    scale=r.uniform(.48,.68)*(1-.32*t)*span
                    one(p,p+N*s*(scale*.83)+D*r.uniform(.11,.265),scale*.465,tone*(.77+.35*t)*r.uniform(.89,1.14))
            one(at+.82*D,tip+unit(D)*span*.19,span*.226,tone*1.16)
        origin=np.array([192.,404.]);c=np.array([(131,174,61),(158,184,47),(91,160,78)][v])
        def unit(vec):return vec/np.linalg.norm(vec)
        for j,ang in enumerate([-.85,.85,-.43,.43,0]):
            ang+=.076*sin(v+j);dist=[167,160,274,273,354][j]
            twig(origin,origin+np.array([sin(ang),-cos(ang)])*dist,[76,82,106,102,116][j],c*(.67+.092*j),[3,3,4,4,5][j])
        allsprays.paste(f,(v*w*ss,0))
    save_mask(allsprays,'fan',w*3,h)
    # A second atlas for the largest distant planes: smaller serrations, denser outline.
    th=608;tw=568;plate=Image.new('RGBA',(tw*3,th))
    for v in range(3):
        pc=Image.new('RGBA',(tw,th))
        for j,(x,y,m,q) in enumerate([(-.191,.11,.608,24),(.19,.112,.622,-23),(0,.014,.87,0),(-.105,.336,.58,10),(.114,.324,.58,-11)]):
            u=(v+j)%3
            leaf=allsprays.crop((w*ss*u,0,w*ss*(u+1),h*ss))
            leaf=leaf.resize((round(m*tw),round(m*th)),Image.Resampling.LANCZOS).rotate(q,Image.Resampling.BICUBIC)
            pc.alpha_composite(leaf,(round((.5+x)*tw-leaf.width/2),round(y*th)))
        plate.paste(pc,(tw*v,0))
    save_mask(plate,'farleaf',tw*3,th)
    # Warm shell with a shaded collar, striations and lighter growth lines.
    y,x=np.mgrid[0:1:248j,0:1:192j]
    ring=.19+.057*np.cos(x*44)+.041*np.sin(x*82)
    pigment=.81+.075*np.sin(x*2*pi*12+y)+.067*np.sin(x*2*pi*25-y*3)+.039*np.cos(x*2*pi*58+.9*y)
    body=np.where((y<ring)[:,:,None],[146,158,49],[232,153,63])*pigment[:,:,None]
    Image.fromarray(np.clip(body,1,255).astype('uint8')).save('Maps/MAT-20_nut.png')
if __name__=='__main__':
    tile('coppice',True);hazel()
