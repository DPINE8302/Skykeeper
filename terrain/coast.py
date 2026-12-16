"""Continental silhouette in world metres. Interior site IDs stay fixed."""
import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import CubicSpline


def margin(x,z,large,medium,small,fine):
    # Non-radial bays can turn back on themselves. Follow the watershed
    # clockwise, starting at the western harbour mouth.
    points=np.array([
        (-3520,87),(-3610,210),(-3810,410),(-3790,662),(-3950,845),
        (-3530,822),(-3250,1180),(-3030,1220),(-2830,1120),(-2650,1200),
        (-2490,1440),(-2370,1390),(-2110,1225),(-1890,1190),(-1550,1610),
        (-1350,1660),(-1010,1980),(-650,1940),(-250,2125),(-159,1890),
        (128,1630),(364,1930),(580,1960),(1140,1930),(1440,2030),
        (1560,1850),(1710,1790),(1970,1960),(2230,2120),(2550,2150),
        (2870,2030),(2950,1850),(3440,1610),(3270,1260),(3340,1065),
        (3490,1170),(3710,1290),(3650,930),(3830,715),(3600,430),
        (3280,370),(3120,215),(2780,120),(2940,-55),(3310,-145),
        (3420,-354),(3220,-680),(2960,-745),(2610,-1090),(2320,-1265),
        (2030,-1450),(1880,-1610),(1570,-1860),(1270,-1790),(969,-1845),
        (853,-1550),(445,-1350),(320,-1110),(59,-1060),(-271,-1425),
        (-540,-1430),(-816,-1530),(-942,-1900),(-1180,-1990),(-1400,-2090),
        (-1705,-2060),(-2160,-1820),(-2560,-1940),(-2885,-1700),
        (-3050,-1400),(-3260,-1350),(-3390,-1480),(-3700,-1320),(-3880,-1110),
        (-3800,-815),(-3790,-521),(-3440,-440),(-3270,-216),(-2830,-48),
        (-3140,38),(-3520,87)],dtype=float)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
    edge=CubicSpline(s,points,bc_type='periodic')(np.arange(0,s[-1],1))
    outline=np.zeros(x.shape,bool)
    outline[np.rint((edge[:,1]+2304)/4.5).astype(int),np.rint((edge[:,0]+4096)/8).astype(int)]=True
    inside=nd.binary_fill_holes(outline)
    assert inside[512,512]
    def distance(mask):
        return nd.distance_transform_edt(mask,sampling=(4.5,8))
    signed=distance(inside)-distance(~inside)
    # Broad bedrock deflections, local exposures and small recesses.
    signed+=np.clip(30*large+22*medium+10*small+3.4*fine,-89,89)
    raw=nd.binary_closing(nd.binary_opening(signed>0,iterations=2),iterations=2)
    labels,_=nd.label(raw)
    land=nd.binary_fill_holes(labels==labels[512,512])
    assert not (land[[0,-1]].any() or land[:,[0,-1]].any())
    return land,distance(land)
