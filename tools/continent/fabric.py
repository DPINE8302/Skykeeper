"""Stone, timber, dressed openings, deckwork and fitted plaster in local coordinates."""
from world import *
from math import pi,floor,ceil
from pack import bake,reduced
from functools import lru_cache

# Fired ochre, honey calcarenite, warm marble, weathered cypress and enamel.
ash='#d5be98';milk='#f1e1c5';chalk='#ebe0c8';sand='#c5ae8a';mortar='#8e806d';basalt='#766c61'
gold='#d99735';polish='#fac467';blue='#194886';cobalt='#183369';teal='#237d88';glass='#498494'
wood='#784627';cedar='#a66636';oak='#583321';tile='#b9552e';slate='#4b6478';light='#ffd184';ink='#392e28'
green='#607640';water='#369799';pearl='#eee1b6'
@lru_cache(None)
def pigment(c):return tuple(bytes.fromhex(c[1:]))
finish={ash:253,sand:253,basalt:253,milk:249,chalk:249,pearl:249,blue:251,cobalt:251,wood:250,oak:250,cedar:250,tile:248}
def tone(c,t):
    dye='#%02x%02x%02x'%tuple(max(0,min(255,int(v*t)))for v in pigment(c))
    if c in finish:finish.setdefault(dye,finish[c])
    return dye
class Fabric:
    def __init__(self,name):
        self.name=name;self.rng=random.Random(name)
        self.polys=[];self.base=(0,0,0,0)
    def frame(self,x=0,y=0,z=0,yaw=0):self.base=x,y,z,yaw
    def tx(self,p):
        a,b,c,yaw=self.base
        x,y,z=p;u,v=pos(a,c,yaw,x,z);return u,y+b,v
    def face(self,points,color=ash,solid=True):
        self.polys.append((tuple(self.tx(p) for p in points),color,solid))
    def plate(self,top,bottom,c,solid=True,closed=True):
        n=len(top)
        if closed:
            self.face(top,c,solid);self.face(bottom[::-1],c,solid)
        for i in range(n):self.face([bottom[i-1],bottom[i],top[i],top[i-1]],c,solid)
    def box(self,x,y,z,w,h,d,c=ash,solid=True,yaw=0):
        if min(w,h,d)<.0005:return
        w*=.5;d*=.5;h*=.5
        foot=[(x+u,z+v) for u,v in ([rot(a,b,yaw)for a,b in [(-w,-d),(-w,d),(w,d),(w,-d)]] if yaw else [(-w,-d),(-w,d),(w,d),(w,-d)])]
        self.plate([(a,y+h,b)for a,b in foot],[(a,y-h,b)for a,b in foot],c,solid)
    def beam(self,a,b,w,d,c,solid=False):
        # beam depth follows a perpendicular to its long axis
        x,y,z=a;u,v,t=b;dx,dy,dz=u-x,v-y,t-z
        ll=hypot(dx,dz)
        if ll<.00001:return self.box(x,(y+v)/2,z,w,abs(dy),d,c,solid)
        l=hypot(ll,dy)
        rx,rz=dz/ll,-dx/ll
        def end(x,y,z):
            return [(x+rx*p-dx/ll*dy/l*q,y+ll/l*q,z+rz*p-dz/ll*dy/l*q) for p,q in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]]
        self.plate(end(u,v,t),end(x,y,z),c,solid)
    def lathe(self,x,z,profile,c=milk,sides=12,solid=False):
        points=[(sin(2*pi*i/sides),cos(2*pi*i/sides)) for i in range(sides)]
        ring=None
        for y,r in profile:
            nextRing=[(x+u*r,y,z+v*r) for u,v in points]
            if ring:self.plate(nextRing,ring,c,solid,False)
            ring=nextRing
    def pillar(self,x,y,z,h,r=.24,style=0):
        c=[milk,ash,chalk,sand][style%4]
        for sign in [0,1]:
            cy=y+(.105 if sign==0 else h-.105)
            self.box(x,cy,z,r*3.2,.21,r*3.2,c,False)
        self.lathe(x,z,[(y+.18,r*1.45),(y+.3,r*1.45),(y+.42,r*1.08),(y+h*.43,r),(y+h-.57,.82*r),(y+h-.45,r),(y+h-.27,1.39*r),(y+h-.19,r*1.39)],c,12)
        self.lathe(x,z,[(y+h-.63,.92*r),(y+h-.51,1.04*r)],gold)
        self.box(x,y+h/2,z,1.8*r,h,1.8*r,c,True)
    def arc(self,x,y,z,r,w,d,c=chalk,n=13,solid=False):
        # Individual voussoirs with narrow open joints and a proud keystone.
        for i in range(n):
            a=pi*i/n+.003;b=pi*(i+1)/n-.003
            key=i==n//2;inner=r-.07*key;outer=r+w+.09*key
            base=[(x+cos(t)*s,y+sin(t)*s)for t,s in [(a,inner),(b,inner),(b,outer),(a,outer)]]
            self.plate([(u,v,z-d/2-.045*key) for u,v in base],[(u,v,z+d/2) for u,v in base],tone(c,self.rng.uniform(.91,1.05)),solid)
    def lamp(self,x,y,z,s=1):
        self.lathe(x,z,[(y,.15*s),(y+.09*s,.21*s),(y+.17*s,.17*s),(y+.56*s,.2*s),(y+.62*s,.22*s),(y+.78*s,.06*s),(y+.87*s,.023*s)],oak,8)
        self.lathe(x,z,[(y+.16*s,.182*s),(y+.56*s,.211*s)],light,8)
        for t in range(4):
            self.box(x+.19*s*cos(t*pi/2),y+.36*s,z+.19*s*sin(t*pi/2),.036*s,.44*s,.036*s,gold,False)
        self.lathe(x,z,[(y+.55*s,.23*s),(y+.63*s,.23*s),(y+.74*s,.08*s)],gold,8)
    def dome(self,x,y,z,r,h):
        self.lathe(x,z,[(y-.29,r+.15),(y,r+.21),(y+.12,r)],milk,32)
        self.lathe(x,z,[(y+.07,r+.05),(y+.18,r+.05)],gold,32)
        self.lathe(x,z,[(y+.16+h*sin(i*pi/24),r*cos(i*pi/24)) for i in range(13)],blue,40)
        for i in range(12):
            a=pi*i/6
            def seg(t):return x+cos(a)*r*1.004*cos(t),y+.17+h*sin(t),z+r*1.004*sin(a)*cos(t)
            for j in range(12):self.beam(seg(j*pi/24),seg((j+1)*pi/24),.078,.06,gold)
        self.lathe(x,z,[(y+h,.24),(y+h+.5,.22),(y+h+.68,.3),(y+h+1.64,.03)],polish)
    def save(self,name=None,baked=False,lod=False):
        if not self.polys:return
        name=name or self.name
        colors=[];pts=[];ids=[];hit=[];alpha=[]
        for poly,c,solid in self.polys:
            n=len(pts);pts.extend(poly);colors.extend([c or ash]*len(poly))
            quads=alpha if c==glass else ids
            for i in range(2,len(poly)):
                tri=[n,n+i-1,n+i]
                if c is not None:quads.extend(tri)
                if solid:hit.extend(tri)
        v=np.zeros(len(pts),DT);v['p']=pts
        buf=v['p'];start=np.cumsum([0]+[len(p[0])for p in self.polys[:-1]])
        normal=np.cross(buf[start+1]-buf[start],buf[start+2]-buf[start])
        normal/=np.maximum(.00001,np.linalg.norm(normal,axis=1)[:,None])
        v['n'][:,:3]=np.repeat(np.round(normal*127),[len(p[0])for p in self.polys],axis=0);v['n'][:,3]=127
        v['color'][:,:3]=[pigment(c) for c in colors];v['color'][:,3]=225
        c=np.asarray(colors)
        v['pbr'][:,2]=185
        v['pbr'][np.isin(c,[gold,polish])]=[0,198,88,0]
        v['pbr'][c==light]=[0,32,91,232]
        v['pbr'][c==water]=[0,65,83,42]
        v['pbr'][c==blue]=[0,58,88,0]
        v['pbr'][:,0]=[finish.get(col,0)for col in colors]
        op=np.array(ids,'u4');gl=np.array(alpha,'u4')
        if baked:bake(v,op,14)
        write(name+'-0',v,op,gl)
        if lod:
            xyz=np.ascontiguousarray(buf)
            for i,n in [(1,12000),(2,1900)]:write(name+'-'+str(i),v,reduced(op,xyz,n),reduced(gl,xyz,n//10))
        if hit:
            hit=np.array(hit,'u4')
            use=np.zeros(len(pts),bool);use[hit]=1
            tris=(np.cumsum(use,dtype=np.uint32)[hit]-1).reshape(-1,3)
            xyz=buf[use].copy()
            a,b,d=xyz[tris].transpose(1,0,2);tris=tris[np.linalg.norm(np.cross(b-a,d-a),axis=1)>1e-7]
            with open(ROOT/(name+'.hull'),'wb') as f:
                f.write(struct.pack('ii',len(xyz),tris.size))
                xyz.tofile(f);tris.tofile(f)
        return len(hit)>0
