"""The courier's shallow-draught cutter, in metres with the bow facing +Z.

From Projects/World run python3 tools/continent/cutter.py with the same
environment as pack.py. Cutter.cs supplies the five matching pivot transforms.
"""
from math import pi, sin, cos
import numpy as np
from cutter_yard import (
    Yard, between, roundel, SEA, DEEP, CAP, FIR, OAK, WALNUT, TAR, LACQUER,
    BRASS, BRONZE, IRON, SILK, WING, HEMP, ROPE, LAMP, PANE, ENAMEL, IVORY, SIGNAL,
)

SIDES = (-1, 1)
HELM_SHIFT = .264
# Longitudinal station, half breadth, sheer height and height of keel.
STATIONS = np.array([
    (-5.35, 1.38, 1.75, -.65), (-4.72, 1.78, 1.51, -.99),
    (-3.0, 2.04, 1.26, -1.34), (-1., 2.14, 1.19, -1.46),
    (1.7, 1.93, 1.22, -1.39), (3.6, 1.39, 1.44, -1.09),
    (5., .65, 1.94, -.40), (5.84, .075, 2.48, .88),
])
SLOPES = np.gradient(STATIONS[:, 1:], STATIONS[:, 0], axis=0)


def station(z):
    """Hermite loft. All deck hardware follows the same moulds as the hull."""
    i = min(len(STATIONS)-2, max(0, STATIONS[:, 0].searchsorted(z)-1))
    a, b = STATIONS[i], STATIONS[i+1]
    span = b[0]-a[0]
    t = (z-a[0])/span
    return (between(a[1:], b[1:], t*t*(3-2*t))
            + span*t*(1-t)*((1-t)*SLOPES[i]-t*SLOPES[i+1]))


def plank(z, side, t, proud=0):
    w, h, keel = station(z)
    # Fuller at the waterline, then slight inward tumblehome under the rail.
    return np.array((side*(w*(.081+.919*sin(t*1.755))+proud),
                     keel+(h-keel)*t,
                     z-(h-keel)*(1-t)*.18*max(0., (z-2.1)/3.74)**2))


def transom(u, t, proud=0):
    x, y, z = plank(-5.35, u, t)
    return np.array((x, y, z-.36*(1-u*u)*(.42+.58*t)-proud))


def deck(z, u=0):
    x, y, _ = plank(z, u, 1)
    return np.array((x, y+.055*(1-u*u), z))


def bolt(f, pos, axis, radius=.035, metal=BRASS):
    end = np.asarray(pos)+np.asarray(axis)*radius*.66
    f.turned(pos, end, [(0, radius), (.58, radius), (1, .72*radius)], metal, 6)


def shell(f):
    zz = np.linspace(-5.35, 5.84, 33)
    width = 1/13
    for j in range(13):
        low, high = j*width, (j+1)*width
        paint = (DEEP if j<3 else SEA).shift(.79+.016*j+.07*cos(j*2.3))
        # Overlapping planks with a returned edge. The narrow recess catches light
        # as the player orbits the ship, even when the timber grain has faded.
        for side in SIDES:
            f.surface([[plank(z, side, t, proud) for t, proud in (
                (low, -.005), (low+.004, .02), (high-.004, .043), (high, .031)
            )] for z in zz], paint, invert=side>0)
        f.surface([[transom(u, t, proud) for t, proud in (
            (low, -.006), (low+.006, .02), (high-.005, .038), (high, .03)
        )] for u in np.linspace(-1, 1, 17)], paint, invert=True)
    for s in SIDES:
        f.surface([[plank(z,s,t,-.004) for t in np.linspace(0,1,14)] for z in zz], TAR, invert=s>0)
    f.surface([[transom(u,t,-.014) for t in np.linspace(0,1,14)]
               for u in np.linspace(-1,1,17)], TAR, invert=True)
    # Close the short ends and the centre of the keel under the stem moulding.
    f.surface([[plank(z, s, 0) for s in SIDES] for z in zz], WALNUT, invert=True)
    f.surface([[plank(5.84, s, t) for s in SIDES] for t in np.linspace(0, 1, 14)], OAK, invert=True)
    f.rail([plank(z, 0, 0) for z in zz]+[plank(5.84, 0, t) for t in np.linspace(.05, 1, 19)]
           + [(0, 2.86, 6.07), (0, 3.31, 6.27)], .147, WALNUT, 10)
    f.rail([plank(5.84, 0, t)+(0, 0, .13) for t in np.linspace(.08, 1, 17)]
           + [(0, 2.86, 6.20), (0, 3.31, 6.40)], .052, BRONZE)
    for t, r, paint in [(.27,.045,BRONZE),(.58,.051,WALNUT),(.606,.026,BRASS),
                         (.78,.060,WALNUT),(.81,.026,BRONZE),(.99,.102,OAK),(1.025,.041,BRASS)]:
        for side in SIDES:
            f.rail([plank(z, side, t, .042) for z in zz], r, paint, 7, False)
        f.rail([transom(u, t, .042) for u in np.linspace(-1, 1, 17)], r, paint, 7)
    for side in SIDES:
        for z in (-5.35, -4.68, -2.82, -1.54, 1.5, 3.61, 4.87):
            curve = [plank(z, side, t, .047) for t in np.linspace(.13, .987, 12)]
            f.rail(curve, .051, BRONZE if z in (-5.35, 4.87) else WALNUT, 7)
            for t in (.35,.49,.70,.9):
                bolt(f, plank(z,side,t,.089), (side,0,0), .038)
        for u in (.88,.59):
            f.rail([transom(side*u,t,.045) for t in np.linspace(.21,1,15)], .044, BRONZE)
    # A cambered laid deck with inset caulking. Each run shares the bore of
    # the hull at its own station, so the boards cannot float over the sides.
    f.surface([[deck(z, u)-(0, .018, 0) for u in np.linspace(-1,1,12)] for z in zz], TAR)
    for j in range(22):
        lo, hi = -1+2*(j+.023)/22, -1+2*(j+.977)/22
        f.surface([[deck(z, u) for u in (lo, hi)] for z in zz], FIR.shift(.94+.085*cos(j*31.28)))
    f.surface([[transom(u, 1), deck(-5.35, u)] for u in np.linspace(-.875, .875, 15)], FIR, invert=True)
    for s in SIDES:
        f.panel([deck(-5.35,s),transom(.875*s,1),deck(-5.35,.875*s)], FIR, (0,1,0))
    for side in SIDES:
        for h, r, material in [(.57,.083,WALNUT),(.62,.052,LACQUER),(.64,.019,BRASS),(.27,.019,ROPE)]:
            f.rail([deck(z, side)+(0,h,0) for z in zz], r, material, 8)
        for z in (-5.35,-4.6,-3.55,-2.5,-1.45,-.4,.62,1.7,2.74,3.67,4.48,5.17,5.78):
            p = deck(z,side)
            f.turned(p, p+(0,.59,0), [(0,.075),(.2,.069),(.58,.044),(.88,.057),(1,.067)], OAK, 8)
            f.rod(p+(0,.46,0), p+(0,.54,0), .07, BRONZE, 8)
    for s in SIDES:
        p = deck(-5.35,s)
        f.turned(p-(0,.42,0),p+(0,.702,0),
                 [(0,.093),(.3,.121),(.42,.143),(.51,.102),(.83,.112),(.94,.145),(1,.075)],BRONZE,9)
        bolt(f,p+(0,.693,0),(0,1,0),.089)
    for h in (.25,.59):
        f.rail([transom(u, 1)+(0,h,0) for u in np.linspace(-1,1,19)], .056, OAK)
    for u in (-.61,-.22,.22,.61):
        p = transom(u,1)
        f.rod(p, p+(0,.58,0), .046, BRONZE)
    # Stern deadwood and pintles. The blade itself rotates on a vertical pin.
    f.spar((0,-.69,-5.53), (0,1.75,-5.72), .268,.248, WALNUT)
    for y in (-.31,.52,1.35):
        f.box((0,y,-5.856),(.27,.13,.524),BRONZE)
        f.rod((0,y-.112,-6.119),(0,y+.112,-6.119),.142,BRASS,12)


def tiller(f):
    f.rod((0,-1.27,0),(0,1.68,0),.087,IRON,12)
    shape = [(-1.45,-.246),(-1.39,-.86),(-1.05,-1.09),(.33,-.76),
             (1.11,-.46),(1.48,-.28),(1.48,-.241),(-1.25,-.241)]
    # Tapered rudder carries dark timber at its edges and a weathered teal blade.
    for side in SIDES:
        f.panel([(side*.079,y,z) for y,z in shape], SEA.shift(.78), (side,0,0))
    f.surface([[(side*.079,y,z) for side in SIDES] for y,z in shape+[shape[0]]], WALNUT)
    f.rail([(0,y,z) for y,z in shape[:6]], .093, OAK, 8)
    for y, z in [(-.96,-1.06),(.116,-.81),(.87,-.556)]:
        f.rod((0,y-.092,0),(0,y+.092,0),.123,BRONZE,10)
        f.box((0,y,z*.5),(.189,.083,-z),BRONZE)
        for side in SIDES:
            bolt(f, (side*.092,y,z*.74), (side,0,0), .03)


def lamp(f, base, size=1):
    p = np.asarray(base)
    def pole(h):
        return p + (0,h*size,0)
    f.turned(pole(.04),pole(.75),[(0,.14*size),(.14,.2*size),(.79,.2*size),(1,.128*size)], LAMP, 8)
    for h in (0,.61):
        f.turned(pole(h),pole(h+.11),[(0,.177*size),(.35,.233*size),(.74,.233*size),(1,.185*size)], BRONZE, 8)
    for t in range(8):
        u = size*np.array((.191*cos(t*pi/4),0,.191*sin(t*pi/4)))
        f.rod(pole(.08)+u, pole(.64)+u,.017*size, WALNUT, 5, False)
    f.turned(pole(.71),pole(.91),[(0,.226*size),(.65,.09*size),(1,.055*size)], IRON,8)
    f.rim(pole(.944), (0,0,1), .078*size,.012*size, BRASS, 12, 5)


def lantern_window(f, foot, normal, w, h):
    """Deep jamb, lunette, twin open lights and a brass fanlight."""
    n = np.array(normal)
    u = np.array((n[2],0,-n[0]))
    def p(x,y,z):
        return foot+u*x+(0,y,0)+n*z
    r = w/2
    spring = h-r
    def arch(radius,z):
        return [p(radius*cos(a),spring+radius*sin(a),z) for a in np.linspace(0,pi,11)]
    for depth, proud, finish in [(.022,.09,TAR),(.054,.013,PANE)]:
        radius = r+proud
        jambs = [p(-radius,-proud,depth), p(radius,-proud,depth)]
        f.panel(jambs+arch(radius,depth), finish,n)
    for radius, depth, thickness, finish in [(r+.058,.064,.06,LACQUER),(r,.081,.022,BRASS)]:
        f.rail([p(radius,0,depth)]+arch(radius,depth)+[p(-radius,0,depth)], thickness, finish, 7)
    f.spar(p(-r-.107,-.045,.097),p(r+.107,-.045,.097),.105,.154,OAK)
    f.rod(p(0,0,.084),p(0,h,.084),.022,WALNUT,7)
    f.rod(p(-r,spring,.084),p(r,spring,.084),.026,WALNUT,7)
    f.rod(p(-r,spring*.43,.084),p(r,spring*.43,.084),.013,BRONZE,6)
    for s in SIDES:
        f.rod(p(0,spring,.084),p(s*r*.72,spring+r*.71,.084),.013,BRONZE,5)


def cabin(f):
    """Aft cuddy, bent-laminated roof beams and a field of lapped copper."""
    center = (0,2.36,-3.775)
    f.box(center, (2.68,2.22,2.61), WALNUT)
    for j in range(12):
        h = 1.37+.182*j
        board = LACQUER.shift(.82+.081*sin(j*2.43))
        for s in SIDES:
            f.box((s*1.34,h,-3.775),(.059,.175,2.573), board)
            f.box((0,h,-3.775+s*1.305),(2.7,.175,.053), board)
    # Window casings sit on top of the siding, clear of the studs.
    for s in SIDES:
        for z in (-4.417,-3.132):
            lantern_window(f,(s*1.37,2.231,z),(s,0,0),.742,1.041)
        for z in (-5.065,-3.775,-2.485):
            f.spar((s*1.355,1.425,z),(s*1.355,3.56,z),.148,.142,OAK)
            for h in (2.025,3.302):
                f.box((s*1.363,h,z),(.178,.111,.173),BRONZE)
        for x in (-.855,0,.855):
            if s<0 or x:
                lantern_window(f,(x,2.23,-3.775+s*1.333),(0,0,s),.55,1.08 if x==0 else .971)
        for h, height, paint in [(1.946,.131,DEEP),(2.04,.062,BRONZE),(3.419,.146,DEEP),(3.509,.048,BRASS)]:
            f.box((s*1.402,h,-3.775),(.112,height,2.82),paint)
            f.box((0,h,-3.775+s*1.37),(2.897,height,.108),paint)
    # A brass-rimmed deadlight lets the player locate the cabin from the helm.
    f.box((0,2.451,-2.38),(.824,1.964,.117),TAR)
    for i in range(6):
        f.box(((i-2.5)*.123,2.45,-2.302),(.117,1.88,.062), FIR.shift(.64+.034*i))
    for s in SIDES:
        f.box((s*.412,2.486,-2.3),(.097,1.924,.134),OAK)
    for h in (1.69,2.25,3.29):
        f.box((0,h,-2.231),(.736,.108,.053),OAK)
    f.rod((0,2.817,-2.282),(0,2.817,-2.239),.226,PANE,22)
    f.rim((0,2.817,-2.224),(0,0,1),.221,.048,BRONZE)
    f.rod((-.298,2.463,-2.295),(-.298,2.463,-2.192),.041,BRASS)
    f.rim((-.298,2.409,-2.178),(0,0,1),.058,.016,BRASS,16)
    # Curved copper crown widens over the aft glazing.
    def roof(t,z,dy=0):
        return np.array((1.556*t,3.56+.431*(1-t*t)+dy,z))
    for z in (-5.12,-2.43):
        f.panel([roof(t,z) for t in np.linspace(-1,1,23)], CAP, (0,0,-1 if z<-4 else 1))
    for j in range(12):
        a = -5.334+j*.259
        b = a+.259
        f.surface([[roof(t,z,dy) for z,dy in [(a,0),(a+.015,.024),(b-.021,.035),(b,0)]]
                   for t in np.linspace(-1,1,25)], CAP.shift(.82+.10*sin(j*2.137)),invert=True)
        if j%3==0 or j==11:
            f.rail([roof(t,a,.037) for t in np.linspace(-1,1,23)],.028,BRONZE,6)
    for z in (-5.332,-2.227):
        f.rail([roof(t,z,-.038) for t in np.linspace(-1,1,25)],.098,WALNUT)
        f.rail([roof(t,z,.059) for t in np.linspace(-1,1,25)],.041,BRASS)
    for s in SIDES:
        f.rod(roof(s,-5.33),roof(s,-2.224),.086,OAK)
        f.rod(roof(s,-5.33,.071),roof(s,-2.224,.071),.035,BRONZE)
        f.rod((s*1.302,3.37,-4.937),(s*1.915,3.37,-4.937),.05,BRONZE)
        f.rod((s*1.4,3.05,-4.937),(s*1.843,3.359,-4.937),.037,IRON)
        lamp(f,(s*1.912,2.53,-4.937),.82)
    # Small brass chimney and mushroom ventilator, asymmetrical to break the roofline.
    for x,z,h in [(-.817,-3.188,4.816),(.731,-4.451,4.285)]:
        f.turned((x,3.703,z),(x,h,z),[(0,.205),(.195,.206),(.298,.133),(.82,.13),(.98,.162),(1,.14)],IRON)
        f.rod((x,h-.192,z),(x,h-.121,z),.159,BRASS,14)
        f.turned((x,h-.033,z),(x,h+.143,z),[(0,.238),(.394,.239),(1,.075)],BRONZE)
    f.rim((0,3.662,-5.269),(0,0,1),.189,.039,BRASS,24)
    f.rod((0,3.662,-5.128),(0,3.662,-5.27),.14,ENAMEL,20)
    bolt(f,(0,3.662,-5.272),(0,0,-1),.078)


def wheel(f):
    """The spoke with the ivory grip is top dead centre."""
    for j in range(8):
        a = j*pi/4
        def spoke(r,z=0):
            return (r*sin(a), r*cos(a), z)
        f.turned(spoke(.118),spoke(.561),
                 [(0,.049),(.1,.058),(.19,.043),(.46,.026),(.75,.03),(.88,.041),(1,.041)],LACQUER)
        for r in (.209,.483):
            f.rod(spoke(r-.016),spoke(r+.015),.048,BRASS,10)
        f.turned(spoke(.568),spoke(.761),
                 [(0,.041),(.17,.043),(.28,.027),(.65,.037),(.89,.042),(1,.021)],OAK if j else IVORY)
        f.rod(spoke(.596),spoke(.632),.052,BRONZE,12)
        f.rod(spoke(.733),spoke(.751),.043,BRASS,12)
        for r,t in ((.561,.038),(.119,.017)):
            bolt(f,spoke(r,-.061 if r>.2 else -.166),(0,0,-1),t)
    for r,z,thick,paint in [(.562,0,.063,OAK),(.527,-.049,.013,BRONZE),(.595,-.049,.013,BRASS)]:
        f.rim((0,0,z),(0,0,1),r,thick,paint,56,10)
    f.turned((0,0,-.163),(0,0,.163),[(0,.151),(.43,.171),(.8,.164),(1,.132)],BRONZE,24)
    for z in (-.094,.077):
        f.rim((0,0,z),(0,0,1),.163,.014,BRASS)
    f.rod((0,0,-.205),(0,0,-.141),.084,IRON,8)
    bolt(f,(0,0,-.204),(0,0,-1),.049)


def compass(f):
    """Brass binnacle. A separate pivot carries the live destination needle."""
    c = np.array((1.146,2.383,-.944))
    n = np.array((0,.8,-.6))
    north, east = np.array((0,.6,.8)), np.array((1.,0.,0.))
    def dial(a,r,h=0):
        return c+(north*cos(a)+east*sin(a))*r+n*h
    f.turned((1.146,1.195,-.828),(1.146,2.311,-.828),
             [(0,.215),(.18,.156),(.76,.117),(.916,.207),(1,.187)],OAK,12)
    for y in (1.419,2.02):
        f.rod((1.146,y,-.828),(1.146,y+.071,-.828),.169,BRONZE,12)
    f.turned(c-n*.259,c-n*.002,[(0,.16),(.57,.276),(.71,.28),(.91,.328),(1,.327)],BRONZE,32)
    f.rod(c-n*.027,c,.311,ENAMEL,36)
    for r,depth,t in [(.316,.002,.025),(.278,.005,.008),(.237,.005,.004),(.129,.004,.006)]:
        f.rim(c+n*depth,n,r,t,BRASS,48,6)
    for j in range(48):
        a = j*pi/24
        f.rod(dial(a,.231 if j%3==0 else .249,.004),dial(a,.273,.004),
              .006 if j%3==0 else .003, IVORY, 4, False)
        if j%6:continue
        tip = dial(a,.215 if j%12==0 else .15,.015)
        for s in SIDES:
            f.panel([c+n*.015,dial(a+s*pi/8,.081,.015), tip], IVORY if s>0 else BRONZE, n)
        bolt(f,dial(a,.316,.021),n,.011)
    f.rim(c+n*.011,n,.227,.003,BRONZE,44,4)


def needle(f):
    for s,r in [(1,.253),(-1,.147)]:
        tip = (0,s*r,0)
        for side in SIDES:
            paint = (SIGNAL if side==1 else SIGNAL.shift(.74)) if s==1 else IRON
            f.panel([(side*.037,0,0),tip,(0,0,-.015)],paint,(0,0,-1))
    f.rod((0,0,.027),(0,0,-.022),.032,BRONZE,16)
    bolt(f,(0,0,-.022),(0,0,-1),.021)


def controls(f):
    start = len(f.verts)
    # Two feet carry the bronze wheel shaft and the chain drive below deck.
    for s in SIDES:
        p=np.array((s*.272,1.216,-.812))
        f.spar(p, (s*.116,2.383,-.814),.167,.192,OAK,(0,0,1))
        f.box(p+(0,.14,0),(.269,.119,.274),BRONZE)
    f.rod((0,2.28,-1.13),(0,2.28,-.671),.084,IRON,16)
    f.rod((0,2.28,-.94),(0,2.28,-.731),.176,BRONZE,16)
    for j in range(16):
        a = j*pi/8
        p = np.array((sin(a),cos(a),0))
        c = np.array((0,2.28,-.756))
        f.spar(c+p*.169,c+p*.212,.039,.059,BRASS,(0,0,1),bevel=0)
    # Ratchet quadrant beside the helm and a red-brown handgrip.
    pivot=np.array((-.953,2.013,-.91))
    f.box((-.953,1.61,-.91),(.275,.762,.314),OAK)
    for s in SIDES:
        side=pivot+(s*.084,0,0)
        def dial(a,r):
            return side+(0,cos(a)*r,sin(a)*r)
        for r,t in [(.14,.034),(.217,.019)]:
            f.rail([dial(a,r) for a in np.linspace(-1,1,17)],t,BRONZE,7)
        for a in np.linspace(-1,1,9):
            f.rod(dial(a,.141),dial(a,.228),.011,BRASS,5)
    f.rod(pivot-(.137,0,0),pivot+(.137,0,0),.063,BRASS,12)
    compass(f)
    # Keep the station and its controls together when adjusting deck clearance.
    for piece in f.verts[start:]:
        piece["p"][:,2] += HELM_SHIFT


def throttle(f):
    f.rod((0,.042,0),(0,.338,0),.028,IRON)
    f.turned((-.131,.334,0),(.131,.334,0),[(0,.033),(.12,.053),(.88,.053),(1,.033)],LACQUER)
    for s in SIDES:
        f.rod((s*.103,.334,0),(s*.123,.334,0),.054,BRASS)


def working_deck(f):
    # Windlass, centre drum and braking pawl.
    c = np.array((0,1.82,3.44))
    for side in SIDES:
        f.box((side*.474,1.656,3.44),(.136,.56,.302), OAK)
        f.box((side*.474,1.898,3.44),(.162,.081,.315), BRONZE)
        f.rod(c+(side*.239,0,0),c+(side*.331,0,0),.221,WALNUT,12)
        f.rim(c+(side*.32,0,0),(1,0,0),.218,.025,BRONZE,16)
    f.rod(c-(.652,0,0),c+(.622,0,0),.093,IRON,12)
    f.rod(c-(.3,0,0),c+(.3,0,0),.14,OAK,12)
    f.rail([c+(.006*a-.24,.159*sin(a),.159*cos(a)) for a in np.linspace(0,79.83,155)],.021,HEMP,5)
    f.rod((.228,1.974,3.44),(0,2.854,6.131),.023,HEMP,7)
    f.spar((-.626,1.82,3.44),(-.626,2.027,3.358),.065,.057,BRONZE)
    f.rod((-.626,2.027,3.358),(-.801,2.027,3.358),.041,OAK)
    # Hatch cover over the forward hold.
    for j in range(7):
        f.box(((j-3)*.142,1.404,2.381),(.135,.139,1.018),FIR.shift(.82+.043*sin(2*j)))
    for s in SIDES:
        f.box((s*.533,1.383,2.381),(.097,.223,1.075),WALNUT)
        f.box((0,1.482,2.381+s*.418),(1.1,.033,.125),BRONZE)
        f.rim((0,1.522,2.381+s*.418),(1,0,0),.061,.012,IRON,14,5)
    # Two unequal working coils laid on the deck, tied into separate cleats.
    for x, z, size, turns in [(-1.277,.668,.367,5), (1.118,1.934,.256,4)]:
        h = deck(z,x/station(z)[0])[1]+.035
        path=[]
        for t in np.linspace(0, turns*2*pi, turns*23):
            r=size*(.339+.649*t/(turns*2*pi))
            path.append((x+r*cos(t),h+.017*sin(t),z+1.3*r*sin(t)))
        f.rail(path,.024,HEMP,6)
        edge=deck(z,np.sign(x))
        f.rod(edge+(0,.538,-.041),edge+(0,.722,-.041),.063,IRON)
        f.rod(edge+(0,.702,-.234),edge+(0,.702,.147),.051,BRONZE)
        f.rail([path[-1],((edge[0]+x)/2,h+.036,z+.189),edge+(0,.596,.04),edge+(0,.668,-.061)],.021,HEMP,6)


def stay(f, a, b, radius=.021, sag=.034, finish=ROPE):
    f.rail([between(a,b,t)-(0,4*t*(1-t)*sag,0) for t in np.linspace(0,1,8)], radius, finish, 6, False)


def tackle(f, a, b):
    """Double sheave at the lower end of each stay."""
    distance = np.linalg.norm(np.asarray(b)-a)
    start = max(.064,.237/distance)
    u = between(a,b,start)
    v = between(a,b,max(.115,start+.281/distance))
    axis = np.array((.132,0,0))
    for center in (u,v):
        f.rod(center-axis,center+axis,.103,OAK,10)
        f.rim(center,axis,.113,.02,BRONZE,12,5)
        for s in SIDES:
            bolt(f,center+s*axis,(s,0,0),.044)
    f.rod(a,u,.032,IRON)
    for s in SIDES:
        side = np.array((0,0,s*.083))
        f.rod(u+side,v+side,.024,HEMP,6)
    stay(f,v,b,.026,.048)


def linen(t, s):
    """A canted, broad-footed sail. t spans the yard and s runs up the luff."""
    c = -.06-.311*s
    width = 3.526-2.723*s-.213*sin(pi*s)
    y = 4.711+s*6.227+(.291*t*t-.076*sin(pi*t)**2)*(1-s)+.132*t*s
    belly = sin(pi*s)*(1-t*t)
    z = (.246+.191*s+.564*belly+.164*t*s
         +.041*sin(13*pi*t+.53*s)*sin(pi*s)*(1-t*t)
         +.027*sin(9*pi*s)*sin(pi*t)**2)
    return np.array((c+t*width,y,z))


def rig(f):
    # Mast, tabernacle, iron hoops and the forward crane that takes the yard.
    f.turned((0,1.021,1.183),(0,11.797,1.183),
             [(0,.316),(.07,.2),(.154,.141),(.754,.104),(1,.068)],LACQUER,16)
    for y,r in [(1.394,.32),(1.712,.26),(2.477,.176),(4.446,.174),(4.787,.163),
                (7.291,.157),(10.73,.143),(11.28,.127),(11.629,.098)]:
        f.rod((0,y,1.183),(0,y+.116,1.183),r,BRONZE,14)
        f.rim((0,y+.104,1.183),(0,1,0),r,.016,BRASS,16,5)
    f.rail([(.209*cos(t),1.83+t*.0083,1.183+.209*sin(t))
            for t in np.linspace(0,55,144)],.027,HEMP,7)
    # The mast gate and its two over-centre catches carry the bent spars.
    for side in SIDES:
        f.spar((side*.087,2.37,1.056),(side*.077,2.651,1.045),.056,.043,BRONZE)
        for h in (2.398,2.617):
            bolt(f,(side*.081,h,1.021),(0,0,-1),.024)
    for y in (2.334,2.666,3.821):
        f.rim((0,y,1.183),(0,1,0),.164 if y<3 else .145,.015,BRONZE,18,6)
    for s in SIDES:
        p = np.array((s*.624,1.229,.711))
        f.spar(p,(s*.102,2.202,1.134),.164,.171,OAK)
        f.box(p+(0,.092,0),(.218,.164,.236),BRONZE)
    f.rim((0,11.957,1.183),(0,0,1),.196,.029,BRASS,24)
    f.rod((0,11.806,1.183),(0,12.084,1.183),.033,BRONZE)
    f.rod((0,11.957,1.135),(0,11.957,1.231),.092,LAMP,10)
    # The gaffs are sprung beams. Lashings go through the actual sail corners.
    def yard(t, s):
        p = linen(t,s)
        return p+(.277*t if s else .151*t,.13 if s else -.126,.027)
    for s in (0,1):
        f.rail([yard(t,s) for t in np.linspace(-1,1,41)], .073 if s else .096, OAK,10)
        f.spar(yard(0,s),(0,11.093 if s else 4.599,1.229),.126,.139,BRONZE)
        for t in np.linspace(-1,1,7 if s else 19):
            p = linen(t,s)
            f.rim((p[0],p[1]+(.094 if s else -.093),p[2]),(1,0,0),.146,.018,HEMP,10,5)
    # Unlike the old per-face colouring, the divided sun is stamped continuously
    # in the cloth shader. Its coordinate frame travels with the sail.
    samples = [(t,s) for t in np.linspace(-1,1,49) for s in np.linspace(0,1,37)]
    uv = np.array(samples).reshape(49,37,2)
    p = np.array([linen(t,s) for t,s in samples]).reshape(49,37,3)
    slack = np.array([(1-t*t)*sin(pi*s) for t,s in samples]).reshape(49,37)
    f.surface(p,SILK,uv,slack,invert=True)
    # A forward spreader holds the shrouds beyond the full belly of the sail.
    # Sending these lines back to the upper yard cuts through the cloth at speed.
    f.rod((-.961,10.84,1.183),(.961,10.84,1.183),.048,WALNUT,9)
    for t in SIDES:
        f.rail([linen(t,s) for s in np.linspace(0,1,31)],.033,HEMP,7)
        for s in (0,1):
            end = yard(t,s)
            f.rod(end,yard(t*.914,s),.095 if s else .114,BRONZE,10)
        # No stay crosses the gold seal when viewed from astern.
        stay(f,yard(t,0),yard(t,1),.019,.074,HEMP)
        stay(f,yard(t,1),(0,11.643,1.183),.023,.029)
        tackle(f,deck(-2.42,t)+(0,.38,0),yard(t,1))
        pin = deck(1.09,t)+(0,.618,0)
        eye = (.916*t,10.84,1.183)
        f.rod(pin-(0,.108,0),pin+(0,.076,0),.089,BRONZE)
        f.rod((.845*t,10.84,1.183),eye,.074,BRASS,9)
        tackle(f,pin,eye)
        tackle(f,(1.35*t,3.581,-2.489),yard(t,0))
        stay(f,deck(4.514,t)+(0,.601,0),yard(t,0),.022,.104)
    # Preventer and working sheets to the stem head.
    f.turned((0,2.114,4.78),(0,3.595,7.053),[(0,.102),(.72,.114),(1,.068)],OAK,10)
    # Basal shoe and two fastenings carry the bowsprit down to the foredeck.
    for side in SIDES:
        f.spar((side*.352,1.805,4.701),(side*.071,2.26,4.915),.103,.132,OAK)
        f.rod((side*.057,2.231,4.972),(side*.199,2.231,4.972),.059,BRASS,10)
    f.rod((0,2.082,4.731),(0,2.244,4.979),.146,BRONZE,14)
    for t in (.7,.917):
        a,b=(0,2.114,4.78),(0,3.595,7.053)
        f.rod(between(a,b,t),between(a,b,t+.06),.131,BRONZE,10)
    stay(f,(0,3.595,7.053),(0,11.584,1.183),.029,.041,ROPE)
    for side in SIDES:
        stay(f,(0,3.565,6.99),plank(4.893,side,.75,.047),.024,.028,ROPE)


# Leading spar and the free edge are different curves. The long ribs sweep aft
# like fingers and meet the leading spar at collars. Stations are relative to
# the wing bearing at (+/-1.68, .97, .25), all dimensions in metres.
SPAR = np.array([
    (1.361,.611,.976), (1.931,1.072,1.789), (3.09,1.534,2.383),
    (4.451,1.86,2.572), (5.96,1.891,2.316), (7.425,1.617,1.543),
    (8.49,1.142,.566), (9.235,.548,-.692),
])
TRAIL = np.array([
    (1.415,.148,-1.476), (2.037,.323,-2.503), (3.487,.423,-2.889),
    (5.156,.568,-3.026), (6.624,.777,-2.737), (7.843,.817,-2.132),
    (8.736,.714,-1.516), (9.235,.537,-.741),
])


def fair(curve, j, t):
    a,b = curve[j:j+2]
    prev = b-a if not j else (b-curve[j-1])*.5
    following = b-a if j==len(curve)-2 else (curve[j+2]-a)*.5
    return between(a,b,t*t*(3-2*t))+t*(1-t)*((1-t)*prev-t*following)


def wing(f, side):
    sign = np.array((side,1,1))
    def skin(j,t,v):
        tip = (j+t)/(len(SPAR)-1)
        leading = fair(SPAR,j,t)
        scallop = np.array((-.047,-.016,.381))*sin(pi*t)*(1-.65*tip)
        trailing = fair(TRAIL,j,t)+scallop
        chord = (leading[2]-trailing[2])/5.5
        arch = sin(v*pi)*chord
        p = between(leading,trailing,v)
        p += np.array((-.238,.673+.177*sin(pi*t),-.126))*arch
        return p*sign

    # Tensioned ivory panels are pinned along both full arcs and each rib.
    for j in range(len(SPAR)-1):
        grid = [(t,v) for t in np.linspace(0,1,9) for v in np.linspace(0,1,14)]
        points = np.array([skin(j,t,v) for t,v in grid]).reshape(9,14,3)
        uv = np.array([(j+t,v) for t,v in grid]).reshape(9,14,2)
        slack = np.array([sin(pi*t)*sin(pi*v) for t,v in grid]).reshape(9,14)
        f.surface(points,WING.shift(1-.019*(j%3)),uv,slack,invert=side<0)
        f.rail(points[:,-1,:],.028,HEMP,6)
    rail = [skin(j,t,0) for j in range(len(SPAR)-1) for t in np.arange(0,1,.125)]+[SPAR[-1]*sign]
    f.rail(rail,np.linspace(.126,.052,len(rail)),LACQUER,10)
    f.rail([p+(0,.045,.046) for p in rail],.042,BRONZE,7)
    for j in range(len(SPAR)):
        t = 1 if j==len(SPAR)-1 else 0
        index = j-t
        rib = [skin(index,t,v) for v in np.linspace(0,1,14)]
        if t:
            f.rod(rib[0]-(side*.071,0,0), rib[-1]+(side*.107,0,0), .073,BRASS,10)
            continue
        f.rail(rib,np.linspace(.082,.036,len(rib)),OAK,8)
        f.rail([p+(0,-.043,0) for p in rib],np.linspace(.045,.017,len(rib)),BRONZE,7)
        f.rod(rib[0],rib[1],.096,BRONZE,10)
        f.rod(rib[-2],rib[-1],.053,BRASS,8)
        collar = .151-.009*j
        f.rod(rail[j*8],rail[j*8+1],collar,BRONZE,10)
        bolt(f,rib[0]+(0,collar*.8,0),(0,1,0),.067)
    # Bronze clevis, retracting piston, toothed sector and tension braces.
    def q(x,y,z):
        return np.array((side*x,y,z))
    root, elbow = q(.876,.086,.049),sign*SPAR[2]
    f.rod(q(.876,.086,-.754),q(.876,.086,.869),.173,IRON,14)
    for z in (-.591,.689):
        c = q(.876,.086,z)
        f.rod(c-(0,0,.069),c+(0,0,.069),.267,BRONZE,16)
        for i in range(12):
            a=i*pi/6
            u = np.array((cos(a),sin(a),0))
            f.spar(c+.241*u,c+.315*u,.071,.088,BRASS,(0,0,1),0)
        bolt(f,c+(0,0,.072*np.sign(z)),(0,0,np.sign(z)),.18)
    f.spar(root+(0,0,.331),sign*SPAR[0],.18,.254,BRONZE,(0,0,1))
    f.spar(root-(0,0,.366),sign*TRAIL[0],.179,.211,BRONZE,(0,1,0))
    stay(f,root+(0,0,.539),sign*SPAR[3],.024,.041,IRON)
    a,b=q(.991,-.076,0),elbow-(0,.084,0)
    f.rod(a,b,.086,BRASS,12)
    f.turned(a,between(a,b,.606),[(0,.153),(.067,.164),(.154,.125),(.833,.133),(.967,.181),(1,.159)],IRON)
    for t in (.061,.477):
        f.rod(between(a,b,t),between(a,b,t+.059),.16,BRONZE,10)
    for j in (1,2,3):
        stay(f,root-(0,0,.48),sign*TRAIL[j],.02,.019,IRON)


def sockets(f):
    # The fixed clevis straddles the moving gear on a shared longitudinal axle.
    for side in SIDES:
        x = 2.556*side
        f.rod((x,1.056,-.729),(x,1.056,1.327),.091,IRON,12)
        for s in SIDES:
            z=.299+s*.973
            p=np.array((side*2.014,1.056,z))
            f.rod(p-(side*.237,0,0),(x,1.056,z),.123,WALNUT,12)
            f.rod(p+(side*.021,0,0),p+(side*.186,0,0),.166,BRONZE,12)
            f.spar(p-(0,.68,0),(x,1.056,z),.144,.131,IRON)
            f.rod((x,1.056,z-.094),(x,1.056,z+.094),.176,BRONZE,12)
            bolt(f,(x,1.056,z+.096*s),(0,0,s),.126)


def cutter():
    hull = Yard('Cutter')
    for build in (shell,cabin,controls,working_deck,sockets,rig):
        build(hull)
    counts = {hull.name: hull.save()}
    for name, make in [('Port',lambda f: wing(f,-1)), ('Starboard',lambda f: wing(f,1)),
                       ('CutterWheel',wheel), ('CutterTiller',tiller),
                       ('CutterNeedle',needle), ('CutterThrottle',throttle)]:
        part = Yard(name)
        make(part)
        counts[name] = part.save()
    return counts


if __name__=='__main__':
    print(cutter())
