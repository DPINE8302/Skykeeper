"""The last house, L-02. A nursery register built into an old astrolabe.

The porch sightline is 22 degrees to the right of the cottage front.
Watch.Stations uses this local frame with its ordinary Z-axis pivots.
At -42 degrees the sight meets the lantern, at +42 the repeater. The
completed return is a quarter-turn, with the needle over the graft.
"""
from math import acos
from homestead_joinery import *
from yard_forms import ellipsoid, tube

AXLE = 1.39
YAW = -22.
EQUATOR = .234
OBLIQUITY = radians(23.5)
FOIL = ink('#fbd477','brass',rough=.243)
AGED = ink('#9d6231','brass',rough=.436)
EDGE = ink('#edaf4b','brass',rough=.213)
GOLD = ink('#dc8b2a','brass',rough=.368)
SEA = ink('#218788','enamel',rough=.206)
PEARL = ink('#ffedbc','enamel',rough=.227)
INLAY = ink('#15305b','enamel',rough=.374)
ENAMEL = ink('#144789','enamel',rough=.321)
SKY = ink('#347fb0','enamel',rough=.302)
VENT = ink('#462e28','iron')
WALNUT = ink('#804027','oak',grain=(0,0,1))
NUT = ink('#b66833','oak',grain=(0,0,1))


def _turn(f, profile, c, n=40, x=0, y=0):
    """Section of a turned part. The axis points toward the viewer (-Z).
    Profiles run from back to front, with an optional bore at the end.
    """
    unit=[(cos(i*TWOPI/n),-sin(i*TWOPI/n)) for i in range(n)]
    prev=None
    for z,r in profile:
        row=[(x+r*u,y+r*v,z)for u,v in unit]
        if prev:
            for i in range(n):
                f.face((prev[i-1],prev[i],row[i],row[i-1]),c,False)
        prev=row


def _bolt(f,x,y,z,r=.012,c=EDGE,slot=False):
    f.rod((x,y,z+.003),(x,y,z-r*.28),r,c,8,True,.844*r)
    if slot:
        f.rod((x-.511*r,y-.219*r,z-.265*r),(x+.511*r,y+.219*r,z-.265*r),.117*r,VENT,5)


def _twig(f,x,y,s,z,scale,c,juice):
    """Raised central vein and a folded, coloured blade on each side."""
    pts=[(0,0),(.16,.427),(.64,.89),(1.,1.),(.843,.523),(.402,.09)]
    outline=[(x+s*u*scale,y+v*scale,z) for u,v in pts]
    def inside(p):
        return (x+(p[0]-x)*.81+s*.085*scale,y+(p[1]-y)*.81+.084*scale,z-.012*scale)
    lip=[inside(q) for q in outline]
    f.plate(outline,[(u,v,z+.004)for u,v,_ in outline],c,False,False)
    mid=(x+s*.486*scale,y+.506*scale,z-.173*scale)
    for i in range(6):
        f.face((outline[i-1],outline[i],lip[i],lip[i-1])[::s],c,False)
        f.face((lip[i-1],lip[i],mid)[::s],juice,False)
    tube(f,[outline[0],mid,outline[3]],scale*.043,c,5,end=scale*.014)


def _socket(f):
    """Eight stone cramps retain blue ceramic panels below the bronze table."""
    f.cut(0,-.052,0,1.064,.238,.986,RUBBLE,b=.028,ch=.106)
    f.cut(0,.104,0,1.074,.092,1.011,STONE,b=.018,ch=.063)
    f.cut(0,.174,0,1.004,.071,.948,LIGHTSTONE,b=.009,ch=.046)
    with f.mount(0,0,0,22.5):
        f.lathe(0,0,[(.20,.477),(.218,.492),(.267,.487),(.298,.429),
                     (.643,.399),(.684,.421),(.72,.468),(.755,.467)],CREAM,8)
        f.lathe(0,0,[(.235,.493),(.252,.494)],GOLD,8)
        f.lathe(0,0,[(.361,.423),(.643,.411)],BED,8)
    for k in range(8):
        with f.mount(0,0,0,k*45):
            # Split leaf inlaid in a lapis tessellated field.
            f.cut(0,.474,-.384,.245,.352,.034,AGED,b=.005)
            for i in range(3):
                for j in range(4):
                    f.cut((i-1)*.072,.474+(j-1.5)*.078,-.403,
                          .069,.076,.012,(ENAMEL,LAPIS,ENAMEL,INLAY)[(k*2+i*7+j*3)%4],b=.0013)
            u=.149
            f.cut(u,.48,-.374,.059,.377,.076,STONE,b=.011,ch=.031)
            f.cut(u,.632,-.374,.074,.061,.095,CREAM,b=.009,ch=.047)
            f.rod((0,.354,-.417),(0,.517,-.417),.008,EDGE,6)
            for s in (-1,1):
                _twig(f,s*.005,.391,s,-.418,.072,FOIL,EDGE)
            _turn(f,[(-.408,.059),(-.421,.062),(-.428,.052),(-.431,.013)],GOLD,12,y=.523)
            _bolt(f,0,.53,-.431,.028,SEA if k%2 else PEARL)
            _bolt(f,0,.367,-.422,.013)
    f.lathe(0,0,[(.709,.444),(.724,.473),(.75,.477),(.793,.494),
                 (.811,.482),(.815,.012)],STONE,24)
    f.lathe(0,0,[(.812,.449),(.822,.469),(.837,.469),(.848,.443),
                 (.848,.41),(.844,.318),(.849,.278),(.851,.005)],AGED,32)
    f.lathe(0,0,[(.753,.481),(.769,.492),(.78,.485)],GOLD,24)
    f.lathe(0,0,[(.846,.404),(.851,.41),(.857,.407),(.858,.337),
                 (.864,.329),(.862,.012)],ENAMEL,40)
    for i in range(16):
        u=sin(i*pi/8)*.372;v=cos(i*pi/8)*.372
        f.rod((u,.851,v),(u,.872,v),.014,EDGE,6,True,.011)
    f.rod((0,.846,0),(0,.868,0),.022,EDGE,12)
    # The little lamp is left on a turned, recessed rest when the last
    # question has been answered. Its proportions match the porch light.
    f.lathe(0,-.253,[(.852,.108),(.86,.123),(.874,.123),(.882,.115),
                     (.882,.094),(.875,.092),(.868,.091)],EDGE,24)
    f.rod((0,.86,-.253),(0,.87,-.253),.096,AGED,24)
    f.rod((0,.87,-.253),(0,.874,-.253),.061,ENAMEL,16)
    for j in range(4):
        t=(j+.5)*pi/2
        f.rod((.105*cos(t),.876,-.253+.105*sin(t)),
              (.105*cos(t),.886,-.253+.105*sin(t)),.008,FOIL,6)
    # One side of the fork clamps each bearing, leaving the whole face free.
    for s in (-1,1):
        xx=s*.271
        f.cut(xx,.88,.165,.164,.054,.242,AGED,b=.007)
        for z in (.092,.247):
            f.rod((xx,.889,z),(xx,.931,z),.028,EDGE,6)
        a=(xx,.886,.175);b=(.386*s,1.302,.156)
        f.beam(a,b,.099,.149,OILED)
        f.rod((xx,.884,.17),(.372*s,1.303,.157),.056,GOLD,9)
        f.rod((xx,.931,.088),(s*.476,1.331,.08),.021,AGED,9)
        f.rod((xx,.931,.231),(s*.429,1.361,.211),.026,EDGE,9)
        f.rod((s*.426,1.354,.216),(s*.426,1.354,.14),.044,AGED,9,True,.055)
        _bolt(f,s*.426,1.354,.235,.017,EDGE)
        f.rod((s*.398,1.358,.13),(s*.541,1.358,.13),.061,AGED,12,True,.052)
        f.rod((s*.531,1.358,.13),(s*.569,1.358,.13),.047,GOLD,8,True,.032)
    f.cut(0,.87,.242,.392,.049,.131,OAK,b=.009)
    f.cut(0,.928,.242,.274,.089,.114,OLD,b=.011)
    f.cut(0,1.172,.225,.203,.467,.131,OILED,b=.011)
    f.cut(0,1.132,.302,.077,.308,.022,AGED,b=.003)


def _cord(f):
    """Outer pull winds around a grooved drum. Its covered return dives into
    the window sill, keeping the walk between the house and porch unobstructed.
    Origin and yaw below are the survey position of the reader in L-02.
    """
    z0=1.56-.446
    x0=-3.668-(-3.42)
    yaw=radians(YAW)
    X=x0*cos(yaw)-z0*sin(yaw)
    Z=x0*sin(yaw)+z0*cos(yaw)
    with f.mount(X,0,Z,-YAW):
        f.cut(0,.982,-.046,.164,.092,.119,AGED,b=.008)
        f.cut(0,.985,-.091,.116,.055,.057,VENT,b=.009)
        for x in (-.065,.065):_bolt(f,x,.981,-.102,.012)
    _turn(f,[(.395,.012),(.389,.054),(.379,.087),(.368,.088),
             (.357,.068),(.321,.068),(.312,.082),(.305,.081),(.298,.051)],AGED,18,y=1.238)
    f.loop(0,1.238,.339,.083,.012,CORD,28,7)
    _bolt(f,0,1.238,.395,.023,EDGE)
    pts=[(.083,1.238,.34),(.084,1.153,.348),(.086,1.107,.368),(.091,1.077,.401)]
    for j in range(1,16):
        t=j/15
        pts.append((.091+(X-.091)*t,1.077-.092*t-.122*sin(t*pi),.401+(Z-.401)*t))
    tube(f,pts,.011,CORD,8)
    for sign in (-1,1):
        strand=[]
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            for k in range(4):
                u=(i+k/4)*TWOPI/1.62
                x,y,z=(q+(v-q)*k/4 for q,v in zip(a,b))
                strand.append((x+.0088*cos(u)*sign,y+.0088*sin(u)*sign,z))
        tube(f,strand,.0057,CORD if sign==1 else tone(CORD,.844),5)
    # Exposed overhand knot, a second loop and a wooden teardrop.
    end=(-.105,1.115,.359)
    tube(f,[(-.083,1.239,.338),(-.084,1.179,.34),end,(-.125,1.042,.37)],.011,CORD,7)
    f.loop(*end,.018,.007,CORD,12,6)
    f.lathe(-.125,.37,[(.956,.01),(.969,.031),(.997,.028),(1.028,.014),(1.056,.018)],NUT,9)
    f.lathe(-.125,.37,[(.967,.033),(.978,.034)],EDGE,9)


def _plate(f):
    """Bronze mater. The mouldings roll continuously from back to front."""
    f.rod((0,0,.153),(0,0,.094),.476,AGED,64)
    _turn(f,[(.166,.418),(.165,.474),(.153,.501),(.134,.507),
             (.112,.503),(.091,.511),(.064,.508),(.049,.493),
             (.048,.369),(.057,.356),(.089,.354)],GOLD,72)
    f.rod((0,0,.168),(0,0,.15),.418,WALNUT,56)
    f.rod((0,0,.181),(0,0,.154),.127,AGED,24)
    f.rod((0,0,.086),(0,0,.063),.379,INLAY,64)
    for r,z,d,c in ((.494,.046,.008,FOIL),(.48,.046,.003,AGED),
                    (.421,.045,.005,FOIL),(.376,.047,.006,EDGE),
                    (.363,.056,.004,FOIL),(.498,.123,.011,AGED),
                    (.441,.165,.006,EDGE),(.383,.167,.006,GOLD)):
        f.loop(0,0,z,r,d,c,68,6)
    # Enamel perimeter. The marks are cut into 24 gilt-jointed segments.
    for i in range(24):
        a=i*pi/12+.004;b=(i+1)*pi/12-.004
        f.band(0,0,.046,.423,.423,.055,.011,ENAMEL if i%3 else INLAY,4,(a,b))
        t=(a+b)/2
        _bolt(f,.455*cos(t),.455*sin(t),.041,.009,EDGE)
    for j in range(96):
        t=j*pi/48
        u,v=cos(t),sin(t)
        r=.381 if j%4==0 else .389 if j%2==0 else .399
        f.rod((u*r,v*r,.042),(u*.413,v*.413,.042),.0036 if not j%4 else .005,
              VENT if j%4 else INLAY,5)
        if j%8==0:
            _bolt(f,.402*u,.402*v,.172,.018,GOLD,True)
    for j in range(8):
        t=j*pi/4
        _bolt(f,.483*cos(t),.483*sin(t),.047,.012,FOIL,True)
    # The three-lobed crown doubles as the suspension shackle.
    for s in (-1,1):
        f.prism([(0,.447),(.137*s,.47),(.074*s,.554),(0,.568)],.095,.069,AGED)
        f.loop(s*.061,.508,.063,.043,.013,GOLD,16,6)
        ellipsoid(f,(s*.061,.508,.056),.029,.035,.019,ENAMEL)
    f.loop(0,.626,.085,.072,.016,EDGE,24,7)
    f.cut(0,.564,.085,.137,.047,.07,GOLD,b=.009)
    f.rod((-.068,.564,.085),(.068,.564,.085),.017,BRONZE)
    f.seal(0,.516,.046,.044,False)
    # Thin copper strips reinforce the planked back; the central socket
    # threads through the yoke. Neither side of the register is a blank cap.
    for i in range(-3,4):
        x=i*.094;h=sqrt(.371**2-x*x)
        f.cut(x,0,.17,.083,h*2,.014,tone(WALNUT,.91+.11*cos(i*4.17)),b=.0025)
    f.rod((0,0,.147),(0,0,.323),.064,AGED,12)
    f.rod((0,0,.288),(0,0,.331),.077,GOLD,8)
    f.rod((0,0,.311),(0,0,.356),.044,EDGE,10,True,.038)


def _horizon(f):
    """Stereographic altitude arcs on the blue horizon plate. The rete
    moves across this fixed piece, never through the raised sight scales.
    """
    border=.359
    latitude=radians(44)
    for i,alt in enumerate((-11,0,10,20,30,40,50,60,70)):
        a=radians(alt)
        q=EQUATOR/(sin(latitude)+sin(a))
        cy=q*cos(latitude);r=q*cos(a)
        u=(cy*cy+r*r-border*border)/(2*r*cy)
        if u>=1:continue
        sweep=acos(max(-1,u))
        track=[(r*sin(t),cy-r*cos(t),.061) for t in [-sweep+2*j*sweep/34 for j in range(35)]]
        tube(f,track,.0027 if i==1 else .00169,EDGE if i==1 else SKY,4)
    f.loop(0,0,.061,EQUATOR,.0022,EDGE,54,4)
    for a in (pi/2,pi/4,-pi/4,0):
        u,v=.359*cos(a),.359*sin(a)
        f.rod((u,v,.061),(-u,-v,.061),.0026 if a==pi/2 else .0015,SKY,5)
    # Seven points of first light. The central star has a longer south ray.
    for x,y,w in ((.271,.147,.014),(-.137,.261,.022),(.064,.291,.009),
                  (-.262,.116,.012),(-.287,-.071,.016),(-.174,-.173,.011),
                  (.116,-.163,.019),(.201,-.108,.008),(.161,.123,.009)):
        f.prism([(x-w,y),(x,y+w*.319),(x+w,y),(x,y-w*.319)],.055,.004,FOIL)
        f.prism([(x,y+w),(x+w*.291,y),(x,y-w*1.381),(x-w*.291,y)],.054,.005,PEARL)
    for i in range(18):
        t=i*TWOPI/18
        r=.284+.057*sin(i*5.661)
        _bolt(f,r*cos(t),r*sin(t),.061,.005,PEARL)


def _stop(f, angle, symbol):
    a=radians(angle)
    x,y=-.48*sin(a),.48*cos(a)
    with f.mount(x,y,0):
        f.rod((0,0,.089),(0,0,.038),.084,AGED,24,True,.079)
        f.loop(0,0,.043,.077,.009,FOIL,24,6)
        f.rod((0,0,.046),(0,0,.034),.072,ENAMEL,28)
        if symbol=='lamp':
            f.loop(0,.036,.029,.017,.004,FOIL,12,5)
            f.prism([(-.031,.017),(-.017,.031),(.017,.031),(.031,.017)],.027,.009,EDGE)
            f.prism([(-.022,.013),(.022,.013),(.018,-.028),(-.018,-.028)],.028,.007,PEARL)
            for s in (-1,1):
                f.rod((s*.027,.017,.024),(s*.022,-.035,.024),.004,EDGE,5)
            f.cut(0,-.037,.025,.056,.009,.008,GOLD)
            f.cut(0,-.045,.025,.033,.009,.008,FOIL)
        elif symbol=='echo':
            # Two copies of the old split-sun dispatch mark.
            for i,s in enumerate((-1,1)):
                f.loop(.016*s,.012*s,.026-i*.007,.03,.004,FOIL,18,5)
                for k in (-1,1):
                    f.prism([(.016*s+k*.022*cos(a),.012*s+.022*sin(a))
                             for a in [-1.39+2.78*j/10 for j in range(11)]],
                            .026-i*.008,.005,GOLD if i==0 else PEARL)
        else:
            _twig(f,.001,-.027,1,.028,.041,FOIL,SEA)
            _twig(f,-.001,-.027,-1,.028,.041,FOIL,SEA)
            f.rod((0,-.04,.027),(0,.021,.027),.005,EDGE,5)
            ellipsoid(f,(0,.024,.026),.012,.017,.007,FOIL)
    # A gilt triangle on the inward edge marks the precise stop.
    u,v=-sin(a),cos(a)
    f.prism([(.408*u-v*.021,.408*v+u*.021),(.408*u+v*.021,.408*v-u*.021),
             (.367*u,.367*v)],.036,.01,ENAMEL)


def _pointer(f):
    """The hollow sight and hand share one brass casting. No printed text.
    The visible pull is a through-pinned wood crank with a capped spindle.
    """
    for s in (-1,1):
        f.prism([(s*.032,.029),(s*.007,.029),(s*.007,.319),(s*.023,.316)],-.026,.024,GOLD)
        f.prism([(s*.023,.298),(s*.007,.303),(s*.036,.349),(s*.043,.333)],-.026,.023,GOLD)
        f.prism([(s*.031,.316),(s*.011,.297),(s*.023,.332)],-.042,.009,FOIL)
    f.prism([(-.012,.061),(.012,.061),(.005,.316),(-.005,.316)],-.034,.023,PEARL)
    f.loop(0,.356,-.026,.042,.011,GOLD,24,8)
    f.loop(0,.356,-.035,.037,.005,FOIL,24,5)
    f.prism([(-.013,.389),(.013,.389),(0,.432)],-.028,.022,PEARL)
    for s in (-1,1):
        f.rod((s*.024,.382,-.025),(0,.435,-.025),.005,EDGE,6,True,.003)
        _bolt(f,s*.039,.356,-.038,.007,PEARL)
    f.prism([(-.028,-.031),(.028,-.031),(.02,-.201),(-.02,-.201)],-.032,.036,GOLD)
    f.prism([(-.016,-.05),(.016,-.05),(.009,-.171),(-.009,-.171)],-.051,.008,ENAMEL)
    f.rod((0,-.213,.003),(0,-.213,-.088),.056,EDGE,24)
    f.rod((0,-.213,-.057),(0,-.213,-.235),.017,VENT,12)
    _turn(f,[(-.084,.039),(-.094,.047),(-.108,.047),(-.113,.035),
             (-.123,.031),(-.136,.031),(-.18,.041),(-.207,.044),
             (-.221,.041),(-.225,.033)],WALNUT,18,y=-.213)
    for z,r in ((-.105,.048),(-.136,.032),(-.216,.045)):
        f.loop(0,-.213,z,r,.003,EDGE,18,5)
    f.rod((0,-.213,-.22),(0,-.213,-.236),.033,FOIL,14,True,.026)
    _bolt(f,0,-.213,-.238,.016,AGED,True)
    # Centre boss, enamel shade and a garnet which takes the returning light.
    f.rod((0,0,.075),(0,0,-.056),.055,AGED,24)
    _turn(f,[(-.042,.067),(-.051,.078),(-.065,.077),
             (-.072,.062),(-.072,.047),(-.081,.039),(-.083,.027)],EDGE,32)
    f.rod((0,0,-.071),(0,0,-.082),.046,ENAMEL,20)
    f.loop(0,0,-.082,.037,.006,FOIL,22,5)
    ellipsoid(f,(0,0,-.081),.032,.032,.028,SEA,12,5)
    for k in range(6):
        a=k*pi/3
        _bolt(f,.061*cos(a),.061*sin(a),-.072,.008,FOIL)


def _rete(f):
    """Filigree star pointers and offset ecliptic on one rotating frame."""
    r=EQUATOR/cos(OBLIQUITY)
    y=-EQUATOR*sin(OBLIQUITY)/cos(OBLIQUITY)
    f.band(0,y,.002,r-.012,r-.012,.023,.017,GOLD,58,(0,TWOPI))
    f.loop(0,y,-.006,r+.008,.004,FOIL,56,6)
    f.loop(0,y,-.006,r-.007,.003,EDGE,56,5)
    f.loop(0,0,.007,.343,.009,EDGE,64,6)
    for i in range(24):
        a=i*pi/12
        x0,y0=r*cos(a),y+r*sin(a)
        _bolt(f,x0,y0,-.009,.009 if not i%3 else .005,PEARL if not i%3 else AGED)
    for s in (-1,1):
        f.prism([(s*.024,-.017),(s*.024,.017),(s*.344,.008),(s*.344,-.008)],0,.022,GOLD)
        f.rod((s*.065,0,-.012),(s*.334,0,-.012),.003,EDGE,5)
        # The surviving scion rises through the top of the ecliptic.
        path=[(.031,.033),(.086,.061),(.13,.119),(.148,.171),(.173,.231),(.206,.274)]
        tube(f,[(s*x,y,.003)for x,y in path],.014,EDGE,7,end=.007)
        _twig(f,s*.131,.153,s,.003,.065,GOLD,SEA)
        _twig(f,s*.113,.089,-s,.003,.045,EDGE,PEARL)
        _twig(f,s*.184,.248,-s,.002,.046,EDGE,FOIL)
        # The lower quadrant is pierced, with a flame-shaped pointer.
        tube(f,[(s*.047,-.034,.002),(s*.111,-.11,.002),
                (s*.172,-.168,.002),(s*.256,-.231,.002)],.012,EDGE,7,end=.007)
        f.prism([(s*.093,-.08),(s*.133,-.147),(s*.121,-.211),(s*.116,-.174)],
                0,.014,EDGE)
        ellipsoid(f,(s*.122,-.207,-.003),.013,.016,.012,PEARL)
        for a in (.38,.86,1.33,1.911,2.54):
            u,v=s*cos(a),sin(a)
            x0=.343*u;y0=.343*v
            f.prism([(x0-.013*s*v,y0+.013*s*u),(x0+.013*s*v,y0-.013*s*u),
                     (.298*u,.298*v)],0,.014,GOLD)
    _pointer(f)


def _answer(f):
    """A warm pulse in the bearing and a newly illuminated graft. The reply
    pivot is 12 cm ahead of the axle. No panel hides the register when lit.
    """
    ellipsoid(f,(0,0,.017),.024,.024,.018,light,14,7)
    f.loop(0,0,.044,.047,.004,light,24,5)
    for s in (-1,1):
        _twig(f,-.48+s*.002,-.026,s,.138,.04,EDGE,light)
    ellipsoid(f,(-.48,.024,.14),.009,.014,.006,light,10,5)
    # The keeper has set the lamp down, exactly as the choice promises.
    with f.mount(0,-AXLE,.12):
        f.lantern(0,1.196,-.253,.526)
        f.loop(0,1.23,-.253,.042,.007,EDGE,16,6)
        f.rod((0,.869,-.253),(0,.893,-.253),.046,AGED,12,True,.029)
        for s in (-1,1):
            f.loop(s*.072,1.013,-.253,.033,.006,AGED,10,5,squash=1.37)
            f.rod((s*.072,.948,-.253),(s*.072,1.078,-.253),.007,GOLD,6)


def bake_reader():
    """Mechanism instances load one mesh each. Watch supplies collision."""
    f=Cottage(0)
    _socket(f)
    _cord(f)
    with f.mount(0,AXLE,0):
        _plate(f)
        _horizon(f)
        for angle,mark in ((-42,'lamp'),(42,'echo'),(90,'graft')):
            _stop(f,angle,mark)
    f.save('ScionReader')
    f=Cottage(0)
    _rete(f)
    f.save('ScionWheel')
    f=Cottage(0)
    _answer(f)
    f.save('ScionReply',baked=False)
