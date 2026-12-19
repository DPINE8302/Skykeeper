"""Older limestone spur, orchard soil, compacted work path and returning walls."""
from yard_forms import *
from math import ceil, exp
from functools import lru_cache

# Socket locations are shared with the grafted apple tree plantings.
APPLE = ((5.83,1.302,-11.49), (8.38,1.335,-5.69),
         (12.60,1.398,-11.43), (14.31,1.422,-6.48))

# Cross sections at the old wall, the stair and the spur. The path beside the
# work bench narrows to single file before turning out onto the picking floor.
SECTIONS = (
    (3.88,-13.067,-4.807,-8.40,1.062),
    (4.43,-13.285,-4.598,-8.40,1.062),
    (5.83,-13.440,-4.397,-8.40,1.062),
    (6.46,-13.443,-4.424,-8.40,1.062),
    (7.32,-13.454,-4.501,-8.42,1.054),
    (8.38,-13.327,-4.555,-8.65,.963),
    (9.56,-13.127,-4.562,-8.96,.814),
    (10.8,-13.414,-4.891,-9.23,.738),
    (12.6,-13.316,-5.004,-9.09,.85),
    (13.4,-13.007,-5.221,-8.91,.974),
    (14.31,-12.787,-5.508,-8.66,1.039),
    (15.22,-12.412,-5.702,-8.58,.94),
    (16.06,-11.927,-6.165,-8.44,.874),
    (16.53,-10.487,-6.803,-8.39,.70),
)


def ease(a, b, value):
    t=min(1.,max(0.,(value-a)/(b-a)))
    return t*t*(3.-2.*t)


def mound(x,z,sx,sz):
    return exp(-(x/sx)**2-(z/sz)**2)


@lru_cache(maxsize=14000)
def path(x):
    # Cubic Hermite reaches carry a gentler curve through the measured plan.
    for i,(a,b) in enumerate(zip(SECTIONS,SECTIONS[1:])):
        if x<=b[0]:
            t=max(0.,(x-a[0])/(b[0]-a[0]))
            p=SECTIONS[max(0,i-1)];q=SECTIONS[min(len(SECTIONS)-1,i+2)]
            def sample(j):
                left=(b[j]-p[j])/(b[0]-p[0])
                right=(q[j]-a[j])/(q[0]-a[0])
                return a[j]+(b[j]-a[j])*t*t*(3.-2.*t)+(b[0]-a[0])*t*(1-t)*((1-t)*left-t*right)
            return sample(3),sample(4)
    return SECTIONS[-1][3:]


@lru_cache(maxsize=100000)
def furrows(x,z):
    """Signed surface, wear, and shaded mulch weight at the tree wells."""
    centre,w=path(x)
    # A soft turn to take a barrow past the grafting bench. The through path
    # disappears into two narrow foot tracks where the pickers separate.
    offset=z-centre
    gate=ease(6.5,7.65,x)
    left=-.135*exp(-((x-8.4)/.78)**2)+.174*exp(-((x-12.02)/.94)**2)
    right=.184*exp(-((x-8.86)/.79)**2)-.174*exp(-((x-11.45)/.61)**2)
    edge=left if offset<0 else right
    width=w+.176*(1-gate)+edge+gate*(.075*sin(3.58*x+1.25*z)+.051*sin(7*x-2.5*z))
    width*=1-.58*ease(12.23,16.5,x)
    gap=width-abs(offset)
    wear=ease(-.47,.46,gap)
    # A path from the bench and one to the trained southern espalier.
    bench=1.18*mound(x-10.32,z+10.16,.725,1.19)
    gateTurn=.92*mound(x-12.985,z+8.10,.722,.92)+.81*mound(x-13.47,z+7.64,.58,.697)
    fall=.015*(x-6.46)
    terrace=1.295+fall
    rill=.012*exp(-((offset+.176)/.26)**2)+.007*exp(-((offset-.276)/.224)**2)
    ripples=.004*sin(3.7*x+z)+.0037*sin(7.8*z-1.74*x)+.0024*sin(7.71*x-10.28*z)
    y=terrace-.021*min(1.,abs(offset)/max(.3,w))**2*ease(6.46,7.32,x)
    y+=gate*((1-wear)*(.043+.018*sin(2*x+z)+.024*sin(.71*x-2.13*z))+ripples-rill)
    wear=max(wear*(1-ease(13.1,16.7,x)),min(1.,bench),min(1.,gateTurn)*.846)
    roots=0.
    for u,v,t in APPLE:
        r2=(x-u)**2+(z-t)**2
        if r2>3.61:continue
        r=sqrt(r2)
        # A shallow watering basin beneath each tree with a bank of humus.
        ring=ease(0,.54,r)*ease(1.48,.54,r)
        y+=.061*ring*(.69+.31*sin(6.3*x+3.2*z))
        y+=(v-y)*ease(.67,0.,r)
        scale=.095*sin(6*z-8*x)+.049*sin(9.48*x-12.32*z)
        roots=max(roots,ease(1.03,.38,r+scale))
    y+=.024*mound(x-8.11,z+10.84,1.29,.421)
    y-=.013*min(1,bench)
    return y,wear,roots


def surface(x,z):
    return furrows(x,z)[0]


def soil(f):
    """One connected terrain patch. Only the planting slopes change colour.

    The wheel rut, banks and tree wells are really modelled. The path material
    interpolates local foot pressure over the shared vertices. No hard strips
    of tan or green polygons meet along either side.
    """
    from craft import ink
    top=ink('#ffffff','footway')
    def normal(x,z):
        s=.021
        return norm((surface(x-s,z)-surface(x+s,z),2*s,surface(x,z-s)-surface(x,z+s)))
    # Keep the top stair clear. Match the heights at the two returns and the
    # old ledge. An unchanging connectivity is needed for a watertight seam.
    rows=[]
    lateral=[(22,24,22),(7,10,8),(3,5,3)][f.level]
    def row(x,l,r):
        z,w=path(x)
        side=1.215 if x<=6.46 else min(1.44,max(.766,1.2*w))
        spans=(l,z-side,z+side,r)
        zz=[]
        for a,b,n in zip(spans,spans[1:],lateral):
            zz.extend(a+(b-a)*j/n for j in range(n))
        zz.append(r)
        return [((x,surface(x,k),k),furrows(x,k)[1:],normal(x,k)) for k in zz]
    for a,b in zip(SECTIONS,SECTIONS[1:]):
        steps=max(1,ceil((b[0]-a[0])/(.112,.341,.69)[f.level]))
        for i in range(steps):
            s=[u+(v-u)*(i/steps) for u,v in zip(a,b)]
            rows.append(row(*s[:3]))
    rows.append(row(*SECTIONS[-1][:3]))
    def sidewall(p,q):
        f.face([p,q,(q[0],-.136,q[2]),(p[0],-.136,p[2])],SHALE,True)
    near=lateral[0];far=near+lateral[1]
    for a,b in zip(rows,rows[1:]):
        for j in range(len(a)-1):
            if a[0][0][0]<6.46 and near<=j<far:continue
            corners=[a[j],a[j+1],b[j+1],b[j]]
            pts,uv,ns=zip(*corners)
            f.face(list(pts),top,True,uv=uv,normals=ns)
        sidewall(a[0][0],b[0][0])
        sidewall(b[-1][0],a[-1][0])
    for i in (0,-1):
        a=rows[i]
        for j in range(len(a)-1):
            if not i and near<=j<far:continue
            p,q=a[j][0],a[j+1][0]
            sidewall(p,q) if i else sidewall(q,p)


def returns(f):
    """Different building campaigns meet at the first natural outcrops."""
    rng=Random('Ledge • returns')
    for poly in ([(3.741,-12.993),(4.64,-13.462),(7.55,-13.586),(9.497,-13.221)],
                 [(3.98,-4.729),(5.87,-4.303),(8.36,-4.451),(9.52,-4.421)]):
        for k,((x,z),(u,v)) in enumerate(zip(poly,poly[1:])):
            length=hypot(u-x,v-z)
            yaw=degrees(atan2(z-v,u-x))
            mid=.5*(u+x)
            y=1.519 if k==0 else 1.528+.015*(mid-6.46)
            f.box(mid,.5*y-.098,.5*(z+v),length+.058,y+.124,.422,LIME if f.level<2 else HONEY,False,yaw)
            f.box(mid,.5*y-.08,.5*(z+v),length+.134,y+.16,.49,None,True,yaw)
            if f.level==2:continue
            levels=[-.11,.182,.442,.668,.964,1.161,y-.176,y]
            for j,(a,b) in enumerate(zip(levels,levels[1:])):
                caps=j==6
                breaks=split(-.026,length+.026,.753 if j%2 else .576,rng,.216)
                for left,right in zip(breaks,breaks[1:]):
                    t=.5*(left+right)/length
                    c=tone(rng.choice(MASON) if j>1 else WEATHER,rng.uniform(.915,1.03))
                    ashlar(f,x+(u-x)*t,(a+b)*.5,z+(v-z)*t,right-left-.012,b-a-.012,
                           .59 if caps else rng.uniform(.467,.539),c,.017,.138,yaw)


def bedrock(f,x,y,z,w,h,d,yaw,rng,col=ROCK,solid=False):
    """A limestone block parting along the same dipping bedding as its neighbours."""
    a=pi*yaw/180
    ca,sa=cos(a),sin(a)
    def pt(u,v,r):
        xx=u*w*ca+v*d*sa
        zz=v*d*ca-u*w*sa
        return x+xx,y+h*r+.138*xx+.09*zz,z+zz
    pts=[(-.51,-.234),(-.435,.291),(-.114,.50),(.342,.416),
         (.521,.037),(.423,-.339),(.178,-.483),(-.328,-.427)]
    if f.level==2 or w<.175:pts=pts[::2]+[pts[-1]]
    base=[];rim=[];top=[]
    for u,v in pts:
        s=rng.uniform(.89,1.046)
        r=s*rng.uniform(.744,.986)
        base.append(pt(u*s,v*s,-.122))
        rim.append(pt(u*r,v*r,rng.uniform(.654,.916)))
        top.append(pt(u*r*.842+.04,v*r*.83-.046,rng.uniform(.945,1.003)))
    if f.level==2:
        f.plate(top,base,col,False,False)
    else:
        for j in range(len(pts)):
            c=tone(col,rng.uniform(.89,1.04))
            f.face([base[j-1],base[j],rim[j],rim[j-1]],c,False)
            f.face([rim[j-1],rim[j],top[j],top[j-1]],tone(c,1.058),False)
    f.face(top,tone(col,1.046),False)
    if solid:
        f.plate(top,base,None,True,False)
        f.face(top,None,True)


def shelf(f,x,y,z,w,h,d,a,rng,col):
    """Limestone beds over a recessive seam. The terrace exploits a joint scarp."""
    strike=a*pi/180
    # Narrower at the weathered top. One to three open beds on a common dip.
    cuts=[(0.,1.)]
    if f.level==0:
        j=rng.uniform(.245,.52)
        cuts=[(0,j),(j-.028,1.)]
        if rng.random()<.65:
            k=rng.uniform(.643,.77)
            cuts=[(0,j),(j-.028,k),(k-.032,1.)]
    outline=[(-.49,-.26),(-.397,.405),(-.19,.5),(.263,.477),(.511,.251),
             (.508,-.097),(.232,-.458),(-.191,-.446)]
    # Some rock edges run back into the soil farther than the exposed wall.
    extent=[rng.uniform(.774,1.104) for p in outline]
    def position(index,scale,level,xoff,zoff,dh):
        u,v=outline[index]
        s=extent[index]*scale*(1.-.18*level)
        dx=s*(u*w*cos(strike)+v*d*sin(strike))+xoff
        dz=s*(v*d*cos(strike)-u*w*sin(strike))+zoff
        return (min(x+dx,17.776),y+h*level+.16*dx+.081*dz+dh,
                min(-3.555,max(-14.458,z+dz)))
    for i,(lo,hi) in enumerate(cuts):
        first=not i
        last=i==len(cuts)-1
        xx=rng.uniform(-.075,.03)
        zz=rng.uniform(-.06,.06)
        hue=tone(col,1 if last else .917 if first else .954)
        planes=[]
        for offset,mult,jitter in ((lo-(.142 if first else 0),1.012,.019),
                (lo+(hi-lo)*.16,1.14 if first else 1.041,.048),
                (hi-(hi-lo)*.19,1.00 if last else 1.066,.092),
                (hi,.83 if last else .96,.042)):
            p=[position(j,mult*rng.uniform(.912,1.048),offset,xx,zz,rng.uniform(-jitter,jitter))
               for j in range(len(outline))]
            planes.append(p)
        for k,(bottom,top) in enumerate(zip(planes,planes[1:])):
            for j in range(len(top)):
                a,b,c,dv=bottom[j-1],bottom[j],top[j],top[j-1]
                tint=tone(hue,1 if k else .89)
                f.face([a,b,c],tint,False)
                f.face([a,c,dv],tint,False)
        f.face(planes[-1],hue,False)
        if not first:
            f.face(planes[0][::-1],tone(hue,.782),False)
        if last:
            foot=[(s,-.15,t) for s,b,t in planes[0]]
            f.plate(planes[-1],foot,None,True,True)


def spur(f):
    rng=Random('L1 • Talus')
    # (centre, bed, exposed size, joint strike). Buttresses below, broken flags
    # above. The upper beds appear between the soil and retaining masonry.
    ribs=[
        (9.90,-.122,-13.26,1.644,1.57,1.10,7),
        (10.85,-.145,-13.27,1.48,1.77,1.37,-16),
        (11.60,-.09,-13.31,1.42,1.49,1.54,-21),
        (12.69,-.061,-13.35,1.91,1.66,1.53,13),
        (13.67,-.084,-13.13,1.85,2.01,1.40,-9),
        (14.66,-.072,-12.85,1.72,1.77,1.78,-19),
        (15.61,-.09,-12.50,1.43,1.53,1.69,-17),
        (16.41,-.1,-11.65,1.72,1.65,1.59,5),
        (16.60,-.1,-10.58,1.79,1.82,1.85,-6),
        (16.82,-.12,-9.74,1.42,1.59,1.49,-14),
        (16.74,-.1,-8.56,1.54,1.67,1.74,21),
        (16.741,-.1,-7.54,1.48,1.96,1.69,4),
        (16.46,-.13,-6.42,1.60,2.11,1.92,-14),
        (15.62,-.07,-5.91,1.63,1.77,1.44,-16),
        (14.59,-.09,-5.43,1.72,1.62,1.08,-7),
        (13.33,-.08,-5.02,1.94,1.84,1.21,1),
        (12.54,-.11,-4.91,1.52,1.71,1.59,3),
        (11.62,-.09,-4.67,1.34,1.62,1.52,1),
        (10.35,-.06,-4.79,2.16,1.76,1.23,17),
        (9.42,-.1,-4.61,1.33,1.60,1.18,-6),
    ]
    for i,(x,y,z,w,h,d,a) in enumerate(ribs):
        if f.level==2:
            bedrock(f,x,y,z,w,h,d,a,rng,ROCK,False)
        else:
            shelf(f,x,y,z,w,h,d,a,rng,rng.choice((ROCK,ROCK,WEATHER)))
        if f.level==2:continue
        # Small blocks follow the same dip, with open fissures filled by finer scree.
        sx=min(17.135,x+(.456 if 7<=i<=13 else -.10))
        sz=max(-13.944,min(-3.975,z+(-.41 if i<8 else .3)))
        bedrock(f,sx,-.11,sz,w*.553,h*(.278+.269*(i%3)/3),d*.511,a+6,rng,tone(ROCK,.854),True)
        if i in (2,3,6,8,9,14,15,18):
            bedrock(f,x-.114,y+.89,z+.04,w*.838,h*.513,d*.907,a-4,rng,ROCK,True)
        if f.level:continue
        for j in range(10):
            u=min(17.57,sx+rng.uniform(-.56,.61))
            v=max(-14.306,min(-3.695,sz+rng.uniform(-.57,.60)))
            r=rng.uniform(.063,.348)
            bedrock(f,u,-.026,v,r,r*rng.uniform(.315,.689),r*.798,a+9*j,rng,rng.choice((ROCK,WEATHER,SHALE)))


def inlet(f):
    """Silt trap directly upslope of the wall scupper, kept clear of fallen fruit."""
    x,z=4.518,-11.6
    y=surface(x,z)+.027
    f.box(x,y,z,.51,.072,.497,IRON,False)
    if f.level:return
    for s in (-1,1):
        ashlar(f,x+s*.299,y+.029,z,.103,.063,.69,WEATHER,.013,.048)
        ashlar(f,x,y+.029,z+s*.30,.498,.063,.093,WEATHER,.013,.048)
        ashlar(f,x+s*.203,y+.054,z,.041,.044,.444,IRON,.003,0)
    for j in range(-3,4):
        ashlar(f,x,y+.05,z+.061*j,.405,.043,.029,IRON,.004,0)
    for i in (-1,1):
        for j in (-1,1):
            ellipsoid(f,(x+i*.203,y+.078,z+j*.183),.013,.008,.013,BRASS,6,3)


def landing(f):
    """Surviving paving from the wall to the fruit press. Thin casualties
    disappear under the path. Whole stones still span the head of the steps.
    """
    if f.level==2:return
    rng=Random('The heel and the barrow')
    slate=ink('#ad9379','rubble')
    old=ink('#ba9d80','ashlar')
    pale=ink('#c8b898','ashlar')
    warm=ink('#c9a36f','ashlar')
    ledge=ink('#937a64','rubble')
    def slab(a,b,l,r,c,base=.025,angle=0.,age=.34):
        x,z=(a+b)/2,(l+r)/2
        w,d=(b-a)/2,(r-l)/2
        void=min(w,d)
        cham=void*(.165+.41*age)
        corners=[]
        for u,t in ((-1,1),(1,1),(1,-1),(-1,-1)):
            # Tide-worn corners, tilted edges, occasional lost shoulder.
            q=cham*rng.uniform(.62,1.23)
            h=cham*rng.uniform(.63,1.25)
            if rng.random()<age*.16:q*=1.39
            if u*t>0:pairs=[(w-q,d),(w,d-h)]
            else:pairs=[(w,d-h),(w-q,d)]
            for along,across in pairs:
                i=u*(along-rng.uniform(.0,.018)*age)
                j=t*(across-rng.uniform(.0,.019)*age)
                corners.append((x+i*cos(angle)+j*sin(angle),z+j*cos(angle)-i*sin(angle)))
        top=surface(x,z)+base
        if f.level==1:
            f.face([(u,top+(u-x)*.015,v)for u,v in corners],c,False)
        else:
            flag(f,corners,top,.084,min(.014,.076*void),c,rng.uniform(-.018,.037))
    # Stagger the bond. Two rows of cut paving turn into a single surviving
    # spine and a string of slates set where the rainwater used to run.
    for a,b,l,r,c,dy,rot,age in [
        (6.456,6.957,-9.492,-9.075,HONEY,.023,-.009,.15),
        (6.459,6.978,-9.05,-8.428,BONE,.021,.006,.23),
        (6.462,6.931,-8.41,-7.914,BUTTER,.026,-.005,.26),
        (6.467,6.94,-7.89,-7.357,old,.019,-.027,.31),
        (6.976,7.413,-9.396,-8.851,pale,.027,-.034,.382),
        (6.994,7.444,-8.836,-8.273,old,.018,-.022,.451),
        (6.968,7.399,-8.251,-7.569,HONEY,.019,.024,.352),
        (7.465,7.886,-9.286,-8.972,slate,.011,.097,.63),
        (7.487,7.983,-8.938,-8.433,pale,.025,.023,.51),
        (7.488,7.823,-8.385,-7.957,warm,.021,.075,.68),
        (7.5,7.761,-7.907,-7.628,ledge,.007,.047,.94),
        (8.042,8.518,-9.022,-8.583,old,.025,.056,.66),
        (7.883,8.376,-8.382,-7.956,slate,.017,-.071,.62),
        (8.449,8.787,-8.478,-8.106,old,.012,.185,.97),
        (8.532,8.908,-9.429,-9.114,ledge,.012,.128,.952),
        (8.916,9.264,-9.094,-8.676,slate,.018,.113,.92),
        (9.538,9.781,-9.614,-9.36,pale,.012,.251,.996),
        (10.05,10.238,-9.485,-9.311,old,.009,-.221,.89),
        (11.198,11.414,-8.827,-8.621,ledge,.012,.122,.98),
        (11.866,12.099,-9.691,-9.474,slate,.014,-.144,.82)]:
        slab(a,b,l,r,c,dy,rot,age)
    if f.level:return
    # Windrows, not a stippled outline: a rut by the steps, clods beside
    # the table and a loose fan of small stones washed out from the ledge.
    for x,z,spread,angle,n,radius in [
        (7.69,-9.44,.39,.22,23,.076),(8.154,-7.78,.36,-.47,16,.039),
        (8.96,-8.38,.36,.36,17,.046),(9.719,-8.36,.233,.16,13,.061),
        (9.32,-9.738,.31,.34,9,.086),(10.312,-9.692,.35,-.29,14,.055),
        (11.046,-8.726,.29,-.065,20,.073),(11.962,-9.791,.394,-.12,16,.064),
        (12.472,-8.462,.483,-.526,14,.082),(13.638,-9.291,.436,-.97,12,.079),
        (14.028,-8.39,.56,.21,9,.069),(14.851,-9.182,.33,-.591,24,.117),
        (15.267,-8.226,.42,-.865,21,.148)]:
        for _ in range(n):
            t=rng.gauss(0,.71)*spread
            u=x+t*cos(angle)
            v=z+t*sin(angle)+rng.gauss(0,.113)
            if u<7.5 or u>15.98:continue
            w=radius*rng.uniform(.27,1.2)
            base=surface(u,v)
            bedrock(f,u,base-.18*w,v,w,.387*w,w*.835,rng.uniform(-22,185),
                rng,rng.choice((old,SILT,slate,WEATHER,pale)))
    # Below each tree the first woody roots break the soil. Ends are buried,
    # with thin bark ridges disappearing into the bank.
    bark=ink('#71462b','bark')
    bark2=ink('#885332','bark')
    for j,(x,y,z) in enumerate(APPLE):
        for i in range(6):
            t=(i/6+j*.27)*tau+rng.uniform(-.34,.34)
            length=rng.uniform(.672,1.338)
            r=rng.uniform(.056,.091)
            def p(d,h,offset=0):
                a=x+d*length*cos(t)+offset*sin(t)
                b=z+d*length*sin(t)-offset*cos(t)
                return a,surface(a,b)+h,b
            pts=[p(.016,.19),p(.226,.061),p(.461,.009,.064),
                 p(.754,.013,-.032),p(1.,-.063,.083)]
            tube(f,pts,r,bark if i%2 else bark2,7,end=.014)
            if i%2==0:tube(f,[pts[2],p(.651,.013,.199),p(.8,-.036,.309)],.036,bark,6,end=.009)
    litter(f,rng)


def litter(f,rng):
    """Little folded apple leaves are trapped on the lee side of the bend."""
    dyes=[ink(hex,'moss') for hex in ('#9d952f','#a7a333','#b18630','#d99c2d','#8b9933','#806726')]
    for x,z,n,s in [(7.345,-9.482,9,.25),(8.28,-7.58,11,.32),(9.827,-8.114,6,.3),
                    (11.64,-10.26,9,.31),(12.88,-9.75,14,.47),(14.28,-7.951,10,.257)]:
        for _ in range(n):
            u=x+rng.gauss(0,s);v=z+rng.gauss(0,s*.51)
            size=rng.uniform(.064,.138)
            a=rng.uniform(-3.14,3.14)
            def point(t,w,h):
                i=u+size*(t*cos(a)+w*sin(a))
                j=v+size*(t*sin(a)-w*cos(a))
                return i,surface(i,j)+.004+h*size,j
            head=point(.546,0,.102);tail=point(-.452,0,.06);bend=point(-.064,.01,.016)
            colour=rng.choice(dyes)
            for k in (-1,1):
                l=point(-.209,.17*k,.112)
                r=point(.104,.204*k,.099)
                f.face([head,r,bend][::k],colour,False)
                f.face([bend,r,l][::k],tone(colour,.956),False)
                f.face([bend,l,tail][::k],colour,False)


def terrace(f):
    soil(f)
    returns(f)
    spur(f)
    landing(f)
    inlet(f)
