"""Small-boat joinery for cutter.py. All distances and grain UVs are in metres.

The vessel is one opaque draw per moving part. Pack the material class in the
reserved high bytes of the existing response channel. For the two kinds of
sail, the unused metallic byte carries the amount of slack at each stitch.
"""
from math import pi, sin, cos
from typing import NamedTuple
import numpy as np
import pack


class Paint(NamedTuple):
    rgb: tuple
    response: tuple

    def shift(self, factor):
        return Paint(tuple(min(255, round(c*factor)) for c in self.rgb), self.response)


def paint(rgb, material=250, metallic=0, rough=145, glow=0):
    return Paint(tuple(bytes.fromhex(rgb)), (material, metallic, rough, glow))


# Cold blue-green planking, hot well-worn brightwork and waxed fir.
SEA = paint("207682", 253, 0, 103)
DEEP = paint("134558", 253, 0, 116)
CAP = paint("286373", 253, 0, 101)
FIR = paint("b27341")
OAK = paint("724129")
WALNUT = paint("492b20")
TAR = paint("2b2220", 250, 0, 211)
LACQUER = paint("915029", 250, 0, 87)
BRASS = paint("f2c477", 251, 254, 87)
BRONZE = paint("d4914f", 251, 244, 111)
IRON = paint("716762", 251, 232, 135)
SILK = paint("f2dfbb", 249, 0, 200)
WING = paint("f0d5a2", 248, 0, 208)
HEMP = paint("ad804c", 252, 0, 192)
ROPE = paint("63422a", 252, 0, 208)
LAMP = paint("ffbd65", 0, 0, 54, 239)
PANE = paint("ffb45a", 0, 0, 68, 153)
ENAMEL = paint("154268", 0, 32, 68)
IVORY = paint("e5d4ad", 0, 0, 104)
SIGNAL = paint("ff4919", 0, 0, 84, 31)


def unit(a):
    return a / max(np.linalg.norm(a), 1e-9)


def basis(tangent, guide=None):
    """Right handed radial frame. The guide sets the first spoke direction."""
    if guide is None:
        guide = (0., 1., 0.) if abs(tangent[1]) < .94 else (1., 0., 0.)
    v = unit(np.cross(tangent, guide))
    return np.cross(v, tangent), v


def between(a, b, t):
    return (1-t)*np.asarray(a) + t*np.asarray(b)


def roundel(centre, axis, radius, count=24, start=0, sweep=2*pi, guide=None):
    u, v = basis(unit(np.array(axis)), guide)
    return [centre + radius*(u*cos(a)+v*sin(a)) for a in np.linspace(start, start+sweep, count+1)]


def distances(a, axis=0):
    d = np.linalg.norm(np.diff(a, axis=axis), axis=-1)
    return np.cumsum(np.concatenate([np.take(d, [0], axis=axis)*0, d], axis=axis), axis=axis)


class Yard:
    def __init__(self, name):
        self.name = name
        self.count = 0
        self.verts = []
        self.tris = []

    def surface(self, points, paint, uv=None, slack=None, invert=False, seam=False):
        """Longitudinal grid. Share vertices along the planks and between ribs."""
        p = np.asarray(points, dtype=float)
        rows, cols, _ = p.shape
        data = np.zeros((rows, cols), pack.DT)
        data['p'] = p
        data['color'][:, :, :3] = paint.rgb
        data['color'][:, :, 3] = 230
        data['pbr'] = paint.response
        if slack is not None:
            data['pbr'][:, :, 1] = np.clip(np.array(slack)*255, 0, 255)
        if uv is not None:
            data['uv'] = uv
        else:
            data['uv'][:, :, 0] = distances(p.mean(axis=1))[:, None]
            data['uv'][:, :, 1] = distances(p, 1)
        # Finite differences keep reflections continuous around lathes.
        du = np.gradient(p, axis=0)
        dv = np.gradient(p, axis=1)
        if seam:
            dv[:, 0] = dv[:, -1] = p[:, 1]-p[:, -2]
        normal = np.cross(du, dv)
        normal /= np.maximum(1e-9, np.linalg.norm(normal, axis=-1, keepdims=True))
        data['n'][:, :, :3] = np.rint(normal * (-127 if invert else 127))
        data['n'][:, :, 3] = 127
        q = np.arange(data.size, dtype="u4").reshape(data.shape)[:-1, :-1].reshape(-1)
        grid = np.array([[0, cols, cols+1], [0, cols+1, 1]], dtype="u4")
        tri = q[:, None, None] + grid[None]
        self.add(data, tri[..., ::-1] if invert else tri)

    def add(self, data, tri):
        self.verts.append(data.ravel())
        self.tris.append(tri.reshape(-1, 3)+self.count)
        self.count += data.size

    def panel(self, corners, paint, normal=None):
        """Convex cap with independent end-grain normals."""
        p = np.asarray(corners, dtype=float)
        n = unit(np.cross(p[1]-p[0], p[2]-p[0]))
        if normal is not None and np.dot(n, normal) < 0:
            n = -n
            p = p[::-1]
        data = np.zeros(len(p), pack.DT)
        data['p'] = p
        data['color'][:, :3] = paint.rgb
        data['color'][:, 3] = 230
        data['n'][:, :3] = np.rint(n*127)
        data['n'][:, 3] = 127
        data['pbr'] = paint.response
        if paint.response[0] == 250:
            data['pbr'][:, 0] = 247   # cut timber
        data['uv'] = (p-p.mean(axis=0)) @ np.stack(basis(n)).T
        s = np.arange(1, len(p)-1, dtype="u4")
        self.add(data, np.stack((s*0, s, s+1), axis=1))

    def rail(self, path, radius, paint, sides=8, caps=True, guide=None, closed=False):
        """A continuous spar, cable, lathing or beaded moulding."""
        path = np.asarray(path, dtype=float)
        direction = np.gradient(path, axis=0)
        if closed:
            direction[0] = direction[-1] = path[1]-path[-2]
        radii = np.broadcast_to(radius, (len(path),))
        direction /= np.maximum(1e-9, np.linalg.norm(direction, axis=1)[:, None])
        # Parallel transport prevents a twist discontinuity at the top of an arch.
        x, _ = basis(direction[0], guide)
        axes = []
        for tangent in direction:
            x = unit(x - tangent*np.dot(x, tangent))
            axes.append(x)
        u = np.asarray(axes)
        v = np.cross(direction, u)
        angles = np.linspace(0, 2*pi, sides+1)
        ring = u[:, None]*np.cos(angles)[None, :, None] + v[:, None]*np.sin(angles)[None, :, None]
        p = path[:, None]+radii[:, None, None]*ring
        # Constant perimeter parameter around tapered sections and lathed beads.
        uv = np.zeros((len(path), sides+1, 2))
        uv[:, :, 0] = distances(path)[:, None]
        uv[:, :, 1] = angles[None]*np.mean(radii)
        self.surface(p, paint, uv=uv, seam=True, invert=True)
        if not closed and caps:
            self.panel(p[0, :-1], paint, -direction[0])
            self.panel(p[-1, :-1], paint, direction[-1])

    def rod(self, a, b, radius, paint, sides=8, caps=True):
        self.rail([a, b], radius, paint, sides, caps)

    def turned(self, a, b, profile, paint, sides=12):
        """Profile stations use fractions of the shaft length and absolute radii."""
        self.rail([between(a, b, s) for s, _ in profile], [r for _, r in profile], paint, sides)

    def rim(self, centre, axis, radius, thickness, paint, segments=24, sides=7):
        pts = roundel(centre, axis, radius, segments)
        self.rail(pts, thickness, paint, sides, closed=True, guide=axis)

    def spar(self, a, b, width, height, paint, guide=None, bevel=.08):
        """Rectangular timber with an eased arris down each edge."""
        direction = unit(np.asarray(b)-a)
        u, v = basis(direction, guide)
        w, h = width/2, height/2
        c = min(w, h)*bevel*2
        corners = [(w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c),(-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c)]
        if not c:
            corners = corners[::2]
        rim = np.asarray([u*x+v*y for x, y in corners])
        a, b = rim+a, rim+b
        self.panel(a, paint, -direction)
        self.panel(b, paint, direction)
        # Split the flat sides at the arris so a broad face stays planar.
        for i in range(len(a)):
            self.surface([[a[i-1], a[i]], [b[i-1], b[i]]], paint, invert=True)

    def box(self, center, size, paint, bevel=.08):
        axis = int(np.argmax(size))
        offset = np.eye(3)[axis]*size[axis]*.5
        self.spar(center-offset, center+offset, size[(axis+1)%3], size[(axis+2)%3],
                  paint, np.eye(3)[(axis+1)%3], bevel)

    def save(self):
        vertices = np.concatenate(self.verts)
        triangles = np.concatenate(self.tris)
        a, b, c = vertices['p'][triangles].transpose(1, 0, 2)
        face = np.cross(b-a, c-a)
        normal = vertices['n'][:, :3][triangles].mean(axis=1)
        good = (np.linalg.norm(face, axis=1) > 1e-9) & ((face*normal).sum(axis=1) > 0)
        if not np.all(good):
            raise ValueError(f"{self.name}: {len(good)-good.sum()} folded or zero area triangles")
        if (pack.CACHE/'sky.dylib').exists():
            pack.bake(vertices, triangles, 24)
            # Indirect light bounces from the deck and through the membrane.
            ao = vertices['color'][:, 3]
            ao[:] = 53+.79*ao
            sails = (vertices['pbr'][:, 0] == 248) | (vertices['pbr'][:, 0] == 249)
            ao[sails] = 190+.25*ao[sails]
        pack.write(self.name+'-0', vertices, triangles, np.zeros(0, 'u4'))
        return len(triangles)
