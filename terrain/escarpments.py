"""Dipping strata under the pastures, flanking the basin and the orchard."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from landforms import ramp


def shelves(x,z,h,w,land,pads,slot):
    # Relative uplift in metres. Trace offsets along strike and change the
    # dip and exposed face from one valley to the next.
    ridges = [
        (230,1,[(-3390,778,0),(-3070,912,62),(-2690,1020,95),(-2320,981,56),(-1800,1250,0)]),
        (201,1,[(-2700,1327,0),(-2220,1375,96),(-1780,1243,59),(-1220,970,0)]),
        (225,1,[(-1990,902,0),(-1570,852,66),(-1230,879,49),(-852,1030,101),(-550,1080,0)]),
        (183,-1,[(-1680,1024,0),(-1270,1051,61),(-920,1134,77),(-650,1079,0)]),
        (253,1,[(-1840,580,0),(-1490,532,46),(-1180,668,71),(-883,804,26),(-610,752,0)]),
        (187,1,[(-808,1087,0),(-513,1220,51),(-200,1322,84),(86,1170,0)]),
        (204,-1,[(-3420,-161,0),(-3102,-108,57),(-2709,-42,72),(-2240,-99,29),(-1790,31,0)]),
        (198,1,[(-2840,-259,0),(-2430,-300,54),(-2100,-249,68),(-1814,-126,0)]),
        (222,1,[(-1880,-176,0),(-1494,-107,56),(-1220,-224,51),(-982,-213,0)]),
        (202,1,[(-1637,-1102,0),(-1226,-960,46),(-986,-857,78),(-585,-858,34),(-338,-908,0)]),
        (215,-1,[(-1370,-1311,0),(-978,-1243,43),(-672,-1011,76),(-293,-1051,58),(42,-1200,0)]),
        (198,1,[(-672,-708,0),(-361,-706,54),(138,-581,79),(519,-541,39),(842,-691,0)]),
        (224,1,[(104,-1079,0),(416,-826,74),(787,-743,67),(976,-608,81),(1234,-579,0)]),
        (196,1,[(1782,-698,0),(2114,-624,72),(2456,-507,84),(2641,-302,98),(2978,-203,0)]),
        (261,1,[(2041,-1211,0),(2310,-939,76),(2638,-706,106),(2923,-570,59),(3120,-381,0)]),
        (224,-1,[(2180,54,0),(2421,171,66),(2643,106,85),(2911,-158,75),(3140,-164,0)]),
        (135,-1,[(689,-1388,0),(931,-1544,43),(1296,-1704,56),(1674,-1694,0)]),
        # High secondary divides sit behind the first rank of foothills.
        (292,1,[(-2307,1510,0),(-1842,1597,126),(-1504,1746,89),(-1257,1799,0)]),
        (218,1,[(-562,1577,0),(-332,1629,63),(-114,1647,117),(221,1726,0)]),
        (330,1,[(2310,1124,0),(2630,1180,134),(2820,1090,189),(3170,1000,91),(3460,835,0)]),
        (270,-1,[(2526,771,0),(2780,839,106),(3067,891,119),(3370,646,0)]),
        (241,1,[(1888,-640,0),(1950,-490,56),(2220,-240,91),(2350,130,0)]),
        (235,-1,[(688,-1245,0),(436,-1411,75),(49,-1462,51),(-310,-1311,0)]),
        (214,1,[(-3674,730,0),(-3490,425,64),(-3430,192,50),(-3230,-109,0)]),
    ]
    rng=np.random.default_rng(7)
    def rock(m):
        r,c=round(4608/m),round(8192/m)
        return nd.zoom(rng.standard_normal((r,c)),(2049/r,2049/c),output=np.float32)
    strike=rock(89)
    seam=rock(33)
    joint=rock(13)
    uplift=np.zeros_like(h)
    for width,face,controls in ridges:
        p=np.array(controls)
        length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]
        knots=np.linspace(0,length[-1],int(length[-1]/2))
        crest=CubicSpline(length,p[:,:2])(knots)
        tangent=np.gradient(crest,axis=0)
        lo=np.maximum(0,np.floor((crest.min(0)-width-95)/[4,2.25]+1024).astype(int))
        hi=np.ceil((crest.max(0)+width+95)/[4,2.25]+1024).astype(int)
        k=np.s_[lo[1]:hi[1],lo[0]:hi[0]]
        warp=14*strike[k]+6*seam[k]+1.8*joint[k]
        q=np.c_[x[k].ravel(),(z[k]+warp).ravel()]
        d,i=cKDTree(crest).query(q)
        side=(q[:,1]-crest[i,1])*tangent[i,0]-(q[:,0]-crest[i,0])*tangent[i,1]
        d=d.reshape(warp.shape)
        top=np.interp(knots,length,p[:,2])[i].reshape(warp.shape)
        # Broad tilted backs, a short exposed bed, a grass ledge, then talus.
        back=(1-ramp(d/width))*.55+.45*np.maximum(0,1-d/width)
        cut=1-.53*ramp(d/39)-.24*ramp((d-56)/25)-.23*ramp((d-72)/98)
        profile=np.where(side.reshape(d.shape)*face>0,back,cut)
        displaced=top*profile*(1+.078*strike[k]+.047*seam[k]+.019*joint[k])
        uplift[k]=np.maximum(uplift[k],displaced)
    def clearance(mask):
        return nd.distance_transform_edt(~mask,sampling=(2.25,4)).astype('f')
    weight=ramp((clearance(w>h)-105)/155)*ramp((clearance(pads>.48)-52)/123)
    weight*=ramp((clearance(~land)-8)/97)*(1-slot)
    # Cap the tilt of the scarp toes near the outskirts of settlements.
    h+=weight*uplift*(1-.3*ramp((600-h)/270))
