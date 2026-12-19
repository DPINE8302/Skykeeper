"""Public works shared by the old harbour, the irrigators and the royal city."""
from roads import *
from math import pi
azure='#113d8a';lapis='#224caf';rust='#994626';lichen='#5b6c35'
from fabric import finish as finishes
finishes.update({azure:251,lapis:251,rust:248})
def disc(f,x,y,z,r,color,depth=.04,n=32,split=False):
    for s in [1,-1]:
        a=.115 if split else 0
        base=[(x+s*r*sin(t),y+r*cos(t))for t in np.linspace(a,pi-a,n//2+1)]
        f.plate([(u,v,z-depth*.5) for u,v in base],[(u,v,z+depth*.5) for u,v in base],color,False)
def bezel(f,x,y,z,r,w,finish=gold,n=40):
    for i in range(n):
        a=pi*i*2/n;b=pi*(i+1)*2/n
        f.beam((x+sin(a)*r,y+cos(a)*r,z),(x+sin(b)*r,y+cos(b)*r,z),w,w,finish)
def sundisk(f,x,y,z,r):
    disc(f,x,y,z,r,blue)
    bezel(f,x,y,z-.024,r,.09*r)
    bezel(f,x,y,z-.031,r*.896,.025*r,polish)
    for i in range(24):
        a=i*pi/12
        f.beam((x+sin(a)*r*.676,y+cos(a)*r*.676,z-.031),(x+sin(a)*r*.89,y+cos(a)*r*.89,z-.031),.014*r,.014*r,gold)
    disc(f,x,y,z-.052,r*.696,gold,.043,40,True)
    bezel(f,x,y,z-.07,r*.693,.017*r,polish)
def flag(f,x,top,z,w,length):
    f.beam((x-w*.68,top+.06,z),(x+w*.68,top+.06,z),.1,.105,polish)
    for s in [-1,1]:
        f.box(x+w*s*.42,top+.05,z+.32,.075,.13,.74,oak,False)
        f.box(x+w*s*.463,top-length*.482,z-.045,.044,length*.96,.023,gold,False)
        f.face([(x,top,z),(x+w*.5*s,top,z),(x+w*.5*s,top-length,z),(x,top-length*.86,z-.062)],blue,False)
    disc(f,x,top-w*.78,z-.091,w*.369,polish,.037,24,True)
def balcony(f,x1,x2,y,z,h=1.12,rail=True):
    w=x2-x1;mid=.5*(x1+x2)
    f.box(mid,y+.104,z,w,.208,.41,ash,rail)
    f.box(mid,y+h-.091,z,w,.182,.424,milk,rail)
    n=max(1,round(w/.48))
    for i in range(n):
        u=x1+(i+.5)*w/n
        f.lathe(u,z,[(y+.201,.152),(y+.29,.142),(y+.366,.083),(y+h*.54,.119),(y+h-.286,.071),(y+h-.15,.145)],milk,8)
def portico(f,n,pitch,h,depth,upper=True,style='harbour',banners=False,ivy=None):
    # The current frame starts on the axis of the westernmost pier, at ground level.
    first=f.base
    r=pitch*.419;thick=.098*pitch
    spring=h-r-thick-.478
    assert spring>1.18,(pitch,h)
    for i in range(n+1):
        x=i*pitch
        for z in [0,depth]:
            if i in (0,n) or i%4==0:
                w=pitch*.166
                f.box(x,(spring-.3)*.5,z,w,spring+.38,w,sand)
                for hh,ww,dd,c in [(-.01,1.34,.53,sand),(.316,1.16,.17,milk),(spring-.348,1.11,.17,ash),(spring-.151,1.31,.264,milk)]:
                    f.box(x,hh,z,w*ww,dd,w*ww,c)
            else:f.pillar(x,-.16,z,spring+.16,pitch*.067,1)
            f.box(x,(h+spring)/2-.04,z,pitch*.108,h-spring+.02,pitch*.167,ash)
            if i==n:continue
            u=x+pitch*.5
            f.arc(u,spring,z,r,thick,pitch*.172,milk,17,True)
            # A stone spandrel fills above each arch but leaves the opening clear.
            for k in range(12):
                def at(t):
                    dx=(t/12-.5)*pitch
                    return u+dx,spring+sqrt(max(0,(r+thick*.71)**2-dx*dx))
                (a,b),(c,d)=at(k),at(k+1)
                poly=[(a,b),(a,h-.134),(c,h-.134),(c,d)]
                f.plate([(u,v,z-pitch*.08)for u,v in poly],[(u,v,z+pitch*.08)for u,v in poly],ash,False)
            if z==0 and style!='garden':
                f.arc(u,spring,-pitch*.088,r-.038,.119,.128,gold if style=='court' else chalk,21)
        f.box(x,h-.525,depth*.5,pitch*.149,.63,depth+.91,sand)
        if banners and (i==n or i%4==0):
            flag(f,x,h-.29,-pitch*.119,1.4 if pitch<8 else 1.97,h*.74)
        elif i in (0,n) or i%4==0:
            sundisk(f,x,h-1.37,-pitch*.1,.504 if pitch<8 else .745)
        if ivy is not None and i%5 in (0,2,4):
            ivy(first,x,h+.22,-pitch*.13,i)
        if upper:
            f.box(x,h+.69,0,1.01,1.45,1.11,sand)
            f.box(x,h+1.44,0,1.19,.21,1.18,milk)
            if i%2==0:f.lamp(x,h+1.54,0,1.45)
            if i<n:balcony(f,x+.44,x+pitch-.44,h,0)
    f.box(n*pitch/2,h-.241,depth/2,n*pitch+pitch*.18,.48,depth+pitch*.235,milk)
    f.box(n*pitch/2,h-.502,-pitch*.082,n*pitch+pitch*.19,.124,pitch*.079,sand)
    f.box(n*pitch/2,h-.315,-pitch*.122,n*pitch+pitch*.182,.111,.083,gold,False)
    f.frame(*first)
def climber(first,u,h,v,i):
    x,y,z,a=first;xx,zz=pos(x,z,a,u,v)
    for k in (-1,0,1):
        X,Z=pos(xx,zz,a,.88*k,.11*abs(k))
        prop('Wisteria',X,h+y+.14*abs(k),Z,a,1.39+.42*cos(k+i),170)
