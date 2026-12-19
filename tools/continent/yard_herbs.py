"""Edible and flowering beds around the graft nursery, raised from the actual soil."""
from yard_forms import *
from yard_plot import APPLE, path, surface, bedrock
from yard_fruit import leaf

GREENS=('#417d30','#7cab2e','#398648','#5c8c26','#94af2a','#76b23e')
IVY=('#599530','#256d3d','#71a526','#89af2d','#347b40')
SAGE=('#388d69','#58a978','#96bc70','#278955','#4b8b49')
MARGUERITE=('#fffcee','#fffdf6','#ffedd2','#fff7e3')
RUDDBECKIA=('#ffbf17','#ef9312','#ffe149','#ffcf30')
VIOLET=('#8151bf','#b971e6','#a15bcb','#d0b3fa')
STEM='#397b32'
POLLEN='#eca217'


def blade(f,a,b,w,droop,c):
    x,y,z=diff(b,a)
    n=norm((-z,0,x))
    m=add(mix(a,b,.526),(0,droop,0))
    l,r=add(m,mul(n,w)),add(m,mul(n,-w))
    if f.level:
        f.face([a,l,b,r],c,False,normals=[(0,1,0)]*4)
    else:
        # Diverging blade bases let the folds catch light on both sides.
        shoulder=add(mix(a,m,.476),(0,droop*.304,0))
        x0,x1=add(shoulder,mul(n,.667*w)),diff(shoulder,mul(n,.667*w))
        f.face([a,x0,x1],tone(c,.727),False)
        f.face([x0,l,r,x1],tone(c,.914),False)
        f.face([l,b,r],c,False)


def tuft(f,p,size,rng,palette=GREENS,tall=False):
    n=(17,7,3)[f.level] if tall else (14,5,3)[f.level]
    for j in range(n):
        a=rng.uniform(0,tau)
        l=size*rng.uniform(.47,1.1)
        w=size*rng.uniform(.029,.060)*(1 if not f.level else 1.57)
        base=add(p,(l*.257*cos(a),0,l*.257*sin(a)))
        q=l*(.491 if tall else .853)
        tip=add(p,(q*cos(a),l*rng.uniform(.61,1.201) if tall else l*rng.uniform(.22,.807),q*sin(a)))
        blade(f,base,tip,w,l*rng.uniform(.092,.237),rng.choice(palette))


def flower(f,p,size,c,rng):
    t=rng.uniform(-1.,1.)
    axis=norm((rng.uniform(-.68,.107),1,t))
    s=norm(cross((0,0,1),axis))
    v=cross(axis,s)
    if f.level:
        n=7
        f.face([add(p,mul(add(mul(s,cos(i*tau/n)),mul(v,sin(i*tau/n))),size)) for i in range(n)],
               c[0],False)
        return
    n=rng.randrange(8,12)
    for j in range(n):
        a=tau*j/n
        u=add(mul(s,cos(a)),mul(v,sin(a)))
        b=mul(cross(axis,u),size*.154)
        r=size*rng.uniform(.849,1.14)
        mid=add(p,mul(u,r*.68))
        end=add(add(p,mul(u,r*.976)),mul(axis,r*rng.uniform(-.196,.15)))
        c0=rng.choice(c)
        f.face([p,add(mid,mul(b,-1)),diff(end,mul(b,.621)),add(end,mul(b,.621)),add(mid,b)],c0,False)
    base=POLLEN if c==MARGUERITE else '#9e4715'
    ellipsoid(f,add(p,mul(axis,size*.06)),size*.279,size*.196,size*.277,base,7,3)


def daisies(f,p,size,rng,warm=False,n=6):
    tuft(f,p,size*1.07,rng)
    if f.level==2:return
    count=n if not f.level else max(1,n//2)
    for i in range(count):
        a=rng.uniform(0,tau)
        x,z=cos(a),sin(a)
        h=rng.uniform(.77,1.77)*size
        q=rng.uniform(.182,1.04)*size
        tip=add(p,(x*q,h,z*q))
        mid=add(p,(x*q*.26,.55*h,z*q*.26))
        if not f.level:
            tube(f,[p,mid,tip],.0031,STEM,3,end=.0019)
            lt=add(mid,(z*.069,.032,-x*.069))
            leaf(f,mid,lt,.009,.012,rng.choice(IVY))
        else:
            v=(.004,0,.003)
            f.face([p,tip,add(tip,v),add(p,v)],STEM,False)
        flower(f,tip,rng.uniform(.12,.201)*size,RUDDBECKIA if warm else MARGUERITE,rng)


def lavender(f,p,h,rng):
    tuft(f,p,h*.583,rng,SAGE,True)
    if f.level==2:return
    count=9 if not f.level else 4
    for j in range(count):
        a=tau*j/count+rng.uniform(-.23,.208)
        dx,dz=h*cos(a),h*sin(a)
        height=h*rng.uniform(.739,1.212)
        tip=add(p,(dx*.254,height,dz*.254))
        if f.level:
            tube(f,[mix(p,tip,.31),tip],.018,rng.choice(VIOLET),3,end=.003)
            continue
        tube(f,[p,tip],.0036,'#64884a',3,end=.0021)
        leaf(f,mix(p,tip,.425),add(mix(p,tip,.425),(dz*.131,.117,-dx*.131)),.01,.012,rng.choice(SAGE))
        # The small bracts are paired at successive nodes. Flowers open from
        # the base of the spike, leaving the topmost buds paler and smaller.
        for k in range(5):
            r=h*(.037-.00261*k)
            pos=mix(p,tip,.752+.063*k)
            col=VIOLET[3] if k==4 else rng.choice(VIOLET[:3])
            # One outward-facing pair of flowers at each node. Successive
            # pairs spiral around the stalk instead of presenting a flat card.
            for s in (-1,1):
                angle=a+k*1.571
                off=mul((sin(angle),.472*s,cos(angle)),s*.514*r)
                ellipsoid(f,add(pos,off),r*.592,r*1.174,r*.671,col,4,3)


def ivy(f,root,length,rng):
    """A rooted runner over the return, with lobed leaves turning towards the street."""
    x,y,z=root
    lip=x-.769
    # Behind coping, across its top and down through two open joints.
    points=[root,(x-.093,y+.21,z-.034),(x-.184,1.574,z+.022),
            (x-.376,1.556,z-.032),(x-.614,1.571,z-.049),(lip,1.539,z-.04)]
    for j in range(1,8):
        points.append((lip-.043-.041*sin(j*.86),1.539-length*j/7,z-.04+.086*sin(j*.72)))
    if not f.level:
        tube(f,points,.009,STEM,5,end=.002)
    for i in range(1,len(points)):
        for sign in (-1,1):
            s=rng.uniform(.067,.107)*min(1.,(len(points)-i)*.375)
            a=mix(points[i-1],points[i],rng.uniform(.26,.927))
            down=(rng.uniform(-.69,-.08),-.793,.457*sign) if i>=6 else (-.904,.26,.612*sign)
            lateral=norm((.16,.18,1.))
            if i<6:lateral=(.268,.06,.931)
            q=add(a,mul(down,s*.784))
            end=add(a,mul(down,s*1.627))
            mid=add(q,(-s*.23,.016,0))
            c=rng.choice(IVY)
            for k in (-1,1):
                horn=add(mix(a,q,.817),mul(lateral,k*.738*s))
                base=add(mix(a,q,.17),mul(lateral,k*.428*s))
                f.face([a,mid,horn,base][::k],tone(c,.846),False)
                f.face([mid,end,horn][::k],c,False)
            if f.level==0 and i%3==0:
                shoot=add(a,(-s*.72,-s*.52,s*sign*1.649))
                leaf(f,a,shoot,.027,s*.481,c)


def edging(f):
    """Shade and collected fines under stonework, away from the trampled tread."""
    rng=Random('Sill and silt')
    # Soil beside the drain, the broken wall toe and either side of the fruit pan.
    groups=[(3.266,-12.856,.177),(3.298,-12.52,.162),(3.214,-12.187,.117),
            (3.299,-11.928,.087),(3.29,-11.235,.117),(3.29,-11.041,.143),
            (3.281,-10.826,.108),(3.355,-6.547,.112),(3.586,-6.307,.099),
            (3.596,-5.571,.173),(3.47,-5.316,.257),(3.381,-5.062,.211),
            (3.625,-4.874,.267),(3.394,-4.598,.201),(3.568,-4.384,.147)]
    for j,(x,z,s) in enumerate(groups):
        bedrock(f,x,-.026,z,s*1.395,.061,s*1.52,14,rng,tone(MOSS,.73))
        p=(x,.001,z)
        if j in (0,4,9,12,13):
            daisies(f,p,s*1.094,rng,j in (4,12),5)
        else:tuft(f,p,s,rng,tall=j%3==0)
        if not f.level:
            for k in range(3):
                u=max(3.172,x+rng.uniform(-.171,.101))
                q=z+rng.uniform(-.199,.172)
                w=rng.uniform(.024,.088)
                bedrock(f,u,-.003,q,w,w*.649,w*1.32,36,rng,rng.choice([GRAVEL,WEATHER,CHINK]))
    for x,z in ((4.178,-12.67),(4.177,-12.412),(4.151,-10.926),(4.464,-5.392),(4.454,-4.968)):
        ivy(f,(x,1.245,z),rng.uniform(.367,.906),rng)
    if f.level:return
    # Pockets of pennywort where the stairs meet the retained soil.
    for j in range(8):
        for s in (-1,1):
            h=.234+.15*j
            x=3.462+.42*j
            if j<2 and s>0:continue
            p=(x,h,-8.4+1.006*s)
            if (j+s)%3 or j in (0,2):
                tuft(f,p,rng.uniform(.046,.123),rng)
            for i in range(5):
                x0=x+rng.uniform(-.236,.017)
                z0=-8.4+rng.uniform(.873,1.045)*s
                w=rng.uniform(.01,.038)
                bedrock(f,x0,h,z0,w,w*.44,w*1.07,17,rng,rng.choice([SILT,WEATHER,GRAVEL]))

def beds(f):
    """Low bands of pollinator plants on the sunny wall and around the root basins."""
    rng=Random('Bright thyme, sage and lavender')
    for j,(x,z,h) in enumerate([
        (4.43,-12.62,.47),(4.40,-12.24,.31),(4.52,-10.81,.501),
        (5.07,-10.43,.38),(5.78,-10.28,.443),(6.26,-10.71,.306),
        (4.722,-6.531,.493),(4.634,-5.660,.431),(4.674,-5.087,.382),
        (5.58,-6.39,.364),(6.18,-6.659,.334),(6.521,-5.011,.371),
        (8.77,-10.62,.401),(9.21,-10.641,.485),(9.477,-10.997,.424),
        (10.873,-6.557,.461),(10.435,-6.63,.339),(11.373,-6.427,.336),
        (11.607,-11.891,.479),(12.381,-12.349,.377),
        (14.998,-7.079,.381),(15.527,-7.456,.324),(15.682,-10.173,.372)]):
        p=(x,surface(x,z)-.031,z)
        if j in (0,3,6,7,12,13,17,21):
            lavender(f,p,h*1.372,rng)
        else:
            daisies(f,p,h*.812,rng,j in (4,8,14,16,18,20),5+(j%3))
    if f.level==2:return
    # Interleaved rosettes leave room for picking under each crown.
    for u,y,v in APPLE:
        for j in range(17 if f.level==0 else 8):
            t=j*2.392
            r=rng.uniform(.57,1.28)
            x=u+r*cos(t)
            z=v+r*sin(t)
            if z>-4.683 or z<-12.86 or 13.33<x<15.5 and -11.014<z<-9.93: continue
            c,w=path(x)
            if abs(z-c)<w+.133:continue
            p=(x,surface(x,z)-.039,z)
            tuft(f,p,rng.uniform(.148,.349),rng,SAGE if j%4==0 else GREENS)
    # Long leaves grouped on either side of the winding gravel. The bare
    # pockets beside the landing and work table are intentional foot spaces.
    for a,b,side in ((6.53,8.34,-1),(9.64,12.14,-1),(7.14,9.62,1),
                     (10.83,13.40,1),(14.43,15.74,1)):
        n=round((b-a)/(.136 if not f.level else .28))
        for j in range(n):
            x=a+(b-a)*(j+rng.uniform(.04,.87))/n
            z,w=path(x)
            t=z+side*(w+rng.uniform(.121,.451))
            tuft(f,(x,surface(x,t)-.037,t),rng.uniform(.11,.273),rng)
    # Basal fans spilling from the joints at the foot of the high beds.
    for x,z,h in ((4.585,-13.894,.242),(5.408,-13.886,.313),
                  (7.181,-13.947,.241),(7.604,-13.947,.293),(8.95,-13.731,.43),
                  (10.11,-13.942,.323),(11.96,-14.219,.209),(13.701,-13.944,.277),
                  (14.633,-13.71,.296),(15.857,-13.246,.247),(16.519,-12.528,.361),
                  (17.391,-11.117,.281),(17.473,-9.220,.292),(17.353,-8.79,.329),
                  (17.396,-7.55,.267),(16.946,-5.921,.219),(16.027,-5.029,.364),
                  (14.63,-4.812,.392),(12.114,-4.061,.301),(11.438,-3.949,.38),
                  (9.384,-3.944,.296),(8.744,-4.091,.287),(8.38,-4.049,.232),
                  (6.669,-3.945,.247),(6.303,-3.92,.304),(5.676,-3.959,.289)):
        tuft(f,(x,-.017,z),h,rng,GREENS,True)
        if not f.level:
            tuft(f,(x+.161,-.014,z),h*.742,rng,SAGE)


def root_beds(f):
    """Compost is kept clear of the scions. A few broad leaves escape the bed."""
    rng=Random('Graft rings')
    for i,(x,y,z) in enumerate(APPLE):
        if f.level==2: continue
        radius=(.692,.602,.827,.711)[i]
        n=18 if not f.level else 10
        inner=[];outer=[];toe=[]
        for j in range(n):
            a=tau*j/n
            r=radius*rng.uniform(.89,1.073)
            for ring,d,base in ((inner,.55,.027),(outer,1.,.031),(toe,1.14,-.03)):
                u=x+d*r*cos(a)
                v=z+d*r*sin(a)
                ring.append((u,surface(u,v)+base*rng.uniform(.632,1.17),v))
        for j in range(n):
            c=ink('#8e6038','loam')
            f.face([(x,y,z),inner[j],inner[j-1]],c,False)
            f.face([inner[j-1],inner[j],outer[j],outer[j-1]],tone(c,1.12),False)
            f.face([outer[j-1],outer[j],toe[j],toe[j-1]],ink('#708136','moss'),False)
        if f.level:continue
        for v in (1,4,7,9,13,15):
            a,b=inner[v],outer[v]
            c=mix(a,b,.551)
            tube(f,[mix(a,(x,y+.082,z),.74),a,c,b,diff(toe[v],(0,.028,0))],
                 rng.uniform(.025,.044),ink('#866344','bark'),6,end=.011)
    # A succession of low sage and marjoram rosettes leaves the sight line
    # above the coping free. These are continuous drifts rooted in each bed.
    beds=[(4.69,-12.87,.59,.22),(5.482,-10.442,.75,.271),(4.812,-5.212,.38,.31),
          (5.43,-6.413,.781,.323),(7.152,-6.029,.392,.461),(8.37,-11.681,.62,.642),
          (9.873,-6.422,.644,.822),(11.39,-11.461,.409,.581),
          (11.799,-6.139,.443,.513),(13.358,-7.148,.47,.247),(15.473,-6.975,.479,.289)]
    for x,z,u,v in beds:
        for j in range(9 if not f.level else 3):
            a=j*2.317
            span=rng.uniform(.13,1.)
            x1=x+u*cos(a)*span
            z1=z+v*sin(a)*span
            p=(x1,surface(x1,z1)-.043,z1)
            size=rng.uniform(.122,.249)
            palette=SAGE if j%3==0 else GREENS
            for i in range(11 if not f.level else 4):
                t=a+i*2.382
                h=size*rng.uniform(.56,1.39)
                q=size*rng.uniform(.424,1.151)
                leaf(f,p,add(p,(cos(t)*q,h,sin(t)*q)),size*.237,size*.217,rng.choice(palette))
