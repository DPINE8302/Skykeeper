"""L-02 | Orchard cottage. The doorway is the origin, +Z into the house.

The survey's 3 m wall bays and the two room openings are the source of truth.
The tall western fruit loft belongs to the original nursery. Its lower pantry
wing and front loggia have been rebuilt from paler stone. A matching split
seed appears on the gate, the grafting table and the surviving cutting.
"""
from homestead_joinery import *
from world import plans


def _arch_fill(f,x,spring,r,rise,top,z,depth,c,n):
    """Closed spandrels cut to the actual opening; no wall behind the glass."""
    for i in range(n):
        a,b=pi*i/n,pi*(i+1)/n
        pa=(x+r*cos(a),spring+rise*sin(a))
        pb=(x+r*cos(b),spring+rise*sin(b))
        f.prism([pa,pb,(pb[0],top),(pa[0],top)],z,depth,c)


def _door(f,x):
    # The jambs measure 1.50 m between linings. Both leaves clear the jamb
    # and the ring handles sit against the room, away from the walk line.
    for s in (-1,1):
        f.cut(x+s*.792,1.083,.165,.085,2.166,.21,OAK)
        f.cut(x+s*.918,1.011,-.198,.257,2.042,.474,CREAM,b=.018,ch=.055)
        f.cut(x+s*.912,.201,-.209,.291,.402,.519,STONE,b=.016,ch=.11)
        f.cut(x+s*.911,2.054,-.205,.312,.118,.526,LIGHTSTONE)
        f.cut(x+s*.913,2.137,-.193,.355,.059,.557,STONE,b=.008)
        f.hit(x+s*1.191,1.23,-.095,.88,2.46,.596)
    f.voussoirs(x,2.17,-.204,.795,.771,.248,.419,13 if not f.far else 7)
    if not f.far:
        f.band(x,2.17,.157,.751,.726,.067,.197,OAK,18)
        f.band(x,2.17,-.412,.809,.777,.037,.038,STONE,18)
        f.seal(x,3.074,-.466,.127,False)
    f.cut(x,.001,-.067,1.556,.023,.537,LIGHTSTONE,b=.004,ch=.03)
    f.cut(x,-.029,-.367,1.674,.077,.224,STONE,b=.014,ch=.05)
    f.hit(x,-.046,-.098,1.572,.111,.645)
    if f.far:
        f.box(x,1.02,.16,1.53,2.04,.04,BLUE,False)
        return
    for s,yaw in ((-1,109),(1,116)):
        # Outside knuckles stand just beyond the interior reveal.
        with f.mount(x+s*.792,0,.279,s*yaw):
            centre=-s*.369
            f.hit(centre,1.106,0,.735,2.19,.084)
            count=5 if f.near else 2
            def crown(u):
                return 2.128+sqrt(max(.001,.754**2-(.754-u)**2))*.932
            for i in range(count):
                a=.008+i*.73/count;b=.008+(i+1)*.73/count-.004
                f.prism([(-s*a,.021),(-s*b,.021),(-s*b,crown(b)),(-s*a,crown(a))],
                        0,.087,tone(BLUE,1+.077*sin(i*9.1+s*4)))
            if not f.near:continue
            for side in (-1,1):
                for k,y in enumerate((.188,.672,1.92)):
                    w=.738 if not k else .495
                    f.cut(-s*w*.49,y,side*.056,w,.097,.031,BRONZE,b=.005)
                    for off in (.059,w-.047,.225):
                        f.rod((-s*off,y,side*.063),(-s*off,y,side*.088),.021,GILT,7,True,.016)
                f.cut(-s*.601,1.105,side*.051,.139,.204,.032,BRASS,b=.006)
                f.rod((-s*.601,1.151,side*.058),(-s*.601,1.151,side*.128),.035,GILT)
                f.loop(-s*.601,1.061,side*.108,.101,.016,GILT)
            for y in (.161,.653,1.894):
                f.lathe(0,0,[(y-.112,.047),(y-.081,.036),(y+.083,.036),(y+.119,.051)],BRONZE,9)
            f.beam((-s*.628,.737,.066),(-s*.097,1.85,.066),.065,.073,NAVY)


def _shutter(f,x,s,angle,c):
    with f.mount(x,0,-.414,s*angle):
        u=s*.281
        f.cut(u,1.674,0,.562,1.246,.048,c,b=.009)
        if not f.near:return
        # Ends of the fitted boards follow the window head.
        for k in range(5):
            a=.111*k;b=a+.110
            def cap(t):
                return 2.288+sqrt(max(0,.571**2-(.571-t)**2))
            f.prism([(s*a,2.264),(s*b,2.264),(s*b,cap(b)),(s*a,cap(a))],
                    0,.052,tone(c,.93+sin(k*9+s)*.06))
        for q in (0,1):
            h=1.397 if q==0 else 1.826
            f.cut(s*(.028+q*.508),1.027+h/2,0,.066,h,.101,tone(c,1.16),b=.007)
        for j in range(9):
            h=1.158+j*.131
            f.beam((u,h-.039,-.074),(u,h+.042,-.023),
                   .459,.051,tone(c,1.04+sin(j*.88+s)*.094))
        f.cut(u,1.061,-.028,.529,.079,.072,tone(c,1.26),b=.006)
        f.cut(u,2.296,-.022,.468,.069,.073,tone(c,1.35),b=.005)
        for y in (1.234,2.213):
            f.cut(s*.049,y,-.039,.161,.082,.069,BRONZE,b=.008)
            f.tack(s*.105,y,-.076,.019,GILT)
            f.lathe(0,0,[(y-.097,.027),(y+.097,.027)],BRASS,7)
        f.tack(s*.533,1.276,-.066,.026,GILT)
        f.loop(s*.534,1.219,-.076,.058,.011,BRASS,10,5)


def _window(f,x,index):
    r=.593
    y=2.266
    # A walkable sill reveal inside, deep brick returns and a projected drip.
    for s in (-1,1):
        f.cut(x+s*.689,1.632,-.142,.196,1.271,.456,CREAM,b=.015,ch=.055)
        f.cut(x+s*.682,2.226,-.142,.223,.079,.472,STONE,b=.01,ch=.071)
    f.voussoirs(x,y,-.145,r,r,.185,.442,11 if f.near else 7)
    f.cut(x,.947,-.164,1.781,.122,.713,LIGHTSTONE,b=.019,ch=.095)
    f.cut(x,.989,.213,1.377,.075,.297,PINE,b=.008)
    if not f.far:
        f.cut(x,.864,-.178,1.526,.056,.544,STONE,b=.009,ch=.051)
        for s in (-1,1):
            f.cut(x+s*.548,.769,-.218,.129,.152,.309,STONE,b=.017,ch=.08)
            f.cut(x+s*.564,1.624,.076,.068,1.245,.124,OAK,b=.008)
        f.cut(x,1.021,.075,1.166,.079,.112,OAK,b=.008)
        f.cut(x,1.645,.033,.049,1.236,.106,PINE,b=.006)
        f.cut(x,y,.024,1.148,.069,.104,OAK,b=.009)
        f.band(x,y,.074,.521,.521,.074,.112,OAK,15)
    def pane(pts):
        color=glass if f.near else ink('#354e59','enamel')
        f.face([(u,v,.069)for u,v in pts],color,False)
    pane([(x-r,.977),(x-r,y),(x+r,y),(x+r,.977)])
    pane([(x+r*cos(i*pi/12),y+r*sin(i*pi/12))for i in range(12,-1,-1)])
    if f.near:
        for t in (-1,1):
            f.beam((x,y,.019),(x+t*.379,y+.379,.019),.027,.031,BRASS)
        f.cut(x,y+.257,.012,.036,.518,.056,PINE,b=.005)
        # Three high, two across, soldered lead lights fitted between the
        # face mullions. Their pattern continues in the grafting tags.
        for s in (-1,1):
            for i in range(2):
                u,v=x+.269*s,1.349+i*.584
                if i==1:f.tack(u,v-.296,.026,.023,BRASS)
                for k in (-1,1):
                    for j in (-1,1):
                        f.rod((u+j*.261,v,.031),(u,v+k*.298,.031),.012,BRASS,6)
            f.cut(x+s*.67,1.286,-.35,.298,.071,.079,BRONZE)
            f.cut(x+s*.67,2.161,-.35,.298,.071,.079,BRONZE)
    # The latch furthest from the entrance has been left half closed for shade.
    angles=[(13,9),(11,18),(26,15),(16,10),(8,20),(18,9),(135,26),(9,12)]
    for s,a in zip((-1,1),angles[index]):
        if f.far:f.box(x+s*.994,1.682,-.299,.497,1.237,.145,BLUE,False)
        else:_shutter(f,x+s*.767,s,a,WATERBLUE if index in (2,4) else BLUE)


def _lower_course(f,left,right):
    if right<=left:return
    w=right-left
    f.box((left+right)/2,.018,-.020,w,1.273,.497,BED,False)
    if f.far:return
    if f.near:
        for i,(base,h,c,length) in enumerate(((-.594,.339,FLINT,.656),(-.255,.291,DAMP,.656),
                                             (.036,.264,RUBBLE,.726),(.300,.275,STONE,.682),
                                             (.575,.103,CREAM,1.068))):
            f.courses(left,right,base,h,-.175-(i in (0,4))*.025,.259,c,
                      f'foundation {f.base} {left} {i}',length,.104)
    else:
        f.box((left+right)*.5,.23,-.223,w,.786,.153,RUBBLE,False)
        f.box((left+right)*.5,.609,-.247,w,.105,.164,CREAM,False)


def _wall(f,start,length,top,bays,front=False):
    """The 42 cm wall retains a plastered inner leaf behind the ashlar."""
    f.box(start+length*.5,top-.076,0,length,.152,.479,CREAM,False)
    if front:
        _lower_course(f,start,3.713)
        _lower_course(f,5.287,start+length)
    else:_lower_course(f,start,start+length)
    for j,(kind,index) in enumerate(bays):
        x=start+j*3+1.5
        if kind=='D':
            r=.789; spring=2.159; rise=.775
            _door(f,x)
            for s in (-1,1):f.hit(x+s*1.125,top/2,0,.75,top,.413)
            f.hit(x,(top+2.647)*.5,0,1.5,top-2.647,.413)
        else:
            f.hit(x,top/2,0,3,top,.413)
            if kind=='W':
                r=.593;spring=2.266;rise=.593
                _window(f,x,index)
            else:
                f.box(x,top/2,0,3,top,.42,LIME,False)
                continue
        for s in (-1,1):
            f.box(x+s*(r+1.5)*.5,top/2,0,1.5-r,top,.42,LIME,False)
        if kind=='W':
            f.box(x,.496,0,r*2,.992,.42,LIME,False)
        arch_top=spring+rise+.055
        _arch_fill(f,x,spring,r,rise,arch_top,0,.42,LIME,12 if not f.far else 4)
        f.box(x,(arch_top+top)/2,0,r*2,top-arch_top,.42,LIME,False)
        if f.near:
            for s in (-1,1):
                for k in range(4):
                    f.cut(x+(r+.105)*s,.805+k*.388,-.232,.222,.379,.132,
                          tone(CREAM,.95+.06*sin(k+s)),b=.013,ch=.075)
    # Shallow sun-washed trim, a recessed painted frieze and a continuous wall plate.
    for h,w,d,c in ((-.384,.071,.507,STONE),(-.298,.111,.467,OCHRE),
                     (-.218,.042,.512,LIGHTSTONE),(-.089,.17,.561,STONE)):
        f.box(start+length/2,top+h,0,length,w,d,c,False)
    if f.near:
        for j in range(round(length/.48)):
            f.cut(start+.257+j*.48,top-.218,-.257,.218,.207,.185,CREAM,b=.019,ch=.065)


def _corner(f,x,z,sign,direction,top):
    if f.far:
        f.box(x,top/2,z,.588,top,.588,STONE,False)
        return
    f.cut(x,.058,z,.72,.617,.72,DAMP,b=.026,ch=.12)
    f.cut(x,.415,z,.68,.098,.68,STONE,b=.016,ch=.092)
    n=round((top-.637)/.316);h=(top-.637)/n
    for i in range(n):
        w=.607+.207*(i%2)
        d=.608+.169*((i+1)%2)
        c=RUBBLE if i<2 else tone(CREAM,.98+.061*sin(i*3.94-x*.56))
        f.cut(x+sign*(w-.613)*.5,.464+h*(i+.5),z+direction*(d-.613)*.5,
              w,h-.009,d,c,b=.017,ch=.079)
    f.cut(x,top-.083,z,.713,.17,.713,CREAM,b=.015,ch=.081)


def _walls(f):
    west,east=5.06,3.65
    with f.mount(-4.5,0,0):
        _wall(f,0,12,west,[('W',0),('D',0),('W',1),('',0)],True)
        _wall(f,12,6,east,[('W',2),('',0)])
    with f.mount(13.5,0,0,-90):
        _wall(f,0,15,east,[('W',i)for i in range(3,8)])
    with f.mount(13.5,0,15,180):
        _wall(f,0,6,east,[('',0)]*2)
        _wall(f,6,12,west,[('',0)]*4)
    with f.mount(-4.5,0,15,90):
        _wall(f,0,15,west,[('',0)]*5)
    for z,s in ((0,1),(15,-1)):
        for x,k,h in ((-4.5,1,west),(7.5,-1,west),(13.5,-1,east)):
            _corner(f,x,z,k,s,h)
    # Single room-wide foundation, bearing wall and passage. The two internal
    # clear openings stay in exactly the original 1.50 metre survey locations.
    f.box(4.5,-.492,7.5,18.043,.802,15.044,FLINT,False)
    f.box(4.5,-.056,7.5,18.029,.089,15.029,BED,False)
    f.hit(4.5,-.284,7.5,18.02,.568,15.04)
    if not f.far:
        f.prism([(7.494,3.601),(7.494,4.712),(13.476,3.695),(13.476,3.601)],9,.288,WASH)
        for x,z,a,h,L,opening in ((7.5,0,-90,5.06,15,4.5),(7.5,9,0,3.61,6,1.5)):
            with f.mount(x,0,z,a):
                for p,q in ((0,opening-.75),(opening+.75,L)):
                    f.box((p+q)*.5,h/2,0,q-p,h,.288,WASH,False)
                    f.hit((p+q)*.5,h/2,0,q-p,h,.288)
                    f.cut((p+q)*.5,.119,0,q-p,.236,.346,OAK)
                f.box(opening,(h+2.484)*.5,0,1.50,h-2.484,.288,WASH,False)
                f.hit(opening,(h+2.435)*.5,0,1.5,h-2.435,.315)
                f.cut(opening,2.523,0,1.976,.187,.403,OAK,b=.014)
                for s in (-1,1):
                    f.cut(opening+s*.819,1.211,0,.139,2.434,.364,OILED,b=.014)
                    f.cut(opening+s*.84,.115,0,.194,.23,.407,STONE,b=.019,ch=.094)
                    f.tack(opening+s*.814,2.518,-.203,.034,BRASS)
                    f.cut(opening+s*.834,2.363,0,.232,.126,.412,PINE,b=.01)


def _porch(f):
    from homestead_roof import _pitch
    # The projecting lip is set 46 mm below the survey datum so the last
    # flag has an exposed joint and the apron drains away from the house.
    f.hit(3,-.244,-1.122,9.658,.396,2.128)
    f.box(3,-.343,-1.121,9.62,.474,2.089,BED,False)
    if not f.near:
        f.box(3,-.104,-1.126,9.67,.12,2.14,CREAM,False)
    else:
        for k in range(4):
            x=-1.83
            n=(12,13,12,14)[k]
            rng=Random(112+k)
            for i in range(n):
                w=(7.83-x)/(n-i)
                if i!=n-1:w*=rng.uniform(.76,1.17)
                worn=abs(x+w/2)<.64
                c=ink('#e5ceab','ashlar',rough=.438) if worn else CREAM
                f.cut(x+w/2,-.121-.008*worn+rng.uniform(-.002,.002),-2.185+.532*(k+.5),
                      w-.009,.156,.525,tone(c,rng.uniform(.929,1.032)),b=.018,ch=.072)
                x+=w
        for k in range(3):
            x=-1.5+3*k
            f.cut(x+1.5,-.039,-1.783,2.69,.014,.058,STONE,b=.002)
    with f.mount(0,0,-1.68):
        for x in (-1.5,1.5,4.5,7.5):
            f.hit(x,1.644,0,.478,3.566,.474)
            f.box(x,2.784,0,.36,1.342,.356,LIME,False)
            if not f.far:
                for k in range(4):
                    f.cut(x,2.377+.299*k,0,.386,.287,.407,
                          tone(STONE,1+.056*sin(k+x)),b=.012,ch=.065)
            f.cut(x,.086,0,.568,.264,.593,RUBBLE,b=.02,ch=.119)
            f.cut(x,.268,0,.509,.116,.523,CREAM,b=.014,ch=.058)
            f.cut(x,.348,0,.447,.068,.482,STONE,b=.009,ch=.041)
            f.box(x,1.166,0,.364,1.628,.364,BED,False)
            n=5 if f.near else 1
            for k in range(n):
                f.cut(x,.379+(k+.5)*1.582/n,0,.401,1.582/n-.008,.421,
                      tone(CREAM,1+.046*sin(k*4.293+x)),b=.012,ch=.063)
            for y,w,h,c in ((1.938,.429,.076,STONE),(2.013,.492,.086,CREAM),
                            (2.079,.527,.055,OCHRE),(2.149,.582,.091,LIGHTSTONE)):
                f.cut(x,y,0,w,h,w,c,b=.014,ch=.044)
            if not f.far:
                f.cut(x,1.495,-.21,.209,.239,.031,STONE,b=.006)
                f.prism([(x,1.392),(x+.095,1.495),(x,1.597),(x-.095,1.495)],-.232,.019,LAPIS)
                f.seal(x,1.493,-.248,.055,False)
                # Timber knee and end-grain plugs tie the canopy back to the wall.
                f.cut(x,3.466,.76,.191,.176,1.575,OILED,b=.015)
                f.cut(x,3.119,1.36,.192,.789,.167,OAK,b=.018)
                f.beam((x,2.838,1.361),(x,3.443,.58),.144,.163,PINE)
                for h in (2.79,3.288):f.tack(x,h,1.273,.037,BRONZE)
        for j,x in enumerate((0,3,6)):
            _arch_fill(f,x,2.181,1.328,1.051,3.467,.0,.361,LIME,16 if not f.far else 7)
            f.voussoirs(x,2.182,0,1.265,.971,.221,.469,15 if f.near else 9,
                        LIGHTSTONE if j==2 else CREAM,.061)
            if not f.far:
                f.band(x,2.182,-.235,1.397,1.114,.032,.038,STONE,17)
                f.seal(x,3.276,-.28,.081,False)
                if f.near:
                    for s in (-1,1):
                        f.cut(x+s*.969,3.237,-.196,.339,.157,.046,CREAM,b=.009,ch=.083)
                        f.cut(x+s*1.283,3.044,-.191,.273,.207,.036,STONE,b=.01,ch=.113)
        f.cut(3,3.469,0,9.565,.117,.451,LIGHTSTONE,b=.018,ch=.063)
        f.cut(3,3.551,0,9.58,.104,.302,OLD,b=.01)
        if not f.far:
            for x in (-1.49,.34,1.49,2.713,4.508,6.011,7.484):
                f.rod((x,3.481,-.216),(x,3.481,-.354),.021,PEWTER)
                with f.mount(x,3.501,-.345,90):
                    f.loop(0,0,0,.044,.01,BRONZE,9,4)
            f.rod((-1.57,3.495,-.348),(7.576,3.495,-.348),.012,PEWTER,6)
    with f.mount(3,0,-2.059):
        _pitch(f,9.757,1.888,3.711,4.281,'arcade')
    if not f.far:
        # Front gutter flows into a pierced copper hopper, clear of the canopy
        # support and aligned to the drainage run in the apron.
        a,b=-1.829,7.831
        for i in range(7):
            u=pi+i*pi/7;v=u+pi/7
            f.face([(x,y+.07*sin(t),-2.167+.074*cos(t))for x,y,t in
                    ((a,3.683,u),(b,3.641,u),(b,3.641,v),(a,3.683,v))],BRONZE,False)
        for z in (-2.092,-2.239):f.rod((a,3.683,z),(b,3.641,z),.009,BRASS,6)
        for x in (-1.51,.008,1.51,3.024,4.527,6.13,7.544):
            f.cut(x,3.584,-2.042,.048,.046,.353,PEWTER,b=.005)
        f.lathe(7.789,-2.126,[(3.377,.051),(3.431,.061),(3.532,.112),(3.587,.112)],PATINA,10)
        path=[(7.789,3.446,-2.126),(7.789,3.244,-2.084),(7.801,2.937,-1.908),
              (7.801,.452,-1.908),(7.856,.116,-2.125),(7.856,.088,-2.192)]
        f.drain(path,.049)
        for y in (.51,1.767,2.84):
            f.lathe(7.801,-1.908,[(y-.04,.066),(y+.039,.066)],BRASS,10)
            f.cut(7.706,y,-1.844,.247,.046,.127,PEWTER,b=.006)
        f.lamp_hook(-1.224,2.567,-.332,.815)
        f.lamp_hook(4.573,2.611,-.301,.936)
        f.lamp_hook(10.923,2.291,-.237,.837)


def _sign(f):
    if f.far:return
    # A brass sprig in the grafted split is the workshop's sign. The matching
    # tag in the room is intentionally much smaller than this one.
    with f.mount(6.044,0,-.307):
        f.cut(0,1.973,.037,1.31,1.596,.162,OAK,b=.021)
        for i in range(6):
            f.cut(-.5+i*.2,1.984,-.061,.195,1.486,.092,tone(LAPIS,1+.024*cos(i*7.16)),b=.011)
        for s in (-1,1):
            f.cut(s*.595,1.981,-.103,.081,1.548,.102,OILED,b=.009)
            f.cut(0,1.978+s*.745,-.121,1.266,.073,.079,PINE,b=.01)
            f.cut(0,1.977+s*.679,-.111,1.133,.014,.029,BRASS,b=.003)
            for y in (1.242,2.714):f.tack(s*.594,y,-.159,.023,GILT)
            f.rod((s*.443,2.704,-.068),(s*.443,2.949,-.094),.018,BRONZE)
            f.tack(s*.443,2.946,-.083,.037,BRASS)
        f.seal(0,2.147,-.136,.422)
        if f.near:
            for s in (-1,1):
                f.rod((0,1.436,-.139),(s*.426,1.717,-.139),.013,GILT,6)
                for i in range(4):
                    x,y=s*(.027+i*.101),1.463+.069*i
                    f.prism([(x,y),(x+s*.043,y+.063),(x+s*.018,y+.133),(x-s*.018,y+.062)],-.144,.018,GILT)
                    f.prism([(x,y),(x+s*.081,y-.013),(x+s*.139,y+.014),(x+s*.083,y+.039)],-.144,.018,BRASS)


def _yard_faces(f):
    """The blind west and rear survey walls serve as the working yard.

    A trained fruit tree at the nursery occupies the warm wall, and the fuel
    stack stands at the back of the hearth. The old packing arch was closed
    with pale stone when the pantry was built.
    """
    if f.far:return
    from yard_fruit import leaf, apple, ROSY, SCARLET
    from homestead_rooms import _barrel
    # A second, paler lift above the older stonework.
    for z,w in ((3.367,5.468),(8.074,3.927),(12.139,3.947)):
        with f.mount(-4.5,0,z,90):
            for s in ((-1,1) if z<4 else (-1,)):
                f.cut(s*w*.493,2.616,-.245,.198,4.106,.189,CREAM,b=.022,ch=.065)
                f.cut(s*w*.493,4.369,-.271,.316,.169,.21,STONE,b=.016,ch=.073)
            f.cut(0,3.866,-.227,w,.146,.092,OCHRE)
            f.cut(0,3.994,-.244,w,.109,.147,LIGHTSTONE,b=.012,ch=.062)
    with f.mount(-4.5,0,3.39,90):
        for x in (-2.138,0,2.138):
            f.cut(x,1.831,-.383,.071,3.176,.084,OAK,b=.008)
            f.cut(x,3.401,-.383,.087,.096,.096,BRASS,b=.009)
        for k in range(5):
            h=1.007+.551*k
            f.cut(0,h,-.407,4.866,.062,.072,OILED,b=.006)
            for x in (-2.138,0,2.138):f.tack(x,h,-.452,.013,BRASS)
        f.rod((-.178,-.191,-.555),(.011,.974,-.526),.086,BARK,9,True,.051)
        f.rod((.011,.924,-.526),(-.113,3.301,-.509),.058,BARK,9,True,.023)
        for k in range(5):
            for s in (-1,1):
                h=.944+.542*k
                a=(.011-.029*k,h,-.5)
                b=(s*.381,h+.152,-.499)
                length=1.994-.187*k+.217*sin(k*4+s)
                f.rod(a,b,.035,BARK,6,True,.027)
                f.rod(b,(length*s,h+.116,-.511),.031,BARK,6,True,.011)
                for j in range(7-k//2):
                    u=s*(.352+(length-.349)*j/(7-k//2))
                    q=(u,h+.138,-.511)
                    e=(u+.146*s,h+.139+.167*cos(4*j+k),-.573)
                    f.rod(q,e,.009,BARK,5,True,.005)
                    for m in range(4 if f.near else 2):
                        a=m*1.56+.31*k
                        tip=(e[0]+.202*cos(a),e[1]+.145*sin(a),e[2]+.081*sin(j+2*m))
                        leaf(f,e,tip,.047,.056,NEW_LEAF if (j+m)%3==0 else LEAF)
                    if f.near and (j+k*3+s)%5==1:
                        f.rod(e,(e[0],e[1]-.044,e[2]-.034),.006,BARK,5)
                        apple(f,(e[0],e[1]-.103,e[2]-.051),.061,
                              ROSY if k%2 else SCARLET,j*1.23,.22,j%3==0)
        f.hit(0,1.532,-.391,4.476,3.428,.364)
    with f.mount(-4.5,0,11.916,90):
        f.cut(0,-.057,-.469,2.855,.399,.532,RUBBLE,b=.022,ch=.093)
        f.hit(0,.564,-.466,2.816,1.422,.516)
        for s in (-1,1):
            f.cut(s*1.354,.766,-.521,.083,1.524,.131,OAK)
            f.beam((s*1.35,1.209,-.314),(s*1.35,1.519,-.644),.091,.091,OILED)
        f.beam((0,1.497,-.783),(0,1.784,-.217),3.031,.114,OILED)
        f.cut(0,1.471,-.769,3.036,.116,.068,PINE)
        for j in range(6):
            n=(13,12,13,12,11,8)[j]
            for i in range(n):
                x=(i-(n-1)*.5)*.186
                y=.237+.171*j
                z=-.697-.041*sin(i*1.686+j*4.111)
                r=.086+.008*cos(i*1.617+j*1.131)
                f.rod((x,y,-.254),(x,y,z),r,tone(BARK,1+.11*sin(i+j)),7)
                if f.near:
                    f.rod((x,y,z+.005),(x,y,z-.004),r*.846,tone(PINE,1+.147*sin(i*4+j*3.4)),7)
                    if i%4==2:
                        f.loop(x,y,z-.005,r*.461,.004,OILED,7,3)
    for q in (7.689,8.522):
        with f.mount(-5.009,-.134,q,90):
            _barrel(f,0,0,.786 if q<8 else .914)
    with f.mount(1.46,0,15,180):
        for x in (-4.604,-1.581,1.581,4.604):
            f.cut(x,2.563,-.263,.348,4.501,.224,CREAM,b=.024,ch=.069)
            f.cut(x,.358,-.263,.441,.781,.387,STONE,b=.018,ch=.066)
            f.cut(x,.763,-.263,.493,.077,.396,LIGHTSTONE,b=.013,ch=.038)
            f.cut(x,4.38,-.263,.489,.244,.334,CREAM,b=.015,ch=.052)
        for j in range(3):
            x=(j-1)*3.021
            f.voussoirs(x,2.993,-.211,1.337,1.036,.186,.277,13 if f.near else 7)
            f.cut(x,2.997,-.227,2.757,.139,.194,STONE,b=.014,ch=.057)
            f.seal(x,3.481,-.251,.258)
        if f.near:
            for k in range(7):
                f.courses(-1.408,1.408,.691+k*.315,.315,-.208,.094,
                          CREAM if k<3 else LIGHTSTONE,'packing house '+str(k),.611,.077)
            for x in (-3.011,3.011):
                for k in range(4):
                    f.cut(x,1.031+k*.492,-.278,2.193,.067,.142,OAK,b=.006)
                for s in (-1,1):
                    f.cut(x+s*.882,1.84,-.265,.089,1.864,.109,OILED,b=.006)
                radius=.353 if x>0 else .476
                spokes=6 if x>0 else 7
                f.loop(x,1.953,-.364,radius,.039,OILED,24,7)
                f.loop(x,1.953,-.364,radius-.037,.018,BRASS,24,5)
                for i in range(spokes):
                    t=pi*i/spokes+.216*x
                    a,b=(radius-.046)*sin(t),(radius-.046)*cos(t)
                    f.rod((x+a,1.953+b,-.366),(x-a,1.953-b,-.366),.017,PINE,6)
                f.rod((x,1.95,-.219),(x,1.95,-.436),.079,BRONZE,9)
    # Small lapis rosettes mark the lower pantry windows.
    with f.mount(13.5,0,0,-90):
        for x in (3.017,6.017,9.017,12.017):
            f.cut(x,2.779,-.231,.328,.329,.11,CREAM,b=.014,ch=.046)
            f.prism([(x-.141,2.779),(x,2.92),(x+.141,2.779),(x,2.638)],-.291,.022,LAPIS)
            f.seal(x,2.779,-.304,.084,False)


def build_level(level):
    plan=plans['L-02']
    assert (plan['width'],plan['depth'],plan['doorX'])==(18,15,4.5)
    assert [r['rect']for r in plan['rooms']]==[[0,0,12,15],[12,0,6,9],[12,9,6,6]]
    assert plan['openings']==[[1,0,12,4.5],[2,1,13.5,9]]
    f=Cottage(level)
    _walls(f)
    from homestead_roof import slopes
    slopes(f)
    _porch(f)
    _sign(f)
    _yard_faces(f)
    from homestead_rooms import furnish
    furnish(f)
    return f


def bake_home():
    from homestead_bounce import local_visibility
    for level in range(3):
        f=build_level(level)
        f.save(level=level)
        del f
        if level<2:local_visibility(level)
