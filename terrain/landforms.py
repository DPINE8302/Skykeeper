"""Construct the geological section, valley floors and buildable land in metres."""
import csv
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent


def ramp(t):
    u = np.clip(t,0,1)
    return u*u*(3-2*u)


def spine(x,z,knots,warp,width):
    a = np.array(knots)
    s = np.r_[0,np.cumsum(np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1))]
    p = CubicSpline(s,a)(np.arange(0,s[-1],4))
    d,i = cKDTree(p[:,:2]).query(np.c_[x.ravel(),(z+warp).ravel()],distance_upper_bound=width)
    return (p[np.minimum(i,len(p)-1),2]*np.clip(1-d/width,0,1)**1.42).reshape(x.shape)


def ranges(x,z,h,large,medium,small,fine):
    # Linked summits, descending spurs and two saddles frame the Crown.
    folds = [
        (550,[(-2030,1610,0),(-920,1870,110),(-250,1660,212),(85,1540,85),
              (520,1800,315),(890,1620,136),(1330,1760,298),(1710,1670,0)]),
        (510,[(1170,1270,0),(1590,1440,230),(1770,1520,405),(1990,1630,130),
              (2130,1860,255),(2490,1940,110),(2820,1860,368),(3070,1630,184),(3460,1580,0)]),
        (430,[(1670,1530,224),(1870,1300,150),(1850,1130,65),(2050,775,0)]),
        (680,[(3010,1810,0),(2780,1370,254),(3080,920,186),(2820,740,265),
              (2940,380,95),(2650,155,235),(2390,-250,80),(2480,-770,170),(2010,-1260,0)]),
        (385,[(-2450,1120,0),(-1950,840,103),(-1480,710,60),(-670,640,140),
              (-470,980,65),(-130,1220,120),(290,1480,0)]),
        (390,[(-1700,-890,0),(-1100,-820,94),(-765,-955,163),(-380,-700,81),
              (-80,-744,136),(460,-494,67),(810,-560,0)]),
        (335,[(-3520,870,0),(-3040,840,83),(-2450,1030,48),(-2250,1150,0)])]
    ridges = np.zeros_like(x)
    for width,knots in folds:
        uplift = spine(x,z,knots,medium*21+small*7+fine*2,width)
        ridges = np.maximum(ridges,uplift)+.12*np.minimum(ridges,uplift)
    # Groove the flanks roughly down-dip. Smaller ribs inherit the long fold.
    rough = ramp((h+ridges-495)/540)
    ribs = np.clip(np.abs(.51*medium+.20*small+.32*large),0,1)
    h = h + ridges + (ribs-.45)*(3+rough*11) + medium*(3+rough*17)+small*(1.1+rough*6)+fine*(.24+rough*1.7)
    # Interlocking buttresses with different dips. Use the upper envelope of
    # tilted planes with a displaced base to keep a crisp crest, not stacked mounds.
    summits = [(555,1715,1280,1.10,1.43,.45),(1310,1685,1320,1.22,1.56,-.85),
               (1760,1500,1520,1.56,1.66,.42),(1940,1620,1370,1.81,1.14,-.7),
               (2710,1790,1480,1.15,1.7,.62),(2900,1480,1340,1.78,1.07,-.28),
               (3020,790,1080,1.24,1.14,.86),(-635,1812,995,1.03,1.81,-.45)]
    for cx,cz,top,kx,kz,angle in summits:
        a = np.s_[max(0,int((cz+1680)/4.5)):min(1025,int((cz+2928)/4.5)),
                  max(0,int((cx+3472)/8)):min(1025,int((cx+4720)/8))]
        dx,dz=x[a]-cx,z[a]-cz
        u=dx*np.cos(angle)+dz*np.sin(angle)+medium[a]*9
        v=dz*np.cos(angle)-dx*np.sin(angle)+small[a]*4
        # A long, offset divide and an eroded saddle on one flank. Let the
        # range carry the silhouette instead of isolated square pyramids.
        tangent=u+23*medium[a]+7*small[a]
        normal=v+42*np.sin(tangent/134)+12*medium[a]+5*small[a]
        roof=top-49-.63*np.abs(tangent)*kx-.70*np.abs(normal)*kz
        roof-=.34*np.maximum(abs(normal)-62,0)+.27*np.maximum(abs(tangent)-185,0)
        roof+=22*medium[a]+9*small[a]-38*np.exp(-((tangent-130)/62)**2)
        h[a]=np.maximum(h[a],roof)
    # Descending lateral ridges project in front of the main peaks. Each
    # changes grade at its own saddle, shoulder and apron, before river incision.
    ribs=[
        (238,[(575,1710,1190),(410,1540,1034),(365,1320,879),(222,1135,842),(105,841,582)]),
        (191,[(597,1620,1090),(685,1410,922),(606,1260,900),(519,1090,742),(351,921,634)]),
        (261,[(1268,1660,1212),(1010,1532,1085),(886,1380,1008),(739,1195,809),(570,988,650)]),
        (177,[(1260,1640,1218),(1284,1470,1000),(1140,1292,919),(1045,1170,884),(919,973,622)]),
        (236,[(1765,1490,1428),(1530,1380,1150),(1480,1242,949),(1267,1162,853),(1196,968,643)]),
        (192,[(1790,1450,1340),(1806,1240,1086),(1711,1118,945),(1806,959,837),(1753,776,600)]),
        (275,[(2910,1600,1318),(2730,1310,1130),(2793,1140,1008),(2585,922,899),(2440,763,683)]),
        (210,[(3105,930,1060),(2875,766,951),(2720,699,806),(2566,544,786),(2390,394,575)]),
        (254,[(-703,680,663),(-821,510,597),(-642,276,532),(-535,92,478),(-705,-130,411)]),
        # The middle valley shows the sequence from the floodplain. Carry
        # out two lateral spurs, a low saddle and an offset foreground rib.
        (218,[(-731,-922,599),(-934,-1025,518),(-1060,-985,482),(-1242,-1060,403),(-1578,-1018,219)]),
        (178,[(-842,-815,536),(-960,-740,476),(-1114,-690,452),(-1227,-589,399),(-1405,-516,330)]),
        (174,[(-959,-977,498),(-1119,-908,458),(-1259,-914,438),(-1361,-830,418),(-1576,-762,342)]),
        (221,[(-691,-942,628),(-848,-809,553),(-1124,-840,496),(-1288,-682,385),(-1451,-590,331)])]
    for width,knots in ribs:
        k=np.array(knots)
        i0,j0=np.maximum(0,((k[:,:2].min(0)-width-100+[4096,2304])/[8,4.5]).astype(int))
        i1,j1=((k[:,:2].max(0)+width+100+[4096,2304])/[8,4.5]).astype(int)
        sub=np.s_[j0:j1,i0:i1]
        # The lower envelope falls away in scree below a narrower crest.
        q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(k[:,:2],axis=0),axis=1))]
        t=np.arange(0,q[-1],3.)
        axis=CubicSpline(q,k[:,:2])(t)
        d,ids=cKDTree(axis).query(np.c_[x[sub].ravel(),(z[sub]+9*medium[sub]+3*small[sub]).ravel()])
        d=d.reshape(x[sub].shape)
        cap=np.interp(t,q,k[:,2])[ids].reshape(d.shape)
        cap-=d*.65+.38*np.maximum(0,d-width*.34)
        lip=cap+7*medium[sub]+2*small[sub]
        h[sub]+=np.maximum(0,lip-h[sub])*(1-ramp((d-width*.48)/(width*.52)))
    # Broken cross joints on the high peaks, interrupted and tilted by the spurs.
    alpine=ramp((h-735)/390)
    ridge=np.abs(.45*medium-.35*small)
    h+=alpine*(6*(ridge-.42)+6*small+2*fine)
    return np.minimum(h,1580)


def erode(h,land,water,scar,distance):
    wet_dist = nd.distance_transform_edt(water==0,sampling=(4.5,8))
    mobility = ramp((wet_dist-6)/46)*ramp(distance/60)*(1-.91*scar)
    # Compile the offline helper in a private temporary folder alongside the recipe.
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        exe = str(Path(tmp)/'drainage')
        subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'drainage.cpp'),'-o',exe],check=True,
                       env={**__import__('os').environ,'TMPDIR':tmp})
        def solve(source,rate):
            raw = np.array([source,land,water,rate],dtype='<f8').tobytes()
            r = subprocess.run([exe],input=raw,stdout=subprocess.PIPE,check=True)
            return np.frombuffer(r.stdout,dtype='<f8').reshape(3,*source.shape)
        worn,area,spill = solve(h,mobility)
    # Spread narrow cuts into adjacent hillsides, preserving the drainage divides.
    cut = np.maximum(0,h-worn)
    # The D8 receiver is a drainage proxy, not a one-cell trench. Distribute
    # incision across narrow ravines and broader colluvial shoulders in metres.
    net = h-worn
    broad = nd.gaussian_filter(net,(4.4,2.48))
    near = nd.gaussian_filter(net,(1.85,1.04))
    surface = h - mobility*(.035*net+.88*near+.89*broad)
    return surface,area


def shelves(x,z,h,water,sites,large,medium,small):
    dry = ramp(nd.distance_transform_edt(water==0,sampling=(4.5,8))/28)
    # Alluvial fan with low river terraces, raised orchard, and a hill at the light.
    south = ramp((-z-40)/410)*ramp((z+1390)/455)*ramp((-x-1800)/460)*ramp((x+3680)/480)
    bench = 318 + .017*(z+600) - .009*(x+2600) + large*1.9+medium*.55 + small*.14
    bench += 6*ramp((z+769+.16*(x+2600))/24) - 5*ramp((-z-845-.09*(x+2600))/22)
    h += (bench-h)*south*dry*.94
    # Seaward escarpment: protect the southwest approach and raise the lighthouse knoll.
    d = np.hypot(x+3440,(z+1000)*1.19)
    h += (355+1.2*small-h)*(1-ramp((d-63)/142))
    # K1 to K4 follows the long axis. K5 is a side court below the summit.
    dx,dz = x-704,z-536
    along = dx*.882+dz*.471
    cross = dz*.882-dx*.471
    u = along + .00081*cross**2 + medium*3
    # Narrow risers and broad plazas. A smoother corridor reserves the central ascent.
    target = 550+25*ramp((u+170)/43)
    for at, rise in [(94,14),(323,15),(452,16),(661,17),(748,17)]:
        target += rise*ramp((u-at)/28)
    lateral = np.abs(cross+9*np.sin(along/105))
    lip = 183+40*np.sin(along/207)+13*large
    weight = (1-ramp((lateral-lip)/108))*ramp((along+236)/98)*ramp((1100-along)/125)
    h += (target+.38*small+.85*medium-h)*weight*dry
    # A lower, sweeping departure terrace east of the summit.
    wharf = np.hypot((x-1620)/1.28,z-782)
    h += (628+.46*small-h)*(1-ramp((wharf-65)/76))*dry
    # Sunspire is a stepped updip plateau, Cloudwood has recessed river shelves.
    for cx,cz,sx,sz,y,tilt,rise in [(-1040,1450,680,315,680,.14,19),(-1280,205,490,296,450,.09,12)]:
        d = np.hypot((x-cx)/sx,(z-cz)/sz)
        p = y + (z-cz)*tilt + (x-cx)*.042+large*3+medium*1.4
        split = p/rise
        beds = rise*(np.floor(split)+ramp((split%1-.58)/.4))
        h += (beds*.8+p*.2+small*.44-h)*(1-ramp((d-.71)/.45))*dry*.88
    # Short transition aprons, never reach across a river.
    for key,s in sites.items():
        if s['layer']!='ground' and key not in ('R3','R4'): continue
        radius = 64 if key.startswith('R') else 118
        ix,iz = round((s['x']+4096)/8),round((s['z']+2304)/4.5)
        a = np.s_[iz-29:iz+30,ix-16:ix+17]
        d = np.hypot(x[a]-s['x'],z[a]-s['z'])
        h[a] += (s['y']-h[a])*(1-ramp((d-21)/(radius-21)))*(water[a]==0)
    return h


def highlands(y,x,z,water,mask):
    """Transfer two scales of measured relief into the alpine part of the game."""
    dem=np.fromfile(ROOT/'Sierra.u16','<u2').reshape(2048,1536).astype('f')*.1
    # Remove regional tilt, then weight the fine spurs more strongly than
    # the large cirques. Orient the eastern escarpment towards the lowlands.
    local=nd.gaussian_filter(dem,(7,9))
    relief=.38*(dem-local)+.24*(local-nd.gaussian_filter(local,(36,45)))
    ix=1024+(x-1760)*.30
    iz=768+(1500-z)*.385+(ix-1024)*.48
    detail=nd.map_coordinates(relief,[ix,iz],order=1,mode='reflect')
    wet=nd.distance_transform_edt(water==0,sampling=(2.25,4))
    coast=nd.distance_transform_edt(mask,sampling=(2.25,4))
    blend=(.19*ramp((y-690)/75)+.81*ramp((y-750)/188))*ramp((wet-16)/87)*ramp(coast/58)
    # Down-valley, preserve a gentler version of the long measured spurs.
    # Keep agricultural flats, plaza floors and the glacial lip intact.
    dz,dx=np.gradient(y,2.25,4)
    exposed=ramp((np.hypot(dx,dz)-.16)/.37)
    flank=exposed*ramp((y-345)/126)*(1-ramp((y-775)/125))
    flank*=ramp((wet-39)/90)*ramp(coast/80)
    # Protect the river settlements and the graded ascent to the capital.
    flank*=np.maximum(ramp((-x-240)/520)*ramp((-z-240)/320),ramp((y-672)/128))
    subdued=nd.gaussian_filter(detail,(2.9,1.63))
    y=y+flank*(.28*subdued+.08*detail)
    # Restore broad amphitheatres and intervening arêtes, including the
    # transition between the alpine belt and tree line. The local mean
    # removes the source valley datum while retaining branching divides.
    belt=local-nd.gaussian_filter(local,(80,94))
    cirques=nd.map_coordinates(belt,[ix,iz],order=1,mode='reflect')
    lift=ramp((y-595)/321)*ramp((wet-67)/195)*ramp(coast/68)
    y=y+lift*np.clip(.61*cirques,-141,132)
    # Smoothly compress only the uppermost crags into the 1600 m Unity range.
    proposed=y+detail*.77
    proposed=np.minimum(proposed,1470)+116*np.tanh(np.maximum(proposed-1470,0)/116)
    return y+blend*(proposed-y)


def finish(x,z,h,land,water,area,buildings,sites):
    # Carry the coarse drainage solution into a 4 m by 2.25 m terrain.
    n = 2049
    def scale(a,order):
        return nd.zoom(a,n/1025,order=order,output=np.float32)
    nearest = nd.distance_transform_edt(~land,return_distances=False,return_indices=True)
    fine = scale(h[tuple(nearest)],3)
    mask = scale(land,1)>.51
    wet = scale(water>0,1)
    w = scale(water,1)/np.maximum(wet,.001)
    w[wet<.49]=0
    zz,xx = np.mgrid[-2304:2304:2049j,-4096:4096:2049j].astype('f')
    # Differential erosion of dipping rock beds. Stepped shelves in solid geometry.
    dz,dx = np.gradient(fine,2.25,4)
    rock = ramp((np.hypot(dx,dz)-.24)/.58)
    rng = np.random.default_rng(419)
    fracture = nd.zoom(rng.normal(size=(345,512)),(n/345,n/512),order=1,output=np.float32)
    ledge = (fine + .043*xx - .031*zz + 3*np.sin(xx*.021+zz*.01)+fracture*1.2)/18
    shift = 18*(ramp((ledge%1-.25)/.5)-ledge%1)
    # Thin bedding belongs to the exposed limestone. The alpine ridges fracture
    # across strike instead of forming a staircase along every contour.
    limestone = ramp((600-fine)/265)*ramp((xx-200)/460)*ramp((410-np.abs(zz+190))/190)
    fissures = np.abs(np.sin(xx*.097+zz*.053+fracture*.39+np.sin(zz*.023)*2))
    variation = nd.zoom(rng.normal(size=(58,88)),(n/58,n/88),order=3,output=np.float32)
    strata = shift*(.04+.49*limestone)*ramp(.67+variation*.44)
    fine += (strata+fracture*.95+(fissures-.5)*(1.8+2.4*ramp((fine-710)/290)))*rock*ramp(nd.distance_transform_edt(w==0,sampling=(2.25,4))/12)
    fine = highlands(fine,xx,zz,w,mask).astype(np.float32)
    fine = np.maximum(1,fine)
    fine[~mask]=0
    pads = np.zeros_like(fine)
    # Reserve a continuous grade between plazas, plus shoulders. Each rise is
    # eased into the next terrace. Keep 55 m at each end for buildings and streets.
    routes = [('K1','K2'),('K2','K3'),('K3','K4'),('K4','K5'),('L3','L4'),('L4','L6'),
              ('L2','L3'),('L1','L2'),('L6','L1'),('S1','S2'),('S2','S3'),('S3','S4'),
              ('S4','S5'),('C1','C2'),('C4','C5'),('M3','M4'),('B2','B4'),('R1','R2'),('B4','B3'),('B3','B6')]
    for start,end in routes:
        a,b = sites[start],sites[end]
        vx,vz = b['x']-a['x'],b['z']-a['z']
        length = np.hypot(vx,vz)
        left,right = sorted([a['x'],b['x']])
        south,north = sorted([a['z'],b['z']])
        k = np.s_[int((south+2220)/2.25):int((north+2388)/2.25),int((left+4012)/4):int((right+4180)/4)]
        ex,ez = xx[k]-a['x'],zz[k]-a['z']
        along = (ex*vx+ez*vz)/length
        across = (ez*vx-ex*vz)/length
        dist = np.hypot(across,along-np.clip(along,0,length))
        # A broader processional approach to the sanctuary than the rural grades.
        width = 17 if start.startswith('K') else 9
        strength = (1-ramp((dist-width)/32))*(w[k]==0)
        flat = min(48,.174*length)
        t = np.clip((along-flat)/(length-2*flat),0,1)
        profile = .90*t+.10*ramp(t)
        grade = a['y']+(b['y']-a['y'])*profile
        fine[k] += (grade-fine[k])*strength
        pads[k] = np.maximum(pads[k],.67*(1-ramp((dist-width*.55)/3)))
    # Bypass the spring to the north. Connect the departure terrace through
    # a turn behind the upper court rather than a steep drop beside the door.
    for controls in [[(-1016,424,477),(-976,563,487),(-882,682,502),(-756,658,500),
                      (-692,492,485),(-679,268,470),(-625,86,470),(-504,-128,476)],
                     [(1456,944,654),(1532,979,654),(1629,966,642),
                      (1664,889,631),(1652,822,628),(1608,808,628)]]:
        c=np.array(controls)
        run=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c[:,:2],axis=0),axis=1))]
        knots=np.linspace(0,run[-1],int(run[-1]*2))
        route=CubicSpline(run,c[:,:2])(knots)
        grade=np.interp(knots,run,c[:,2])
        left,south=route.min(axis=0)
        right,north=route.max(axis=0)
        k=np.s_[int((south+2250)/2.25):int((north+2358)/2.25),
                int((left+4042)/4):int((right+4150)/4)]
        d,idx=cKDTree(route).query(np.c_[xx[k].ravel(),zz[k].ravel()])
        d,idx=d.reshape(xx[k].shape),idx.reshape(xx[k].shape)
        width=1-ramp((d-9)/28)
        fine[k]+=(grade[idx]-fine[k])*width*(w[k]==0)
        pads[k]=np.maximum(pads[k],.67*(1-ramp((d-3)/3)))
    # Grade actual rotated footprints including an exterior door approach.
    earthworks=[]
    for b in buildings:
        kind = b['foundation']
        if kind=='Cavern insert': continue
        cx,cz = b['centre']
        ix,iz = round((cx+4096)/4),round((cz+2304)/2.25)
        a = np.s_[iz-40:iz+41,ix-23:ix+24]
        u,v = xx[a]-cx,zz[a]-cz
        theta = np.deg2rad(b['yawIn'])
        right = u*np.cos(theta)-v*np.sin(theta)
        into = u*np.sin(theta)+v*np.cos(theta)
        d = np.hypot(np.maximum(0,np.abs(right)-b['width']/2),
                     np.maximum(0,np.abs(into+3)-b['depth']/2-3))
        weight = 1-ramp((d-5)/21)
        diff = b['y']-fine[a]
        if kind == 'Pier deck':
            # Preserve wetted ground under piles. Cut back any land obstructing a deck.
            diff = np.minimum(0,diff-.45)
        earthworks.append((b['id'],round(float(np.max(np.abs(diff[d<=5]))),2)))
        # No terrace may dam the river. Flag conflicts in the independent audit.
        weight *= ((w[a]==0)|(fine[a]>=w[a]))
        fine[a] += diff*weight
        pads[a] = np.maximum(pads[a],weight)
    print('Largest grading changes (m)',sorted(earthworks,key=lambda t:-t[1])[:8])
    return fine,mask,w,pads,scale(area,1)
