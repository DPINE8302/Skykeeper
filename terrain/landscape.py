"""RF-03. Rebuild the watershed proposal using metre coordinates and the gameplay anchors."""
import landforms
import coast
import floodplain
import country
import streets
import trails
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import CubicSpline, PchipInterpolator, RBFInterpolator
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / 'docs/data'
atlas = json.loads((DATA / 'blueprint.json').read_text())
sites = atlas['world']['sites']
n = 1025
z, x = np.mgrid[-2304:2304:1025j, -4096:4096:1025j]
rng = np.random.default_rng(20261216)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def mix(a, b, t):
    return a + (b-a)*t


def noise(scale):
    grid = rng.standard_normal((int(4608/scale)+5, int(8192/scale)+5))
    return nd.map_coordinates(grid, [(z+2304)/scale+2, (x+4096)/scale+2], order=3)


def sample(field, px, pz):
    return nd.map_coordinates(field, [(np.atleast_1d(pz)+2304)*(field.shape[0]-1)/4608, (np.atleast_1d(px)+4096)*(field.shape[1]-1)/8192], order=1)


large, medium, small, fine = [noise(s) for s in (290, 95, 32, 12)]
land,distance = coast.margin(x,z,large,medium,small,fine)

# Establish the connected country before the rupture. Broad passes between towns,
# high ridges around the eastern snowfields, lower saddles at the two lake outlets.
controls = [
    (-3800,-1400,275),(-3400,400,410),(-3050,1200,575),(-2550,1550,660),
    (-1700,1650,670),(-1050,1850,770),(-250,1780,870),(380,1610,795),
    (900,1830,1010),(1540,1630,990),(2120,1790,1200),(2870,1800,1180),
    (3370,1600,1050),(3210,1080,838),(3530,440,701),(3010,-80,585),
    (2380,-270,595),(2060,-950,605),(1650,-1440,545),(900,-1430,495),
    (350,-1450,423),(-520,-1370,350),(-1160,-1230,310),(-1720,-1470,195),
    (-2400,-1680,164),(-2740,-1240,303),(-2240,-1040,290),(-1950,-720,291),
    (-1460,-730,300),(-670,-770,357),(-20,-900,432),(430,-670,497),
    (1090,-490,475),(1660,-480,517),(2110,400,597),(1460,105,491),
    (80,310,537),(-365,850,587),(-1000,885,577),(-2070,1000,529),
    (-1820,125,476),(-2330,63,434),(-2660,400,392),(-2750,755,425),
    (1080,1140,725),(2900,700,745),(2780,170,643),(1450,-1180,424),
    (-3620,-380,360),(-750,-235,421),(-1350,-345,378),(-510,-500,390)]
controls += [(s['x'],s['z'],s['y']) for s in sites.values() if s['layer']=='ground']
points = np.array(controls)
coarse = RBFInterpolator(points[:,:2], points[:,2], smoothing=12000)
h = coarse(np.c_[x[::8,::8].ravel(), z[::8,::8].ravel()]).reshape(129,129)
h = nd.zoom(h, n/129, order=3)
h = landforms.ranges(x,z,h,large,medium,small,fine)
h = nd.gaussian_filter(h,(1.18,.7))
# Spurs taper into cloud cliffs. Hold the low river outlets above the lip.
apron=smooth((distance-12)/(164+np.clip(medium*51,-63,86)))
h -= (43+np.maximum(0,h-330)*.31+11*small)*(1-apron)
h = np.maximum(h,95)
# A physically small, deep break near the aqueduct. Taper both ends into intact rock.
axis = CubicSpline([480,690,895,1020,1260,1450,1610,1780,2010],
                   [-4,-46,-63,-128,-169,-241,-284,-267,-325])
along = np.clip(x,480,2010)
offset = z-axis(along) + 9*small + 3*fine
width = (90 + 9*medium + 10*np.sin(x/93))*np.sqrt(smooth((x-480)/350)*smooth((2010-x)/360))
fault = smooth((width-np.abs(offset)+28)/62)*smooth((x-480)/260)*smooth((2010-x)/280)
floor = 151 + 16*medium + 5*small + .00019*(x-1450)**2 + 22*(offset/100)**2
# Offset strata, half-height ledges and a talus foot above the plunge pool.
fault = .45*smooth((fault-.045)/.32)+.35*smooth((fault-.45)/.25)+.20*smooth((fault-.72)/.28)
before = h.copy()
h = mix(h, np.minimum(h, floor), fault)
scar = (before-h > 10) & land
assert scar.sum()/land.sum() < .015
water = np.zeros_like(h)

# X, Z, water elevation, half-width. The trunk passes west of the broken lip.
# A short distributary falls beside the blue arch. Its pool drains underground.
trunk = [
    (2490,1630,1008,15),(2462,1590,1008,10),(2439,1552,989,8),
    (2412,1510,965,12),(2425,1460,929,9),(2428,1410,897,10),
    (2390,1353,866,14),(2360,1280,814,8),(2307,1253,784,11),
    (2260,1190,754,14),(2284,1113,714,10),(2280,1050,696,16),
    (2190,913,649,12),(2040,805,607,19),(2050,661,582,20),
    (1980,550,551,21),(1825,459,526,22),(1790,301,498,21),
    (1680,180,475,23),(1460,125,461,24),(1330,145,455,22),
    (1210,100,449,24),(1030,155,442,22),(863,155,436,23),
    (702,93,430,22),(520,61,425,24),(390,-43,420,23),
    (207,-70,413,24),(53,-132,406,24),(-104,-195,397,26),
    (-231,-317,386,25),(-413,-435,380,27),(-601,-460,371,25),
    (-875,-279,359,23),(-1060,-391,344,25),(-1320,-406,333,23),
    (-1540,-533,324,22),(-1785,-491,319,23),(-1980,-600,314,20),
    (-2190,-551,311,20),(-2335,-689,308,18),(-2455,-735,305,19),
    (-2504,-788,303,20),(-2430,-876,300,22),(-2240,-865,294,21),
    (-2125,-890,280,19),(-2050,-927,260,19),(-1996,-964,241,20),(-1950,-1003,221,21),(-1810,-1070,178,22),
    (-1742,-1121,162,21),(-1700,-1166,160,24),(-1660,-1280,154,25),(-1780,-1380,149,26),
    (-1960,-1430,146,28),(-2080,-1510,144,26)]
falls = [(1460,125,461,11),(1454,73,459,11),(1417,0,454,11),(1433,-85,449,11),
         (1429,-144,444,12),(1429,-162,438,12),(1429,-187,164,13),(1429,-240,154,18)]
# The forest mill has its own descending tributary.
mill = [(-855,594,488,15),(-928,442,467,15),(-890,320,459,15),
        (-862,215,446,15),(-993,138,436,15),(-1136,96,424,15),(-1111,38,419,15),
        (-1057,-58,409,15),(-1009,-148,382,15),(-875,-279,359,15)]


def channel(controls, valley):
    global h, water
    a = np.array(controls)
    s = np.r_[0,np.cumsum(np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1))]
    u = np.linspace(0,s[-1],int(s[-1])+1)
    center = CubicSpline(s,a[:,:2])(u)
    level, radius = PchipInterpolator(s,a[:,2:])(u).T
    # Meet the mill on a shared water plane instead of sampling the slanted
    # main-channel surface in reverse across the last metres of the tributary.
    if controls is trunk:
        junction=s[controls.index((-875,-279,359,23))]
        level=359+(level-359)*smooth((np.abs(u-junction)-18)/45)
    assert np.all(np.diff(level) <= 1e-7)
    d, idx = cKDTree(center).query(np.c_[x.ravel(),z.ravel()],distance_upper_bound=valley+60)
    d, idx = d.reshape(h.shape), np.minimum(idx.reshape(h.shape),len(u)-1)
    # Bend curvature determines a gentler inside bar and deeper outside bank.
    vx,vz = np.gradient(center,axis=0).T
    bend = np.clip((vx*np.gradient(vz)-vz*np.gradient(vx))*95,-1,1)
    side = ((z-center[idx,1])*vx[idx]-(x-center[idx,0])*vz[idx])/np.maximum(d,1)
    inside = side*bend[idx]
    edge = d-radius[idx]*(1+.075*small+.10*medium)
    stage = level[idx]
    # Keep the thalweg submerged. Ease banks into a wider V-shaped catchment.
    rise = np.clip(edge,0,valley)
    bottom = stage - 4.2 + .34*np.clip(edge+12,0,18) + .18*rise + .001*rise**2
    bottom -= 4*smooth(-edge/12)
    bottom += inside*(2.7*np.exp(-np.square(edge/12))-5*smooth(rise/28))
    bottom += smooth(rise/40)*(3*small+fine)
    zone = 1-smooth((rise-12)/(valley-12))
    zone = np.where((water>0) & (edge>0),0,zone)
    if valley > 150:
        # A high ice-cut trough. The rock walls flare outward from a broad floor
        # and shed material along irregular spurs. The lower river remains fluvial.
        glacial = smooth((stage-580)/210)*smooth((z-580)/280)
        foot = np.maximum(0,rise-53-9*medium-4*small)
        trough = stage+2+.067*rise+.013*foot**2+medium*4+small*2
        bottom = mix(bottom,trough,glacial*smooth((rise-8)/30))
    if valley > 100:
        # Above the bank form a low floodplain, then a second, older terrace.
        broad = smooth((520-stage)/165)
        shoulder = stage+2+.043*rise+4*smooth((rise-46)/13)+7*smooth((rise-103)/19)+small*.64
        bottom = mix(bottom,shoulder,broad*smooth(rise/25))
    h = mix(h,bottom,zone)
    water = np.where(edge<10,stage,water)



def lake(cx,cz,rx,rz,angle,stage,depth):
    global h,water
    c,s = np.cos(angle),np.sin(angle)
    dx,dz = x-cx,z-cz
    u,v = (dx*c+dz*s)/rx,(dz*c-dx*s)/rz
    radial = np.hypot(u,v)
    if rx>300:
        # Headlands shelter the working quay and the observatory shore.
        theta = np.arctan2(v,u)
        radial += .067*np.sin(3*theta)+.054*np.cos(5*theta)+.029*np.sin(8*theta)+.024*large
    edge = (radial-1)*rz - (medium*min(16,rz*.07)+small*3)
    bed = stage + np.clip(edge*.27,-depth,30) + np.minimum(0,radial-1)*4
    h = mix(h,bed,1-smooth((edge-8)/90))
    water = np.where(edge<12,stage,water)


lake(-2650,393,433,198,.075,364,24)
lake(1620,-1140,528,182,.38,402,27)
lake(-2125,-1515,148,82,-.15,144,13)
lake(2490,1650,62,42,.25,1008,10)
channel(mill,108)
channel(trunk,174)
channel(falls,44)
# Only the south side joins the pool. Keep the lip and the plunge face intact.
north_bank = h.copy(),water.copy()
lake(1429,-253,60,44,0,154,11)
h = mix(north_bank[0],h,smooth((-z-194)/29))
water = np.where(z>-202, north_bank[1],water)
# Preserve the cascade bed at the transition into the pool.
h = np.where((water>0) & (np.abs(x-1429)<14) & (z < -135) & (z > -228), np.minimum(h, water-4), h)
h,area = landforms.erode(h,land,water,scar,distance)
h = landforms.shelves(x,z,h,water,sites,large,medium,small)
# Keep the edges of the water guide buried in the banks. Water outside
# a channel must never stop in mid-air, even on the diagonal of a bend.
fringe = (water>0) & ~nd.binary_erosion(water>0,structure=np.ones((3,3)))
h[fringe] = np.maximum(h[fringe], water[fringe]+.4)
assert not np.any((water>0)&(~land)), "Coast crosses water"
h[~land] = 0
water[~land] = 0
print('Fault footprint before grading',round(scar.sum()*36/1e6,3),round(100*scar.sum()/land.sum(),3))
h,land,water,pads,area = landforms.finish(x,z,h,land,water,area,atlas['production']['buildings'],sites)
zz,xx=np.mgrid[-2304:2304:2049j,-4096:4096:2049j].astype('f')
floodplain.shape(xx,zz,h,water,land,pads)
# Resampling onto the final collider grid can leave tiny pools along a
# diagonal. Keep only connected channels and bury every outer mesh edge.
fringe=(water>0)&~nd.binary_erosion(water>0,structure=np.ones((3,3)))
h[fringe]=np.maximum(h[fringe],water[fringe]+.16)
groups,_=nd.label(water>h,structure=np.ones((3,3)))
small_pool=(groups>0)&(np.bincount(groups.ravel())[groups]<100)
h[small_pool]=water[small_pool]+.16
area=country.shape(xx,zz,h,water,land,pads,sites)
# Search a preliminary network on the same quantized samples Unity will read.
# The final search runs independently on the saved, graded terrain.
def quantize(field):
    return np.rint(field*65535/1600).astype('<u2')*(1600/65535)
proposed,_=trails.plan(atlas, quantize(h), quantize(water))
streets.fit(h,water,pads,sites,proposed)
streets.courts(h,water,atlas)
adjusted,_=trails.plan(atlas, quantize(h), quantize(water))
country.trim_routes(h,water,pads,atlas,adjusted)
water[~land] = 0
assert np.all((h>=0)&(h<1600)), h.max()
for name,route in [('trunk',trunk),('falls',falls),('mill',mill)]:
    a = np.array(route)
    s = np.r_[0,np.cumsum(np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1))]
    px,pz = CubicSpline(s,a[:,:2])(np.arange(0,s[-1],2)).T
    depth = sample(water-h,px,pz)
    print(name,'minimum bed clearance',round(depth.min(),2),'m, dry points',int((depth<=0).sum()), 'at',px[depth.argmin()],pz[depth.argmin()])
    assert np.all(depth > 0), name
    # Quantization and interpolation near confluences allow a few centimetres.
    at=np.argmax(np.diff(sample(water,px,pz)))
    print(name, "max step",np.diff(sample(water,px,pz))[at],px[at],pz[at])
    assert np.max(np.diff(sample(water,px,pz))) < .1, name
for key,p in sites.items():
    m=sample(h,p['x'],p['z'])[0]
    if abs(m-p['y'])>.5:print(key,'surface',round(m,1),'plan',p['y'])
# R = reserved sites, G = concentration of runoff, B = proximity to a bank.
from scipy.ndimage import distance_transform_edt
bank = 1-smooth(distance_transform_edt(water==0,sampling=(2.25,4))/28)
cover = np.rint(255*np.stack([pads,smooth(np.log1p(area/150)/6),bank],axis=-1)).astype('u1')
manifest = {'version':'RF-03 watershed 7','sha256':{}}
for name,values in [('Land.u8',land.astype('u1')),('Relief.raw',h),('Water.raw',water),('Ground.rgb',cover)]:
    if values.dtype != np.uint8: values = np.rint(values*65535/1600).astype('<u2')
    payload = values.tobytes()
    (HERE/name).write_bytes(payload)
    manifest['sha256'][name] = hashlib.sha256(payload).hexdigest()
(HERE/'revision.json').write_text(json.dumps(manifest,indent=2)+'\n')
