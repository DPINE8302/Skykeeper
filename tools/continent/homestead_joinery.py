"""Local carpentry and metalwork for the Lantern Isle orchard house (L-02).

Coordinates in metres. Each mounting plane faces -Z. A side's +Z is the
inside of the house. Foundations, openings and furniture have simple collision
separate from their shaped surfaces.
"""
from contextlib import contextmanager
from math import pi, sin, cos, sqrt, hypot, atan2, degrees, radians, ceil
from random import Random
from craft import Craft, ink, tone, glass, light

# A honey-coloured fossil limestone. The next generation's whiter repairs stand
# out against it. Exposed lower courses take water, moss and deep mortar shadows.
FLINT = ink('#857264', 'rubble')
DAMP = ink('#948064', 'rubble')
LICHEN = ink('#737742', 'moss')
BED = ink('#ad936e', 'mortar')
RUBBLE = ink('#c6a27e', 'rubble')
STONE = ink('#dfbc92', 'ashlar')
CREAM = ink('#efd3aa', 'ashlar')
LIGHTSTONE = ink('#f4e2bd', 'ashlar')
LIME = ink('#eed7b3', 'plaster')
WASH = ink('#f7e4c5', 'plaster')
OCHRE = ink('#cd8c48', 'plaster')
JOINT = ink('#6a5342', 'mortar')
PEWTER = ink('#605451', 'iron')
BRONZE = ink('#995725', 'brass')
BRASS = ink('#df9635', 'brass')
GILT = ink('#ffc259', 'brass')
PATINA = ink('#527770', 'iron')
NAVY = ink('#163559', 'paint')
WATERBLUE = ink('#34679a', 'paint')
BLUE = ink('#205283', 'paint')
PALE = ink('#669bba', 'paint')
LAPIS = ink('#174a87', 'enamel')
AZURE = ink('#27629e', 'enamel')
CROCK = ink('#f5deb7', 'enamel')
TILE = ink('#c5582d', 'tile')
POT = ink('#b96739', 'tile')
OLD = ink('#593420', 'oak')
OAK = ink('#8b4f29', 'oak')
PINE = ink('#b97a42', 'pine')
OILED = ink('#9a5728', 'oak')
CORD = ink('#c18b53', 'linen')
IVORY = ink('#ead1a9', 'linen')
AMBER = ink('#dfa644', 'linen')
INDIGO = ink('#1f508f', 'linen')
CHAR = ink('#322720', 'bark')
LEAF = ink('#678735', 'moss')
NEW_LEAF = ink('#a2b940', 'moss')
BARK = ink('#694225', 'bark')
TWOPI = 2*pi


class Cottage(Craft):
    """One baked mesh per level, no scene objects or per-detail draw calls."""
    def __init__(self, level):
        super().__init__('Hearth')
        self.level = level
        self.near = level == 0
        self.far = level == 2

    def face(self,points,color=STONE,solid=True,uv=None,normals=None):
        # Enough samples for contact under a foot, a beam or a shelf. Keep
        # broad walls planar, without introducing detail in the collision mesh.
        if self.near and not solid and uv is None and normals is None and len(points) in (4,8):
            kind=getattr(color,'material',None)
            c0=points[0]
            if kind in ('oak','pine','ashlar','plaster','mortar','tile') and -.701<c0[1]<5.25:
                xs,ys,zs=zip(*points)
                size=sorted((max(xs)-min(xs),max(ys)-min(ys),max(zs)-min(zs)))
                if size[1]>.13 and size[2]>.41 and (kind!='tile' or size[1]>.34):
                    y=sum(ys)/len(ys)
                    if size[0]<.0001 and (kind in ('plaster','mortar') or
                                          (max(ys)-min(ys)<1e-5 and -.025<y<2.4 and size[2]<4.12)):
                        pitch=.49 if kind in ('plaster','mortar') else .294
                        a,b,c,d=points[:4]
                        def dist(a,b):return max(abs(a[i]-b[i])for i in range(3))
                        def mix(a,b,t):return tuple(a[i]+t*(b[i]-a[i]) for i in range(3))
                        def patch(a,b,c,d):
                            m,n=max(1,ceil(dist(a,b)/pitch)),max(1,ceil(dist(a,d)/pitch))
                            for i in range(n+1):
                                u,v=mix(a,d,i/n),mix(b,c,i/n)
                                row=[mix(u,v,j/m)for j in range(m+1)]
                                if i:
                                    for j in range(m):
                                        super(Cottage,self).face([last[j],last[j+1],row[j+1],row[j]],color,False)
                                last=row
                        if len(points)==4:
                            patch(a,b,c,d)
                        else:
                            mids=[]
                            for i in range(4):
                                b,c=points[2*i+1],points[(2*i+2)%8]
                                u=mix(points[2*i],b,.5)
                                v=mix(c,points[(2*i+3)%8],.5)
                                super().face([u,b,c,v],color,False)
                                mids.append(u)
                            patch(*mids)
                        return
        super().face(points,color,solid,uv,normals)

    @contextmanager
    def mount(self, x=0, y=0, z=0, yaw=0):
        prior = self.base
        self.frame(*self.tx((x,y,z)),prior[-1]+yaw)
        try:
            yield
        finally:
            self.base = prior

    def hit(self, x,y,z,w,h,d,yaw=0):
        if self.near:
            self.box(x,y,z,w,h,d,None,True,yaw)

    def cut(self, x,y,z,w,h,d,c,yaw=0,b=.012,ch=0):
        # Micro-bevels disappear on the second level. Keep the same arrises.
        if self.near and min(w,h,d)>.013 and b>.0001:
            self.block(x,y,z,w,h,d,c,False,yaw,min(b,.28*min(w,h,d)),ch)
        else:
            self.box(x,y,z,w,h,d,c,False,yaw)

    def prism(self, points, z, depth, c):
        """Extrude a convex sketch in the facade plane, clockwise when seen."""
        if sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(points,points[1:]+points[:1]))>0:
            points=points[::-1]
        self.plate([(x,y,z-depth*.5) for x,y in points],
                   [(x,y,z+depth*.5) for x,y in points],c,False)

    def rod(self, a,b,r,c,sides=8,closed=True,r2=None):
        x,y,z=a
        dx,dy,dz=(p-q for p,q in zip(b,a))
        h=hypot(dx,dz)
        length=hypot(h,dy)
        if length<.0001:return
        if h<.00001:
            rx,rz,ax,ay,az=1,0,0,0,-dy/length
        else:
            rx,rz=dz/h,-dx/h
            ax,ay,az=-dx*dy/h/length,h/length,-dz*dy/h/length
        def ring(o,radius):
            return [(o[0]+(rx*u+ax*v)*radius,o[1]+ay*v*radius,
                     o[2]+(rz*u+az*v)*radius) for u,v in dirs]
        dirs=[(cos(TWOPI*j/sides),sin(TWOPI*j/sides)) for j in range(sides)]
        self.plate(ring(b,r if r2 is None else r2),ring(a,r),c,False,closed)

    def drain(self,path,r):
        # Hollow rolled mouth. Its dark turned lining is actually recessed.
        for a,b in zip(path[:-2],path[1:-1]):self.rod(a,b,r,BRONZE,12)
        a,b=path[-2:]
        l=sqrt(sum((p-q)**2 for p,q in zip(a,b)))
        def behind(d):
            return tuple(u+(v-u)*d/l for u,v in zip(b,a))
        self.rod(a,behind(.016),r,BRONZE,12,False)
        self.rod(behind(.046),behind(.036),r*.997,BRASS,12,False,r*1.156)
        self.rod(behind(.036),behind(.003),r*1.151,BRASS,12,False)
        self.rod(behind(.003),b,r*1.151,BRASS,12,False,r*.783)
        self.rod(b,behind(.061),r*.783,PATINA,12,False)
        self.rod(behind(.062),behind(.055),r*.788,CHAR,12)

    def loop(self, x,y,z,r,d,c,n=14,m=6,span=(0,TWOPI),squash=1):
        """Forged ring in a facade plane. Open spans are used for tool hooks."""
        old=None
        for j in range(n+1):
            a=span[0]+(span[1]-span[0])*j/n
            cur=[(x+cos(a)*(r+d*cos(TWOPI*i/m)),
                  y+sin(a)*(r*squash+d*cos(TWOPI*i/m)),
                  z-d*sin(TWOPI*i/m)) for i in range(m)]
            if old:self.plate(cur,old,c,False,False)
            old=cur

    def tack(self,x,y,z,r=.022,c=BRASS):
        if not self.near:return
        self.rod((x,y,z+.005),(x,y,z-r*.56),r,c,6,True,r*.72)

    def seal(self,x,y,z,r,raised=True):
        """Two gilt halves set in a cobalt ring. A repeated nursery mark."""
        n=32 if self.near and r>.2 else 16 if not self.far else 8
        thick=min(.051,.17*r)
        self.rod((x,y,z+thick*.61),(x,y,z),r,BRONZE,n)
        self.rod((x,y,z+.003),(x,y,z-thick*.29),r*.939,LAPIS,n)
        if not self.far:
            self.loop(x,y,z-thick*.28,r*.932,thick*.219,GILT,n,5)
        if self.near and raised and r>.19:
            for i in range(16):
                a=TWOPI*i/16
                w=.574 if i%2 else .47
                self.beam((x+cos(a)*r*w,y+sin(a)*r*w,z-thick*.34),
                          (x+cos(a)*r*.925,y+sin(a)*r*.925,z-thick*.34),
                          .021*r,.021*r,BRASS)
                self.tack(x+cos(a)*r*.782,y+sin(a)*r*.782,z-thick*.39,.018*r,GILT)
        for sign in (-1,1):
            pts=[(x+sign*cos(a)*r*.506,y+sin(a)*r*.506)
                 for a in [(-1+2*i/(n//2))*1.49 for i in range(n//2+1)]]
            self.prism(pts,z-thick*.56,thick*.46,GILT)

    def voussoirs(self,x,y,z,rx,ry,width,depth,n=13,c=CREAM,key=.052):
        """Radial bed joints, inner and outer rebates and worn arrises."""
        def point(t,w,j=0):
            return (x+(rx+w)*cos(t),y+(ry+w)*sin(t),z+j)
        gap=.004/rx
        for i in range(n):
            a,b=i*pi/n+gap,(i+1)*pi/n-gap
            centre=i==n//2
            lo,hi=(-.41*key,width+key) if centre else (0,width)
            front=-(depth*.5+.64*key*centre)
            back=depth*.5
            def course(k,j):
                return [point(t,r,j) for t,r in ((a+k/rx,lo+k),(b-k/rx,lo+k),
                                                   (b-k/rx,hi-k),(a+k/rx,hi-k))]
            tint=tone(c,1.055 if centre else 1+.064*sin(i*7.492+x*3.03))
            bevel=min(.012,.087*width) if self.near else 0
            p=course(0,front+bevel)
            q=course(0,back)
            if bevel:
                f=course(bevel,front)
                self.plate(f,p,tone(tint,1.018),False,False)
                self.face(f,tint,False)
                self.plate(p,q,tint,False,False)
                self.face(q[::-1],tint,False)
            else:
                self.plate(p,q,tint,False)

    def band(self,x,y,z,rx,ry,width,depth,c,n=16,span=(0,pi)):
        # Continuous, rectangular-section moulding, without hidden wedge faces.
        prev=None
        for i in range(n+1):
            a=span[0]+(span[1]-span[0])*i/n
            cur=[(x+(rx+u)*cos(a),y+(ry+u)*sin(a),z+v)
                 for u,v in ((0,depth/2),(width,depth/2),(width,-depth/2),(0,-depth/2))]
            if prev:self.plate(cur,prev,c,False,False)
            prev=cur

    def courses(self,x0,x1,base,h,z,depth,c,seed,span=.72,chip=.105):
        rng=Random(seed)
        count=max(1,round((x1-x0)/span))
        for i in range(count):
            rem=count-i
            w=(x1-x0)/rem
            if rem>1:w*=rng.uniform(.72,1.24)
            delta=rng.uniform(.001,.016)
            self.cut(x0+w/2,base+h/2,z-delta*.5,w-.009,h-.009,depth+delta,
                     tone(c,rng.uniform(.915,1.062)),b=rng.uniform(.011,.024),ch=chip)
            x0+=w

    def lamp_hook(self,x,y,z,scale=1):
        """Suspended lamp. Through-bolted bracket, iron curl and oil reservoir."""
        if self.far:return
        s=scale
        self.cut(x,y-.145*s,z,.126*s,.396*s,.057,BRONZE,b=.01)
        self.rod((x,y,z+.015),(x,y,z-.391*s),.025*s,BRASS)
        self.rod((x,y-.248*s,z),(x,y,z-.262*s),.018*s,BRONZE)
        self.tack(x,y-.288*s,z-.029,.029*s,GILT)
        self.tack(x,y+.031*s,z-.029,.019*s,GILT)
        if self.near:
            with self.mount(x,y-.109*s,z-.198*s,90):
                self.loop(0,0,0,.089*s,.014*s,BRASS,12,5,(-.6*pi,pi*1.1))
            self.loop(x,y-.068*s,z-.357*s,.069*s,.014*s,BRASS,12,6)
        self.lantern(x,y-.125*s,z-.357*s,s)

    def lantern(self,x,y,z,s=1):
        n=8 if self.near else 6
        with self.mount(x,y,z):
            def spindle(pts,c):
                self.lathe(0,0,[(h*s,r*s)for h,r in pts],c,n,False)
            spindle([(-.608,.014),(-.573,.064),(-.56,.058),(-.517,.155),
                     (-.492,.155),(-.484,.13)],BRONZE)
            spindle([(-.489,.112),(-.169,.112)],light)
            spindle([(-.178,.143),(-.156,.163),(-.131,.164),(-.108,.128),
                     (-.051,.089),(-.034,.038),(-.008,.035),(.008,.021)],BRASS)
            if self.near:
                spindle([(-.509,.156),(-.485,.156),(-.469,.132)],GILT)
                spindle([(-.092,.126),(-.087,.127),(-.081,.121)],GILT)
            for i in range(n):
                a=TWOPI*i/n
                self.box(.127*s*sin(a),-.324*s,.127*s*cos(a),.021*s,.326*s,.021*s,BRASS,False)
