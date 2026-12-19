"""The rescue stair. Each straight run has a landing and a load path into rock."""
from math import ceil
import numpy as np
from fabric import ash, sand, milk, chalk, tone
from roads import links, road, height
from rift_masonry import Work, heading, pier, vault, handrail, beacon, fascia, panel, bronze, tufa, marl

# X, floor level, Z. The lower service road approaches the Refuge from the west.
RIM=[
    (672,504.18,256),(691,504.23,237),(704,500.89,228),(754,488,213),
    (810,467,201),(834,456,181),(864,449,137),(899,445,110),(928,442.18,88)]
# Turn back over the nose rather than carrying the first flights down the
# deepest line in the valley. The last two landings turn toward the cascade.
DESCENT=[
    RIM[-1],(899,452,68),(878,462.3,49),(870,462.3,38),(880,456,26),
    (918,442,18),(946,429,1),(978,411,-29),(1015,394,-44),
    (1059,373,-61),(1105,352,-77),(1145,334,-86),(1188,313,-94),
    (1233,293,-104),(1289,267,-120),(1326,250,-138),
    (1372,225,-187),(1390,215,-219),(1427,207,-238),(1485,191.18,-241),
    (1522,191.18,-246),(1568,191.13,-256)]


def route(points,half,landings=True):
    """Trim flat arrivals into flights and reserve smooth capsule support."""
    line=np.array(points,float)
    lengths=np.linalg.norm(np.diff(line[:,[0,2]],axis=0),axis=1)
    tangents=np.diff(line[:,[0,2]],axis=0)/lengths[:,None]
    right=tangents[:,::-1]*[1,-1]
    corners=np.vstack((right[0],right[1:]+right[:-1],right[-1]))
    corners/=np.sum(corners*np.vstack((right,right[-1])),axis=1)[:,None]
    profile=[]
    for j,(p,q,d) in enumerate(zip(line,line[1:],lengths)):
        end=min(d*.095,1.48) if landings else 0
        if not j:profile.append((*p,*corners[j]))
        for s in np.linspace(end,d-end,ceil((d-2*end)/2.32)+1):
            if not end and (s==0 or s==d):continue
            x,y,z=p+s/d*(q-p)
            y=p[1]+(s-end)/(d-2*end)*(q[1]-p[1])
            rx,rz=right[j]
            y=max(y,max(height(x+rx*u,z+rz*u) for u in (-half,0,half))+.14)
            profile.append((x,y,z,rx,rz))
        profile.append((*q,*corners[j+1]))
    p=np.array(profile)
    for seq in (range(1,len(p)),range(len(p)-2,-1,-1)):
        for i in seq:
            k=i-seq.step
            p[i,1]=max(p[i,1],p[k,1]-.56*np.linalg.norm(p[i,[0,2]]-p[k,[0,2]]))
    return p


def piers(f,a,b):
    x,y,z=a
    u,v,w=b
    d=np.hypot(u-x,w-z)
    turn=heading(u-x,w-z)
    f.frame((x+u)/2,0,(z+w)/2,turn)
    def bed(t,side=0):
        return height(x+(u-x)*t+side*(w-z)/d,z+(w-z)*t-side*(u-x)/d)
    def floor(t):
        return y+t*(v-y)
    clearance=max(floor(t)-bed(t)for t in np.linspace(0,1,13))
    n=max(1,round(d/13))
    pitch=d/n
    top=min(y,v)-.59*pitch-1.75
    wet=top<257
    if clearance<9:
        # A revetment follows the actual shelf, including where it re-emerges.
        for j in range(n*2):
            t=(j+.5)/(n*2)
            low=min(bed(t,k)for k in (-2.3,0,2.3))-.94
            h=min(floor(t-.25/n),floor(t+.25/n))-low-.85
            if h>.2:
                f.box(d*(t-.5),low+h/2,0,pitch*.52,h,4.53,tufa,True)
        return
    # The vaulted flights sit on a near-level continuous sill. Where the rock
    # falls away, pair several flights over a single, broader lower bay.
    base_depth=7.3 if clearance>54 else 5.91
    for j in range(n):
        left=pitch*j-d/2
        a0,b0=floor(j/n),floor((j+1)/n)
        spring=min(a0,b0)-pitch*.59-1.65
        crown=min(a0,b0)-1.43
        vault(f,left+pitch/2,spring,0,pitch,4.51,crown,wet=wet,slim=True)
        # Small triangular spandrels reach the soffit beneath each pitched stair.
        face=[(left,crown-.06),(left+pitch,crown-.06),
              (left+pitch,b0-.89),(left,a0-.89)]
        fascia(f,face,0,4.34,ash)
    for j in range(n+1):
        t=j/n
        roof=floor(t)-pitch*.59-1.65
        floor_y=top if clearance>=36 else min(bed(t,k)for k in (-2.4,0,2.4))-1.74
        # Join adjacent semicircular arches where their springs differ in height.
        shoulder=min(floor(max(0,t-1/n)),floor(t),floor(min(1,t+1/n)))-pitch*.59-1.67
        low=min(shoulder,floor_y) if clearance>=36 else floor_y
        cap=max(roof,shoulder+.6)
        pier(f,d*(t-.5),0,low,cap,pitch*.2,4.65,wet)
    if clearance<36:return
    bays=max(1,round(d/37))
    span=d/bays
    nlevels=2 if clearance>72 else 1
    for level in range(nlevels):
        ledge=top-level*max(25,.94*span)
        depth=base_depth+1.83*level
        for j in range(bays):
            middle=span*(j+.5)-d/2
            if bed((j+.5)/bays)>ledge+1:continue
            spring=ledge-span*.49-.67
            vault(f,middle,spring,0,span,depth,ledge,jamb=.245,wet=wet or level>0)
            f.box(middle,ledge-.49,0,span,.33,depth+.49,milk,False)
            if level==0 and span>25:
                panel(f,middle,spring+span*.437,-depth/2-.31,.61)
                if wet or j==0:
                    f.item('BellwallIvy',middle-span*.42,ledge,-depth*.5-.3,3.4,far=290)
                    f.item('BellwallIvy',middle-span*.37,ledge,-depth*.5-.3,2.3,far=230)
    for j in range(bays+1):
        t=j/bays
        wi=min(11,max(5.4,span*.245))
        floor_y=min(bed(t,k)for k in (-4.8,0,4.8))-2.68
        pier(f,d*(t-.5),0,floor_y,top,wi,base_depth+.72,wet)
        if floor_y<top-37:
            # Flared upstream spur and a stepped downstream cutwater.
            for sign in (-1,1):
                for i in range(3):
                    reach=(top-floor_y)*(.78-i*.18)
                    f.box(d*(t-.5),floor_y+reach/2,sign*(base_depth*.5+.52+i*.62),
                          wi*(.61-.12*i),reach,1.2,marl if i else tufa,False)


def crossing(key,controls,half,site):
    origin=controls[len(controls)//2]
    p=route(controls,half)
    links[key]=p[:,:3].tolist()
    road(p[:,[0,2]],round(half*2))
    structure=Work(key+'-Arcades',origin,site)
    for a,b in zip(controls,controls[1:]):
        piers(structure,a,b)
    structure.publish()
    f=Work(key,origin,site)
    # The collider follows a continuous grade. The stone treads are separate
    # to keep the controller stable while climbing or descending at speed.
    def at(i,o,dy=0):
        x,y,z,rx,rz=p[i]
        return x+rx*o,y+dy,z+rz*o
    def lerp(i,t,o,dy=0):
        a,b=at(i,o,dy),at(i+1,o,dy)
        return tuple(u+t*(v-u)for u,v in zip(a,b))
    corners={(x,z)for x,_,z in controls}
    for i in range(len(p)-1):
        x,y,z,rx,rz=p[i]
        u,v,w,_,_=p[i+1]
        top=[at(i,-half),at(i+1,-half),at(i+1,half),at(i,half)]
        f.plate(top,[(a,h-.71,b)for a,h,b in top],tone(sand,f.rng.uniform(.94,1.05)),True)
        dy=v-y
        steps=max(1,ceil(abs(dy)/.18))
        if abs(dy)>.13:
            for j in range(steps):
                t0,t1=j/steps,(j+1)/steps
                level=y+.5*(t0+t1)*dy+.025
                tread=[]
                for t,o in ((t0,-half+.18),(t1,-half+.18),(t1,half-.18),(t0,half-.18)):
                    a,h,b=lerp(i,t,o)
                    tread.append((a,level,b))
                f.plate(tread,[(a,h-.192,b)for a,h,b in tread],tone(chalk,f.rng.uniform(.885,1.025)),False)
        for side in (-1,1):
            h=half*side
            f.beam(at(i,h*.86,-.76),at(i+1,h*.86,-.76),.71,.72,ash)
            f.beam(at(i,h,-.39),at(i+1,h,-.39),.23,.16,milk)
            # Both return rails stop at the edge of the shared refuge landing.
            # Continuing either one through the turn would cut the other flight.
            if i<3 or i>=len(p)-4 or (site=='R3' and x>1541):continue
            handrail(f,at(i,h),at(i+1,h))
            if i and (x,z) in corners:
                beacon(f,*at(i,h),big=(side<0))
            elif i:
                a,k,b=at(i,h)
                f.box(a,k+.49,b,.222,1,.222,ash,True)
                f.box(a,k+.85,b,.25,.047,.25,bronze,False)
            for t in (.33,.66):
                a,k,b=lerp(i,t,h)
                f.box(a,k+.59,b,.068,.711,.068,bronze,False)
    f.publish()


def descent():
    f=Work('R3-Landing',RIM[-1],'R3')
    f.box(928,441.91,88,7.8,.51,7.8,ash,True)
    f.item('HeartRoundel',928,442.19,88,1.09)
    f.publish()
    crossing('R2-R3',RIM,2.2,'R2')
    crossing('R3-R4',DESCENT,2.35,'R3')
