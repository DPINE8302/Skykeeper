"""The orchard's old split-sun waylight. +U in the mosaic is cottage +Z."""
from yard_forms import *

PX, PZ = 3.785, -10.076
CAP = 2.024


def dial(f):
    """Square setting bed, radial lapis tesserae, gilt joints and four hammered plates."""
    h = 1.364
    rng = Random('L1 • carver')
    def piece(points, x, depth, c, bevel=.0012):
        # Points are in the mixer's drawing plane, wound towards the road.
        if sum(points[i-1][0]*p[1]-p[0]*points[i-1][1] for i,p in enumerate(points)) < 0:
            points = points[::-1]
        def row(k, inset=0):
            ring = []
            for j,(u,v) in enumerate(points):
                du, dv = 0., 0.
                for a,b in (points[j-1],points[(j+1)%len(points)]):
                    t = min(.2, inset/max(.001,hypot(a-u,b-v)))
                    du += (a-u)*t
                    dv += (b-v)*t
                ring.append((k, h+v+dv, PZ+u+du))
            return ring
        if f.level or not bevel:
            f.plate(row(x-depth),row(x),c,False)
            return
        front = row(x-depth,bevel)
        edge = row(x-depth+bevel)
        f.face(front,c,False)
        f.plate(front,edge,c,False,False)
        f.plate(edge,row(x),c,False,False)

    f.box(3.294,h,PZ,.06,.802,.802,GILT if not f.level else LAPIS,False)
    if not f.level:
        # Each radial course reaches the rectangular corner on a true seam.
        def uv(a,r):
            u,v = cos(a),sin(a)
            outer = .395/max(abs(u),abs(v))
            return (u*((1-r)*.153+r*outer), v*((1-r)*.246+r*outer))
        for j,(r0,r1,n,shift) in enumerate(((.0,.233,20,.5),(.233,.50,24,0),(.50,.758,28,.5),(.758,1.,32,0))):
            for i in range(n):
                a = (i+shift)*tau/n+.008
                b = (i+shift+1)*tau/n-.008
                points = [uv(a,r0+.009),uv(a,r1-.011),uv(b,r1-.011),uv(b,r0+.009)]
                tile = tone(rng.choice((AZURE,LAPIS,INDIGO,LAPIS)),rng.uniform(.92,1.11))
                piece(points,3.27,rng.uniform(.007,.009),tile)
        # Narrow blue glass splines between the four quarters of the disc.
        for s in (-1,1):
            for j in range(5):
                a,b = .049*j+.001,.049*(j+1)-.001
                piece([(-.018,s*a),(.018,s*a),(.018,s*b),(-.018,s*b)],3.27,.008,AZURE)
    # Convex quarter discs keep both the aperture and the reveal physically open.
    n = (22,7,3)[f.level]
    for u in (-1,1):
        for v in (-1,1):
            arc = [(u*.157*cos(t), v*.252*sin(t)) for t in [.013+1.476*j/n for j in range(n+1)]]
            piece([(u*.013,v*.003)]+arc,3.269,.024,GILT if u!=v else tone(GILT,.94),.003)
            if not f.level:
                ellipsoid(f,(3.244,h+v*.034,PZ+u*.038),.003,.008,.008,BRONZE,12,5)
                ellipsoid(f,(3.242,h+v*.034,PZ+u*.038),.0034,.0043,.0043,GILT,10,5)
                for t in (.26,.75,1.27):
                    at=(3.244,h+v*.225*sin(t),PZ+u*.142*cos(t))
                    ellipsoid(f,at,.002,.007,.007,BRONZE,10,4)
                    ellipsoid(f,add(at,(-.0014,0,0)),.004,.0058,.0058,GILT,12,6)
                tube(f,[(3.245,h+v*.243*sin(t),PZ+u*.151*cos(t))
                        for t in [.029+1.44*j/18 for j in range(19)]],.0015,GILT,6)
    if f.level<2:
        for s in (-1,1):
            for dy,dz,dh,dd in [(s*.407,0,.024,.84),(0,s*.407,.8,.024)]:
                ashlar(f,3.27,h+dy,PZ+dz,.048,dh,dd,BRASS,.003,0)
            for k in (-1,1):
                ellipsoid(f,(3.245,h+s*.407,PZ+k*.407),.007,.010,.010,GILT,8,4)


def pedestal(f):
    """Bond the light into the pier. The cap has a drip throat and a pitched crown."""
    x,z = PX,PZ
    f.box(x,1,z,1.079,2,1.172,None,True)
    if f.level==2:
        f.box(x,.97,z,.954,1.94,1.14,HONEY,False)
        f.box(x,1.92,z,1.27,.21,1.25,BONE,False)
    else:
        f.box(x,.89,z,.908,1.82,1.08,LIME,False)
        for lo,hi,w,d,col in [(-.13,.17,1.213,1.18,WEATHER),(.18,.40,1.166,1.15,HONEY),
                             (.41,.677,1.065,1.16,BUTTER),(.69,.84,1.088,1.148,HONEY),
                             (.85,.924,1.13,1.155,BONE)]:
            ashlar(f,x,(lo+hi)*.5,z,w,hi-lo,d,col,.017,.053)
        for i in range(3):
            y=.924+(i+.5)*.292
            ashlar(f,x+.032,y,z,.929,.286,1.12,MASON[(i+1)%5],.011,.04)
            for s in (-1,1):
                ashlar(f,3.326,y,z+s*.493,.179,.286,.148,BONE if i else BUTTER,.009,.042)
        ashlar(f,x,1.842,z,1.13,.078,1.157,HONEY,.011,.021)
        ashlar(f,x,1.901,z,1.20,.04,1.19,BUTTER,.006,.009)
        ashlar(f,x,1.968,z,1.26,.112,1.235,BONE,.015,.042)
        if not f.level:
            for s in (-1,1):
                for y in (.4,.846,1.877):
                    tube(f,[(3.255,y,z+s*.575),(4.293,y,z+s*.575)],.009,PEACH,7)
    dial(f)


def lantern(f):
    """Oil reservoir, wick, glass, hinge, grooved uprights, vented canopy and bail."""
    x,z,y = PX,PZ,CAP
    level=f.level
    def revolve(points,c,sides=24):
        f.lathe(x,z,[(y+h,r) for h,r in points],c,max(6,sides//(1+level)))
    def pt(a,h,r):
        return x+r*sin(a),y+h,z+r*cos(a)
    if level==2:
        revolve([(0,.197),(.128,.107),(.191,.224),(.218,.232)],BRASS,21)
        revolve([(.204,.213),(.645,.227)],light,21)
        revolve([(.63,.266),(.72,.27),(.824,.074),(.92,.01)],BRASS,21)
        return
    ashlar(f,x,y+.022,z,.434,.044,.434,BRONZE,.009,0)
    ashlar(f,x,y+.050,z,.402,.024,.402,GILT,.004,0)
    revolve([(.055,.193),(.069,.193),(.087,.148),(.092,.117),(.11,.106),(.132,.106),
             (.153,.136),(.19,.189),(.213,.229),(.23,.229),(.237,.216),(.237,.003)],BRASS)
    for h,r,H in [(.102,.13,.018),(.144,.135,.013),(.205,.231,.009),(.232,.224,.012)]:
        revolve([(h,r-.012),(h+.003,r),(h+H-.003,r),(h+H,r-.012)],GILT)
    # Reservoir, wick collar and fluted, luminous inner chimney.
    revolve([(.230,.132),(.268,.139),(.285,.138),(.317,.068),(.344,.068),(.351,.044)],BRONZE)
    revolve([(.282,.141),(.299,.141),(.308,.099)],BRASS)
    revolve([(.337,.038),(.363,.082),(.406,.105),(.446,.111),(.48,.105),(.508,.089),(.531,.079),(.629,.073)],light,20)
    n=6
    for i in range(n):
        a,b=tau*i/n,tau*(i+1)/n
        # One clean pane per face. The inner chimney can be seen through this material.
        f.face([pt(a,.241,.207),pt(b,.241,.207),pt(b,.658,.236),pt(a,.658,.236)],glass,False)
        tube(f,[pt(a,.234,.211),pt(a,.660,.24)],.019,BRONZE,8)
        tube(f,[pt(a,.243,.227),pt(a,.644,.256)],.007,GILT,6)
        for h,r in ((.257,.213),(.632,.237)):
            tube(f,[pt(a,h,r),pt(b,h,r)],.01,BRASS,6)
        if not level:
            # The punched head of each strut follows the six scalloped roof panels.
            for h,r in ((.276,.214),(.605,.239)):
                ellipsoid(f,pt(a,h,r),.027,.015,.027,BRASS,8,4)
            for j,k in ((a,1),(b,-1)):
                tube(f,[pt(j,.548,.233),pt(j+.073*k,.6,.23),pt(j+.164*k,.628,.218)],.008,GILT,6)
    revolve([(.630,.223),(.63,.269),(.651,.277),(.675,.277),(.68,.259)],BRONZE,24)
    revolve([(.649,.279),(.656,.282),(.669,.282),(.672,.271)],GILT,24)
    # Canopy and segmented louvres for smoke exhaust.
    revolve([(.673,.27),(.703,.235),(.777,.155),(.803,.095)],BRASS,24)
    revolve([(.798,.101),(.817,.109),(.826,.103),(.826,.056),(.893,.053)],BRONZE)
    for i in range(12):
        a=tau*i/12
        tube(f,[pt(a,.817,.088),pt(a,.880,.086)],.011,BRASS,5)
        if not level:
            tube(f,[pt(a,.674,.275),pt(a,.712,.232),pt(a,.779,.157),pt(a,.804,.098)],.008,GILT,6)
    revolve([(.872,.082),(.873,.112),(.888,.114),(.914,.061),(.945,.036),(.954,.007)],GILT)
    ellipsoid(f,(x,y+.965,z),.031,.032,.031,BRASS,10,5)
    tube(f,[(x,y+1.003+.043*sin(i*tau/16),z+.043*cos(i*tau/16)) for i in range(16)],.008,BRASS,6,True)
    f.box(x,y+.502,z,.397,1.004,.397,None,True)
    if level:
        return
    for s in (-1,1):
        for v in (-1,1):
            ellipsoid(f,(x+.171*s,y+.065,z+.171*v),.015,.011,.015,BRONZE,6,4)
    # Two hinge barrels and a miniature drop latch on the road-facing door.
    for h in (.343,.539):
        c = pt(tau*5/6,h,.242+(h-.34)*.07)
        tube(f,[add(c,(0,-.044,0)),add(c,(0,.044,0))],.012,GILT,8)
        for t in (-.027,.026):
            tube(f,[add(c,(0,t-.005,0)),add(c,(0,t+.005,0))],.015,OXIDE,8)
    x0,_,z0=pt(tau*4/6,.442,.243)
    ashlar(f,x0,y+.446,z0,.041,.069,.052,BRASS,.005,0)
    tube(f,[(x0-.026,y+.428+.029*sin(t*tau/14),z0+.024*cos(t*tau/14)) for t in range(14)],
         .0048,GILT,5,True)
    for i in range(12):
        a=tau*(i+.5)/12
        ellipsoid(f,pt(a,.643,.270),.006,.006,.006,BRASS,6,3)


def waylight(f):
    pedestal(f)
    lantern(f)
