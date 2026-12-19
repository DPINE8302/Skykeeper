"""The upper catchment only. Derived in part from swissALTI3D, source swisstopo.
The new snowfields sit inside the Watershed 9 cols, isohypses and original stream.
No pedestal meshes. Render, foot, aircraft and ground cover read this same surface.
"""
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from world import ground,stage,CACHE
import cv2
def smooth(s):
    u=np.clip(s,0,1)
    return u*u*(3-2*u)

def cirques():
    a,b=868,1318
    # This window stops at the piedmont above the capital and the institute.
    y=ground[b:,a:]
    z,x=np.mgrid[b:2049,a:2049].astype(np.float32)
    x=x*4-4096;z=z*2.25-2304
    wet=stage[b:,a:]
    def valley(file,grid,site,u,v):
        src=np.load(CACHE/'relief'/(file+'.npy'),mmap_mode='r')
        i,j=grid
        sx,sz,q,r=site
        dx=u-sx;dz=v-sz
        col=q+(i[0]*dx+i[1]*dz)*.5
        row=r-(j[0]*dx+j[1]*dz)*.5
        weight=smooth(np.minimum.reduce((col,row,src.shape[1]-1-col,src.shape[0]-1-row))/224)
        h=map_coordinates(src,[row,col],order=1,mode='nearest')
        return h,weight
    def avg(a,size):
        return gaussian_filter(a.astype('f'),(size/2.25,size/4),mode='nearest')
    # Only local differences carry across from the Swiss sections. The wide
    # contours, ice outlet, cols and summit positions are the existing Divide.
    def lobes(s):
        soft=avg(s,18)
        coarse=avg(s,69)
        return .28*(s-soft)+.143*(soft-coarse)
    x0=x-.121*np.maximum(0,1670-z)+.000144*(z-1570)**2
    east,p=valley('finsteraar',((3.15,2.11),(-2.111,3.33)),(2896,1705,2037,2964),x0,z)
    west,q=valley('eiger',((3.33,1.64),(1.68,-3.32)),(1181,1698,2208,2187),x,z)
    long=avg(y,41)
    middle=avg(y,17)
    ridge=middle-long
    rib=y-middle
    shoulder=avg(y,99)
    weight=smooth((x-1490)/712)
    folds=lobes(east)*p*weight+lobes(west)*q*(1-weight)
    cloak=smooth((y-712)/277)*smooth((z-686)/442)*smooth((x+430)/971)
    safe=cv2.distanceTransform(((wet<=0)&(y>0)).astype('u1'),cv2.DIST_L2,5)
    keep=smooth((safe-4)/46)
    # Snow collected in bowls leaves dark knife edges between neighbouring fans.
    landform=.43*ridge+.715*rib+.82*folds
    raised=smooth((shoulder-839)/247)*smooth((long-shoulder+20)/73)
    y[:]+=cloak*keep*(np.clip(landform,-47,81)+raised*22)
    # Soften only isolated needle points below the native cell spacing.
    # The high divide has no critical paths. Do not touch the Rift or canal.
    for _ in range(3):
        dz,dx=np.gradient(y,2.25,4)
        weight=smooth((np.hypot(dz,dx)-2.02)/1.49)
        y[:]+=(avg(y,3.75)-y)*cv2.dilate(weight,np.ones((3,3),'u1'))*cloak*keep*.7
    assert np.max(y)<1596

def exposure(out):
    """Horizon depth follows the actual grazing sun toward the north-east.
    G = open sky. B = crest exposure relative to the adjacent rock. A = glacier lee.
    Surface point and horizon heights are in metres. The sky is occluded below the ray.
    """
    h=ground.astype('f')
    front=h.copy()
    # The daylight key reaches Lantern Isle obliquely from the north-west.
    # Follow the ray to the next northern row, sampling fractional X.
    dx=.420799/.941063*2.25/4;dy=1.10/.941063*2.25
    for i in range(len(h)-2,-1,-1):
        now=front[i];last=front[i+1]
        now[1:]=np.maximum(now[1:],last[1:]*(1-dx)+last[:-1]*dx-dy)
    def bowl(r):
        # Downsample before a wide blur. Ignore empty space beyond the cliffs.
        u=cv2.resize(h,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
        v=cv2.resize((h>0).astype('f'),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
        def blur(m):
            return cv2.GaussianBlur(m,(0,0),r/8,sigmaY=r/4.5)
        low=blur(u)/np.maximum(.00001,blur(v))
        return cv2.resize(low,h.shape,interpolation=cv2.INTER_LINEAR)-h
    b1,b2,b3=bowl(13),bowl(54),bowl(179)
    openSky=.89-.24*np.tanh(b1/6)-.17*np.tanh(b2/22)-.14*np.tanh(b3/61)
    sky=np.dstack([front/1600,openSky,.5-.48*np.tanh(b1/7+.35*b2/31),.5+.5*np.tanh(b2/25+b3/150)])
    np.clip(65535*sky,0,65535).astype('<u2').tofile(out/'light.rgba64')
