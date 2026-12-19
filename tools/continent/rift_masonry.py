"""Stonework shared by the two generations of waterworks in the Rift.

Plans are given in survey metres. Each work is rebased before export so that
shader grain, bounds and streaming remain local to that piece of the valley.
"""
from math import atan2, cos, degrees, pi, sin, sqrt
from fabric import Fabric, ash, sand, chalk, basalt, milk, blue, gold, polish, oak, tone, finish as finishes
from world import pos, prop
from roads import district

umber='#8b7058'
tufa='#afa183'
marl='#968f77'
dark='#5a625b'
jade='#2e6865'
indigo='#103677'
sky='#2c67aa'
bronze='#99632d'
lime='#d5cfaf'
verdigris='#467c72'
for color in (umber,tufa,marl,dark):
    finishes[color]=253
for color in (indigo,sky,jade):
    finishes[color]=251
finishes[lime]=249


class Work(Fabric):
    """Author the masonry in one or more frames, submit one bounded district."""
    def __init__(self,name,origin,site):
        super().__init__(name)
        self.origin=origin
        self.site=site
        self.extent=0

    def tx(self,p):
        x,y,z=super().tx(p)
        a,b,c=self.origin
        x,y,z=x-a,y-b,z-c
        self.extent=max(self.extent,x*x+y*y+z*z)
        return x,y,z

    def item(self,model,u,h,v,s=1,yaw=0,far=155,motion=''):
        x,y,z,angle=self.base
        a,b=pos(x,z,angle,u,v)
        prop(model,a,y+h,b,angle+yaw,s,far,motion)

    def publish(self):
        district(self,*self.origin,sqrt(self.extent)+2,self.site)


def heading(dx,dz):
    """Yaw of local X along a line in the horizontal plane."""
    return degrees(atan2(-dz,dx))


def fascia(f,profile,z,depth,c,solid=False):
    """Extrude one convex panel in the local XY plane."""
    area=sum(a*d-b*c0 for (a,b),(c0,d) in zip(profile,profile[1:]+profile[:1]))
    if area>0:
        profile=profile[::-1]
    f.plate([(x,y,z-depth/2)for x,y in profile],[(x,y,z+depth/2)for x,y in profile],c,solid)


def archivolt(f,x,y,z,inner,outer,depth,c,n=21,start=0,end=pi,stagger=0):
    """Fitted wedge stones, including chipped or incomplete half arches."""
    for i in range(n):
        a=start+(end-start)*i/n
        b=a+(end-start)/n
        key=i==n//2 and n%2==1
        offset=stagger*(.18 if key else f.rng.uniform(-.075,.042))
        ring=[(x+cos(t)*r,y+sin(t)*r)for t,r in
              ((a,inner),(b,inner),(b,outer+offset),(a,outer+offset))]
        color=c if not stagger else tone(c,f.rng.uniform(.91,1.06))
        fascia(f,ring,z,depth+stagger*.07*key,color)


def panel(f,x,y,z,r,split=True):
    """Two halves of the keeper's mark set in fired cobalt."""
    f.box(x,y,z,r*2.4,r*2.4,.14,indigo,False)
    for s in (-1,1):
        f.box(x+r*1.14*s,y,z-.09,.058*r,2.34*r,.06,gold,False)
        f.box(x,y+r*1.14*s,z-.09,2.31*r,.058*r,.06,gold,False)
    archivolt(f,x,y,z-.088,.93*r,r,.045,gold,32,0,2*pi)
    for side in (-1,1):
        span=.088 if split else 0
        profile=[(x+side*r*.71*sin(t),y+r*.71*cos(t))for t in
                 (span+(pi-2*span)*i/12 for i in range(13))]
        fascia(f,profile,z-.106,.053,polish)


def pier(f,x,z,bottom,cap,width,depth,wet=False):
    """Battered pier with a footing and continuous stone courses at the spring."""
    if cap<=bottom+.15:
        return
    h=cap-bottom
    foot=min(.31*width,.042*h)
    def ring(y,b):
        return [(x+sx*(width/2+b),y,z+sz*(depth/2+b)) for sx,sz in
                ((-1,-1),(-1,1),(1,1),(1,-1))]
    f.plate(ring(cap,0),ring(bottom,foot),marl if wet else tufa,True)
    f.box(x,bottom+.065*h,z,width+2.2*foot,.13*h,depth+2.2*foot,dark if wet else basalt)
    for t in (.13,.53,.98):
        if h<8 and t<.95:continue
        b=(1-t)*foot
        f.box(x,bottom+t*h,z,width+2*b+.34,min(.58,h*.035),depth+2*b+.34,sand,False)
    f.box(x,cap-.2,z,width+.68,.4,depth+.68,ash,False)


def vault(f,x,y,z,pitch,depth,top,*,jamb=.18,wet=False,slim=False):
    """One load-bearing semicircular bay between pier centres.

    y is the spring. The continuous reveal and spandrel carry the deck.
    The face stones project on both banks so the crossing reads from below.
    """
    r=.5*pitch*(1-jamb)
    thick=min(2.1,max(.42,pitch*.066))
    n=9 if slim else 15
    # Continue the abutment to the spring on either side of the opening.
    for i in range(n):
        a=i*pi/n
        b=(i+1)*pi/n
        p,q=x+r*cos(a),x+r*cos(b)
        h,k=y+r*sin(a),y+r*sin(b)
        f.face([(p,h,z-depth*.5),(q,k,z-depth*.5),(q,k,z+depth*.5),(p,h,z+depth*.5)],dark if wet else basalt,False)
        for side in (-1,1):
            face=z+side*depth*.5
            f.face([(p,h,face),(q,k,face),(q,top,face),(p,top,face)],marl if wet else tufa,False)
    for side in (-1,1):
        f.box(x+side*(r+pitch*.25*jamb),(top+y)/2,z,pitch*.5*jamb,top-y,depth,marl if wet else tufa,False)
        face=z+side*(depth*.5+.095)
        archivolt(f,x,y,face,r-.025,r+thick,.28,sand if wet else ash,n,stagger=.62)
        if not slim:
            archivolt(f,x,y,face+side*.045,r+thick,r+thick+.14,.29,chalk,n)
    f.box(x,top-.18,z,pitch,.36,depth+.29,ash,False)


def handrail(f,a,b,width=.11):
    """Continuous upper rail with a low stone sill."""
    def at(point,dy):
        x,y,z=point
        return x,y+dy,z
    f.beam(at(a,.16),at(b,.16),.32,.31,sand,True)
    f.beam(at(a,.92),at(b,.92),width+.09,.136,milk,True)
    f.beam(at(a,.986),at(b,.986),width,.042,bronze)


def beacon(f,x,y,z,big=False):
    f.box(x,y+.63,z,.68,1.28,.68,sand,True)
    f.box(x,y+.16,z,.82,.32,.82,milk,True)
    f.box(x,y+1.27,z,.85,.16,.85,chalk,True)
    f.box(x,y+1.12,z,.72,.077,.72,gold,False)
    if big:
        f.lamp(x,y+1.35,z,1.32)
    else:
        f.lathe(x,z,[(y+1.34,.16),(y+1.43,.21),(y+1.61,.088),(y+1.76,.026)],polish,8)
