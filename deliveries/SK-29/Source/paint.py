"""Original riparian pigment and spray studies, re-creatable without source photos."""
from pathlib import Path
from math import *
import random,numpy as np
from scipy.ndimage import distance_transform_edt,gaussian_filter
from PIL import Image,ImageDraw
def rgb(name,a):
    Image.fromarray(np.clip(a,3,255).astype('uint8')).save('Maps/'+name+'.png')
def alpha(name,a):
    ix=a[:,:,3]>109
    y,x=distance_transform_edt(~ix,return_distances=False,return_indices=True)
    a[:,:,:3]=a[y,x,:3]
    rgb(name,a)
def reeds():
    r=np.random.default_rng(59407)
    y,x=np.mgrid[:448,:64]/np.array([448,64])[:,None,None]
    f=.88+.035*np.cos(2*pi*x*9)+.044*np.sin(2*pi*x*2)+.09*np.exp(-((x-.47)*33)**2)+.12*(x<.48)
    blade=f[:,:,None]*((1-y[:,:,None]**1.46)*[185,188,56]+y[:,:,None]**1.46*[61,91,47])
    w=.49*np.minimum(1.,(.058+y*2.4)**.65)*(.96+.025*np.cos(3*pi*y))
    mask=np.clip(64*(w-np.abs(x-.505)),0,1)
    alpha('MAT-17_flag',np.dstack([blade,mask*255]))
    stem=((1-y[:,:,None])*[202,176,55]+y[:,:,None]*[66,92,42])*(.91+.046*np.sin(2*pi*x*9))[:,:,None]
    rgb('MAT-17_stem',stem)
    y,x=np.mgrid[:192,:128]/np.array([192,128])[:,None,None]
    vel=.98+.17*r.normal(0,.55,x.shape)+.076*np.cos(48*pi*y)+.14*np.sin(12*pi*x+4*pi*y)-.23*y
    seed=vel[:,:,None]*[184,89,30]+np.maximum(0,.20-y[:,:,None])*[251,267,149]
    rgb('MAT-17_seed',seed)
    y,x=np.mgrid[:128,:96]/np.array([128,96])[:,None,None]
    u=x-.5;mask=np.clip(130*(.472*np.maximum(0,np.sin(pi*(.998*y+.001)))**.54*(1+.046*np.cos(21*y+21*u))-abs(u)),0,1)
    vein=(.5+.5*np.sin(46*u*(1+.8*y)))**7*y
    col=(1-y[:,:,None])*[255,223,50]+y[:,:,None]*[249,141,5]-vein[:,:,None]*[42,76,2]
    col+=np.maximum(.0,1-abs(u)*7)[:,:,None]*[22,40,52]
    alpha('MAT-17_iris',np.dstack([col,mask*255]))
if __name__=='__main__':reeds()
