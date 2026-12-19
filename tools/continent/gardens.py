"""Civic approaches, working gardens and the tended margins of roads."""
from roads import *
from scipy.spatial import cKDTree

# The centre of each entry axis stays free. Offsets are measured from the
# first riser, across the approach then back toward the street.
def court(id):
    b=entries[id];x,y,z=anchor(b['entrance']);angle=b['yaw'];site=b['site']
    f=Fabric('Court-'+id);rng=f.rng;reg=id[0]
    width,length={'L':(3.4,29),'B':(4,28),'C':(2.6,29),'S':(4.15,43),'M':(4.8,29),'K':(7.2,51),'R':(3.62,23)}[reg]
    def groundAt(u,v):return height(*pos(x,z,angle,u,v))-y
    def add(m,u,v,s=1,turn=0,dist=160,dy=0,move=''):
        a,c=pos(x,z,angle,u,v)
        prop(m,a,height(a,c)+dy,c,angle+turn,s,dist,move)
    def garden(u,v,side):
        palette={'L':['TeaRose','LanternHydrangea','MoorsongLavender','Sunberry','DawnDaisy'],'B':['CrimsonHaw','RoseCushion','AzureAgave','MoorsongLavender'],
                 'C':['WatchFern','CloudAlyssum','WatchFern','AzureAgave','DawnDaisy'],'S':['AmberOat','SunThistle','Goldseed','AmberJuniper','SunSedum'],
                 'M':['Wisteria','LanternHydrangea','MoorsongLavender','EveningLantern','SilverEar'],'K':['PineDrift','Crowberry','Snowbell','SilverEar'],
                 'R':['WatchFern','CatkinWillow','Mycena','DawnDaisy']}[reg]
        for j in range(6):
            m=rng.choice(palette);v1=v+rng.uniform(-1.36,1.36);u1=u+side*rng.uniform(.2,1.8)
            if m in ('CloudAlyssum','Wisteria','RoseCushion','EveningLantern'):m='LanternHydrangea'
            add(m,u1,v1,rng.uniform(.76,1.88),rng.random()*360,90,-.06)
    a,c=pos(x,z,angle,0,-length)
    road([(x,z),(a,c)],int(width*1.9),246 if reg!='C' else 179)
    for side in [-1,1]:
        # Interrupt the edge wall at cross streets, landings and market entrances.
        for j in range(ceil(length/3)):
            v=-j*3-1.87; u=side*width
            if j%7 in (3,4) or (side==-1 and reg=='B'):continue
            g=groundAt(u,v)
            if reg in 'LKMBS':
                span=2.965
                f.box(u,g-.14,v,.66,1.09,span,sand)
                for t in range(3):f.box(u,g+.45,v+t-1,.78,.225,.972,tone(milk,rng.uniform(.87,1.04)),True)
                if j%7 in (0,5):
                    f.box(u,g+.52,v,.81,1.11,.81,ash)
                    f.box(u,g+1.15,v,.94,.21,.94,milk)
                    f.lamp(u,g+1.24,v,1.28)
                if reg in 'MK' and j%7 in (1,2,6):
                    for n in range(4):
                        f.lathe(u,v+n*.74-1.1,[(g+.54,.16),(g+.76,.08),(g+.94,.13),(g+1.12,.098)],milk,8)
                    f.box(u,g+1.18,v,.41,.14,3,milk)
            elif reg=='C':add('MossLip',u,v,rng.uniform(.81,1.68),rng.random()*180)
            garden(u,v,side)
        for j in range(7 if reg=='K' else 4):
            u=(width+2.45+1.15*(j%2))*side;v=-2.75-j*7.63
            if reg in 'LKSM' and not (reg=='L' and side<0 and j==0):add('CrownFir' if reg=='K' else 'SunCypress',u,v,rng.uniform(.74,1.33),rng.random()*360,480,-.17)
        if reg in 'LKMB':
            u=side*(width+1.12);v=-length*.62;g=groundAt(u,v)
            f.box(u,g+.88,v,1.56,2.15,1.29,ash)
            f.box(u,g+.18,v,1.82,.45,1.56,sand)
            f.box(u,g+1.985,v,1.78,.21,1.48,milk)
            f.box(u,g+1.14,v-.651,1.11,1.28,.038,blue,False)
            for i in range(24):
                t=pi*i/12
                f.box(u+.35*sin(t),g+1.15+.35*cos(t),v-.684,.089,.089,.043,gold,False)
            f.box(u,g+1.13,v-.7,.064,1,.03,polish,False)
            f.lamp(u,g+2.08,v,1.36)
    if reg=='L':
        for u,v,name,s in [(-8,-12,'RibbonFig',1.56),(7,-12,'SunOlive',1.77),(12,-23,'BellOak',1.3),(-7,-24,'ArchLinden',1.32),(6,-31,'RibbonFig',1.76),(-14,-18,'PetalCrown',1.6)]:
            add(name,u,v,s,rng.random()*360,355,-.12)
        for m,u,v,t in [('RussetBushel',-2.77,-6,0),('HessianSack',-2.54,-6.96,36),('StoneBench',2.76,-20,94),('SundialSettee',-4.88,-10,74),('OrchardGold',6,-17,12)]:add(m,u,v,1.15,t)
    if reg=='B':
        for j in range(4):
            add('HarborCanopy',-5,-3-j*7,1.28,90);add('QuartermastersCask',-3.76,-5-j*7,1.16)
            add('MerchantsCase',-4.47,-5.5-j*7,1,-6)
        add('BellwakeHoist',14,-12,1.7,-10)
        add('HawserCoil',2.75,-12);add('IndigoSailBolt',2.98,-12.96)
    if reg=='C':
        # The master is deliberately cut at its crown socket. Continue the
        # old tree above the archive without blocking the vestibule below.
        p=b['p'];u,v=pos(p['x'],p['z'],angle,1.1,4.85)
        prop('OldListener',u,p['y']+17.6,v,182,2.45,1650)
        for u,v,h,s in [(-9,18,28,2.8),(13,22,32,2.84),(-17,19,40,2.47),(2,14,51,2.93),(0,7,38,2.8),(19,14,39,2.37),(-23,9,32,1.81)]:
            a,c=pos(x,z,angle,u,v);prop('SunCanopy',a,y+h,c,u*13,s,950)
        for j in range(35):
            side=1 if j%2 else -1
            add(rng.choice(['BlackAlder','BellOak','ArchLinden','KneeCypress','RainWillow']),side*rng.uniform(9,49),rng.uniform(-43,22),rng.uniform(1.3,2.89),rng.random()*360,550,-.4)
        for j in range(23):
            add(rng.choice(['BankRoot','MossLip','WatchFern','SkyRoot']),rng.choice([-1,1])*rng.uniform(5,18),rng.uniform(-25,5),rng.uniform(.7,2.15),rng.random()*360)
    if reg=='S':
        for side,stops in [(-1,[8,24,47,74,110,148]),(1,[17,42,72,106,148])]:
            for j,t in enumerate(stops):
                u=side*(11.6+2.18*j);v=-t
                g=groundAt(u,v)
                for k in range(3):f.box(u,g+.31*k-.21,v,5.7-.56*k,.69,5.7-.56*k,ash)
                f.box(u,g+.99,v,4.3,.71,4.3,blue)
                f.box(u,g+1.45,v,4.68,.26,4.68,milk)
                add('SunspireHeliostat',u,v,2.65,side*-52,750,1.57,'solar')
    if reg=='K':
        for t,w,h,count in [(0,24,15,9),(-16,31,10,7),(-37,41,7.8,7)]:
            for side in [-1,1]:
                u=side*w;g=groundAt(u,t)
                for j in range(count):
                    v=t+j*6
                    f.pillar(u,g-1,v,h+1,.72)
                    if j:
                        f.frame(u,g,v-3,90)
                        f.arc(0,h-2.85,0,2.53,.65,1.09,milk,15)
                        f.frame()
                f.box(u,g+h+.31,t+3*(count-1),2.59,.9,6*count,ash)
                f.box(u,g+h+.89,t+3*(count-1),2.96,.33,6*count,milk)
                if t==0:add('FiveLightsPennon',u,-2,2,0,550,h+.68)
    if reg=='M':
        for side in [-1,1]:
            for j in range(5):
                u=side*8.8;v=-2-j*6.8;g=groundAt(u,v)
                f.pillar(u,g-.5,v,6.2,.42)
                if j:
                    f.frame(u,g,v+3.4,90);f.arc(0,3.21,0,3.04,.51,.89,ash,15);f.frame()
                    f.box(u,g+6.44,v+3.4,1.2,.68,7.1,milk)
                    add('Wisteria',u-side*.46,v+2.46,2.46,90*side,212,6.59)
                if j%2:add('RainWillow',u+side*6,v,1.31,60*j,315,-.12)
    district(f,x,y,z,180,site);places[-1]['yaw']=angle

def points_along_routes():
    rng=random.Random(1967)
    for key,p in links.items():
        if key not in ('L6-L1','L1-L2','L2-L3','L3-L4','L4-L6','B4-B3','B3-B6','C1-C2','C4-C5','C5-C6','S1-S2','S2-S3','S3-S4','S4-S5','M3-M4','Lake circuit','K1-K2','K2-K3','K3-K4','K4-K5','R1-R2'):continue
        reg=key[0]
        for i in range(3,len(p)-4,4):
            x,y,z=p[i];u,_,v=p[i+1]
            if min(hypot(x-a['x'],z-a['z']) for a in sites.values())<39:continue
            a=degrees(atan2(u-x,v-z))
            if reg=='C':
                if i%8==3:
                    s=rng.choice([-1,1])
                    for k in range(3):
                        xx,zz=pos(x,z,a,s*rng.uniform(4,35),rng.uniform(-6,6))
                        if height(xx,zz,stage)>height(xx,zz):continue
                        plant(rng.choice(['BellOak','BlackAlder','ArchLinden','KneeCypress']),xx,zz,rng.random()*180,rng.uniform(1.19,3),550)
            if reg=='L' and i%16==3:
                for s in [-1,1]:
                    for j in range(2 if i%48==3 else 4):
                        xx,zz=pos(x,z,a,s*(6+j*6.23),3.48*s)
                        plant(rng.choice(['OrchardGold','SunOlive','RibbonFig']),xx,zz,rng.random()*360,rng.uniform(.92,1.42),322)
            if reg in 'BKLMS' and i%24==3:
                for s in [-1,1]:
                    u,v=pos(x,z,a,s*(7.33 if reg=='K' else 5.44),0)
                    plant('CrownFir' if reg=='K' else 'SunCypress',u,v,a,rng.uniform(.69,1.15),460)
            if i%20==3:
                u,v=pos(x,z,a,5 if reg=='K' else 3.4,0)
                plant('LanternMilepost',u,v,a,1.21,197)
            for j in range(rng.randrange(1,4)):
                xx,zz=pos(x,z,a,rng.choice([-1,1])*rng.uniform(2.6,5.1),rng.uniform(-3,3))
                plant(rng.choice({'S':['AmberOat','SunThistle','SunSedum'],'C':['WatchFern','Mycena','MossLip'],'K':['PineDrift','SilverEar','Snowbell']}.get(reg,['MoorsongLavender','LanternHydrangea','Sunberry','DawnDaisy'])),xx,zz,rng.random()*360,rng.uniform(.83,1.51),91)

def decorate():
    for id in marks:court(id)
    points_along_routes()
    for id,b in plans.items():
        if id in marks:continue
        x,y,z,a=real(id)
        for m,u,v,t in [('TeaRose',-2.25,-1.31,0),('LanternHydrangea',2.28,-1.34,6),('QuartermastersCask' if id[0]=='B' else 'JuniperJar',-2.73,-2.25,45)]:
            xx,zz=pos(x,z,a,u,v)
            prop(m,xx,y+.065,zz,a+t,1.19,86)
if __name__=='__main__':
    fit();construct(False);build_roads();decorate();finish();save()
