"""Terrain changes for the inhabited continent. Preserve the raw survey and its collider."""
from world import *
from math import ceil
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial import cKDTree
import cv2

original=ground.copy()
# Keep the original cols and shores. Steer the high ridges around them.
reserve=(stage==0).astype('u1')
for path in json.load(open('terrain/trails.json'))['trails']:
    pts=np.array([((q['x']+4096)/4,(q['z']+2304)/2.25)for q in path['points']])
    cv2.polylines(reserve,[pts.round().astype('i')],False,0,4)
buffer=cv2.distanceTransform(reserve,cv2.DIST_L2,5)
buffer=np.clip((buffer-1)/32,0,1)
buffer=buffer**2*(3-2*buffer)

def patch(x,z,w,d,other=stage):
    col=max(1,int((x-w+4096)/4));row=max(1,int((z-d+2304)/2.25))
    ui=min(2047,ceil((x+w+4096)/4));vi=min(2047,ceil((z+d+2304)/2.25))
    a,b=np.meshgrid(np.arange(col,ui)*4-4096-x,np.arange(row,vi)*2.25-2304-z)
    return a,b,ground[row:vi,col:ui],other[row:vi,col:ui]
def fade(t):
    q=np.clip(t,0,1);return q*q*(3-2*q)
def shelf(x,z,y,w,d,feather=12,yaw=0,ellipse=False):
    span=hypot(w+feather,d+feather);a,b,h,_=patch(x,z,span,span)
    a,b=rot(a,b,-yaw)
    if ellipse:dist=(np.sqrt((a/w)**2+(b/d)**2)-1)*min(w,d)
    else:dist=np.maximum(abs(a)-w,abs(b)-d)
    h+=(y-h)*(1-fade(dist/feather))
def mountain(x,z,y,w,d,turn,lean,aspect):
    # The distant serrations share the same limestone bedding, with their
    # flatter ledges facing the basin. Preserve a sliver of air above every tower.
    base=height(x,z,original)
    prominence=.46 if x<-1800 else .41 if x<-400 else .40 if z>1080 else .35
    y=base+prominence*(y-base)
    w*=1.16;d*=1.11
    span=hypot(w,d);a,b,h,weight=patch(x,z,span,span,buffer)
    a,b=rot(a,b,turn);u=a/w;v=b/d
    # A dipping bedding plane, one broken face, a fan of spurs and
    # separate couloirs cut into each chosen massif.
    u+=.057*np.sin(9*v+lean)+.017*np.cos(26*v+13*u)
    v+=.044*np.sin(u*9+aspect)+.021*np.sin(26*u+aspect*4)
    shoulder=np.maximum.reduce([.91*np.abs(u+lean*v)+.58*np.abs(v),np.abs(v)-.2*u,.73*np.abs(u)-.86*v])
    flutes=.071*np.abs(np.sin(u*13+v*4)+.45*np.sin(u*31+v*8))+.02*np.cos(v*51+u*63)
    talus=fade((shoulder-.03)*3)
    knife=shoulder+talus*(flutes-.03)+.026*np.sin((u+.47*v)*81)*np.sin(47*v)*talus
    face=np.maximum(0,1-knife)
    scar=(np.floor(face*13)-face*13)*.033*talus
    base=h-.19*np.maximum(0,y-h)
    peak=base+(y-base)*(face**1.15+scar)
    h+=(np.maximum(h,peak)-h)*fade((1-shoulder)*4)*fade((h-140)*.012)*weight
def move(id,x,y,z,angle):
    b=plans[id];b['doorXZ']=[x,z];b['y']=y;b['yawIn']=angle
    b['centre']=list(pos(x,z,angle,b['width']/2-b['doorX'],b['depth']/2))
def relocate():
    marks.update({'L-01':('LM01',0,-31.65,0,1.18),'B-01':('LM02',0,-49.903,0,1.05),'C-09':('LM03',0,-8.479,.129,1.12)})
    move('L-01',-3464,355,-994,285)
    move('L-11',-3454,355,-1021,202)
    move('L-06',-2465,314,-569,318)
    move('L-07',-2396,313,-621,123)
    move('B-01',-2947,373,604,0)
    move('B-11',-2995,382,636,292)
    move('B-10',-2901,378,637,58)
    move('B-16',-3007,374,589,239)
    move('C-09',-1016,477,447,0)
    move('C-10',-1047,467,391,245)
    move('K-13',1394,663,925,270);move('K-14',1516,663,940,90)
    move('K-01',1456,670,976,0)
    move('S-01',-793,732,1672,90)
    move('R-01',1568,191,-280,180)
    # The harbour cranes share one continuous load-bearing quay.
    sites['B3'].update(x=-2947,z=597,y=373)
    sites['C5'].update(x=-1016,z=420,y=474)
    sites['K4'].update(x=1456,z=944,y=663)
    sites['S4'].update(x=-816,z=1672,y=727)
def carve(points):
    # Each key includes stage and wetted half-width at a hand-set cross section.
    a=np.asarray(points);length=np.cumsum(np.r_[0,np.linalg.norm(np.diff(a[:,[0,2]],axis=0),axis=1)])
    t=np.linspace(0,length[-1],ceil(length[-1]/1.4))
    samples=CubicSpline(length,a,axis=0)(t)
    samples[:,1]=PchipInterpolator(length,a[:,1])(t)
    x,y,z,r=samples.T;cx=x.mean();cz=z.mean()
    u,v,h,_=patch(cx,cz,np.abs(x-cx).max()+45,np.abs(z-cz).max()+45)
    d,i=cKDTree(samples[:,[0,2]]).query(np.stack([u+cx,v+cz],axis=-1))
    cut=d/r[i]
    profile=y[i]-2.69+3.38*cut**1.52
    h+=(profile-h)*(1-fade((cut-.82)/1.34))
    return samples
brook=[(-2506,320,-385,3),(-2481,319,-411,6),(-2430,317,-450,9),(-2444,315,-491,9),(-2404,313.7,-531,9),(-2420,313.2,-574,12),(-2424,313,-600,12),(-2431,312.7,-609,12),(-2438,308,-614,12),(-2450,307.7,-645,16),(-2448,307.3,-677,14),(-2439,306.8,-697,14),(-2421,306.23,-718,11)]
cataract=[(-1015,477,451,4),(-1001,475,434,5),(-997,474,410,7),(-990,473.7,396,8),(-987,459,389,10),(-995,458.4,356,12),(-974,457.8,320,8),(-965,457.3,296,9),(-958,443.8,289,10),(-940,442.2,258,12),(-936,440.8,217,9),(-927,439.2,185,13),(-952,438.15,149,12)]
def shape():
    relocate()
    # Outlying limestone teeth in the west and a cold spine beyond the Crown.
    for p in [(-3390,-86,685,310,214,-24,.12,2),(-2950,39,821,338,146,27,.45,1),
              (-2610,6,936,415,190,15,-.3,1),(-2395,-24,802,311,168,22,-.11,4),
              (-2270,210,1079,413,300,28,.13,5),(-2100,382,926,392,294,34,.4,8),
              (-3250,932,934,351,260,-39,-.17,2),(-3076,1117,896,305,234,-11,-.24,1),
              (-2640,1109,789,345,310,27,.17,5),(-1874,472,973,248,196,-33,-.23,4),
              (-1394,803,1130,349,253,13,.09,6),(-937,815,1006,322,265,19,-.31,9),
              (-451,559,1050,210,270,-32,.05,5),(-325,1645,1248,271,352,46,.12,1),
              (-59,1832,1393,405,336,31,.08,4),(307,1618,1382,328,404,18,.23,3),
              (769,1658,1512,493,461,-21,.17,5),(944,1539,1365,358,422,-43,-.24,1),
              (1190,1617,1483,458,369,-28,.2,6),(1457,1776,1548,536,368,42,.18,9),
              (1887,1558,1460,419,541,-48,-.17,3),(2276,1848,1591,566,401,0,.25,2),
              (2380,725,1295,435,371,-21,.28,6),(775,-510,982,307,298,38,-.31,7),
              (1032,-289,941,319,201,10,.12,1),(1778,-741,1094,327,292,34,.29,3),
              (2063,-901,976,370,226,21,.14,5)]:mountain(*p)
    for id,b in plans.items():
        x,z=b['centre'];y=b['y']
        if b['site'] in ('R5','M5','L5','C3'):continue
        if id not in marks:shelf(x,z,y,b['width']/2+2,b['depth']/2+3,9,b['yawIn'])
    for x,z,y,w,d,blend,turn in [
        (-3502,-984,355,26,34,11,285),(-2947,637,373,32,38,13,0),
        (-1016,457,477,22,19,6,0),(-1057,426,469,16,15,9,-19),(-761,1672,732,27,34,9,90),
        (-813,1672,727,8,10,9,90),(1172,-702,432,22,29,7,15),
        (1456,1031,670,65,57,18,0),(1456,947,663,58,14,12,0),
        (1568,-286,191,21,25,5,0),(-1111,1550,694,45,92,16,15),
        (1334,-1036,404.9,23,25,12,0),(1456,1164,713,88,66,31,0)]:shelf(x,z,y,w,d,blend,turn)
    # Wine terraces west of the mill, built along the contour.
    for i,(x,z,y,w,d) in enumerate([(-2610,-562,321,31,13),(-2654,-521,324,24,11),(-2702,-479,329,35,13),(-2760,-439,336,47,14),(-2832,-406,345,56,13)]):
        shelf(x,z,y,w,d,6,-18)
    # Channels incise the old terraces last. Retain a full-width walk to each door.
    a=carve(brook);b=carve(cataract)
    # Flats connecting the new civic front to the older shoreline.
    for x,z,y,w,d in [(-3051,528,370,49,13),(-2985,555,373,35,18),(-2946,586,373,27,18),(-3114,434,367,23,28),(-3055,284,367,18,11)]:
        shelf(x,z,y,w,d,9)
    for t in [(-1000,436,476,6,4),(-1017,442,477,9,12),(-1017,423,474,11,6)]:
        shelf(*t,feather=6)
    # Crown's three terraces share an unbroken ceremonial ascent.
    for z,y in [(839,625),(884,643),(938,663),(1023,670)]:
        shelf(1456,z,y,62 if z<960 else 69,16 if z<960 else 53,15)
    # Carve continuous, even grades beneath and alongside the ceremonial stair.
    for control,w,blend in [
        ([(1255,619,779),(1286,621,794),(1360,620,803),(1410,622,814),(1456,624,825)],16,38),
        ([(1456,624.56,817),(1456,624.6,844),(1456,642.65,878),(1456,642.68,890),(1456,662.59,931),(1456,662.8,948),(1456,669.7,967),(1456,669.74,976)],12,10),
        ([(-1152,671.74,1424),(-1151,672.35,1426),(-1140,683.67,1447),(-1134,693.71,1466)],7,12),
        ([(-1016,474,420),(-1016,477,434),(-1016,477,448)],7,6),
        ([(-818,727,1672),(-810,727,1672),(-804,727.7,1672),(-795,731.7,1672),(-793,732,1672)],8,7)]:
        incline(control,w,blend)
    commit_terrain()
    return a,b
def incline(control,width,blend):
    xx,yy,zz=np.asarray(control).T
    mx,mz=xx.mean(),zz.mean()
    u,v,h,_=patch(mx,mz,np.abs(xx-mx).max()+width+blend,np.abs(zz-mz).max()+width+blend)
    dx=u+mx;dz=v+mz;nearest=np.full_like(dx,1e9);alt=h.copy()
    for a,b in zip(control[:-1],control[1:]):
        x,y,z=a;du,dy,dv=np.subtract(b,a)
        t=np.clip(((dx-x)*du+(dz-z)*dv)/(du*du+dv*dv),0,1)
        d=np.hypot(dx-x-t*du,dz-z-t*dv)
        alt=np.where(d<nearest,y+t*dy,alt)
        nearest=np.minimum(nearest,d)
    h+=(alt-h)*(1-fade((nearest-width)/blend))
def commit_terrain():
    ground[:]=np.clip(ground,0,1597)
    (ground/1600).astype('<f4').tofile(ROOT/'relief.f32')
if __name__=='__main__':shape()
