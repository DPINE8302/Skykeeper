"""Small-scale construction tools for the orchard. Coordinates are cottage-local metres."""
from craft import Craft, ink, tone, glass, light
from math import cos, sin, pi, tau, hypot, sqrt, atan2, degrees
from random import Random

# Stone from a pale marine bed, its ochre subcrop and the quarry's blue-grey beds.
HONEY = ink('#dfc497', 'ashlar')
PEACH = ink('#dbb58a', 'ashlar')
BONE = ink('#ead5ae', 'ashlar')
BUTTER = ink('#dfc09c', 'ashlar')
MASON = (HONEY, BONE, BUTTER, HONEY, PEACH)
LIME = ink('#a58c69', 'mortar')
CHINK = ink('#77644f', 'mortar')
WEATHER = ink('#b69e81', 'rubble')
DAMP = ink('#807863', 'wet')
ROCK = ink('#af9d8a', 'rock')
SHALE = ink('#756c64', 'rock')
SOIL = ink('#8c6444', 'loam')
GRAVEL = ink('#be9567', 'gravel')
SILT = ink('#604631', 'loam')
MOSS = ink('#708132', 'moss')
GILT = ink('#f4b54a', 'brass')
BRASS = ink('#c88835', 'brass')
BRONZE = ink('#955d2a', 'brass')
OXIDE = ink('#4b6755', 'brass')
IRON = ink('#584735', 'iron')
CEDAR = ink('#a56537', 'oak')
PEG = ink('#663a20', 'oak')
LARCH = ink('#c48952', 'pine')
JUTE = ink('#d5a364', 'linen')
CROCK = ink('#be633e', 'tile')
GLAZE = ink('#1d687a', 'enamel')
INDIGO = ink('#123778', 'enamel')
AZURE = ink('#164d93', 'enamel')
LAPIS = ink('#214587', 'enamel')


def add(a, b):
    return a[0]+b[0], a[1]+b[1], a[2]+b[2]


def diff(a, b):
    return a[0]-b[0], a[1]-b[1], a[2]-b[2]


def mul(a, s):
    return a[0]*s, a[1]*s, a[2]*s


def mix(a, b, t):
    return add(a, mul(diff(b, a), t))


def cross(a, b):
    return a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]


def norm(a):
    return mul(a, 1/max(1e-12, hypot(*a)))


def tube(f, points, r, c, n=6, closed=False, end=None):
    """Sweep a parallel-transported section. Stays continuous around bends."""
    sides = [(cos(i*tau/n), sin(i*tau/n)) for i in range(n)]
    old = None
    count = len(points)
    for i, p in enumerate(points):
        a = points[i-1] if i or closed else p
        b = points[(i+1) % count] if i+1 < count or closed else p
        tangent = norm(diff(b, a))
        if not old:
            binormal = (0, 1, 0) if abs(tangent[1]) < .94 else (1, 0, 0)
        normal = norm(cross(binormal, tangent))
        binormal = cross(tangent, normal)
        radius = r if end is None else r + i/(count-1)*(end-r)
        ring = [add(p, add(mul(normal, radius*u), mul(binormal, radius*v))) for u, v in sides]
        if old:
            f.plate(ring, old, c, False, False)
        else:
            first = ring
        old = ring
    if closed:
        f.plate(first, old, c, False, False)
    else:
        f.face(first[::-1], c, False)
        f.face(old, c, False)


def ellipsoid(f, p, w, h, d, c, sides=8, bands=4):
    """Rounded castings, finials, beads and seed heads. Dimensions are radii."""
    x,y,z = p
    old = None
    for i in range(1, bands):
        lat = pi*(i/bands-.5)
        ring = [(x+w*cos(lat)*sin(t*tau/sides), y+h*sin(lat), z+d*cos(lat)*cos(t*tau/sides))
                for t in range(sides)]
        if old:
            f.plate(ring, old, c, False, False)
        else:
            for j in range(sides):
                f.face([ring[j],ring[j-1],(x,y-h,z)], c, False)
        old = ring
    for j in range(sides):
        f.face([old[j-1],old[j],(x,y+h,z)], c, False)


def edge(f, x, z, a, b, y, h, width, c, bevel=.012, chip=.14):
    """Laid along a segment in plan, centre at y."""
    f.block((x+a)*.5, y, (z+b)*.5, hypot(a-x,b-z), h, width, c, False,
            degrees(atan2(z-b,a-x)), bevel, chip)


def flag(f, pts, y, depth, bevel, c, fall=0.):
    """Inset a convex stone's upper arris, including the ends of broken steps."""
    n = len(pts)
    if sum(pts[j-1][0]*p[1]-p[0]*pts[j-1][1] for j,p in enumerate(pts)) > 0:
        pts = list(reversed(pts))
    x0 = sum(x for x,z in pts)/n
    z0 = sum(z for x,z in pts)/n
    def point(x, z, drop):
        return x, y+(x-x0)*fall-drop, z
    face = []
    for j, (x,z) in enumerate(pts):
        dx, dz = 0, 0
        for u,v in (pts[j-1], pts[(j+1)%n]):
            s = min(.31, bevel/max(.001,hypot(u-x,v-z)))
            dx += (u-x)*s
            dz += (v-z)*s
        face.append(point(x+dx, z+dz, 0))
    shoulder = [point(x,z,bevel) for x,z in pts]
    f.face(face,c,False)
    f.plate(face, shoulder, c, False, False)
    f.plate(shoulder, [point(x,z,depth) for x,z in pts], tone(c,.93), False, False)


def ashlar(f, x, y, z, w, h, d, c, bevel=.018, chip=.25, yaw=0):
    if f.level:
        f.box(x,y,z,w,h,d,c,False,yaw)
    else:
        f.block(x,y,z,w,h,d,c,False,yaw,bevel,chip)


def split(start, end, step, rng, wobble=.24):
    n = max(1, round((end-start)/step))
    step = (end-start)/n
    return [start]+[start+(i+rng.uniform(-wobble,wobble))*step for i in range(1,n)]+[end]
