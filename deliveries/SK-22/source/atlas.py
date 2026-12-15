"""Orchard · prop atlas • original 4 m field; UV pixel coordinates at 256/m."""
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image
from pathlib import Path
out=Path(__file__).resolve().parent.parent/'maps';out.mkdir(exist_ok=True)
n=1024;rng=np.random.default_rng(1207)
y,x=np.indices((n,n),dtype=np.float32)/n
def noise(w,h):
    return map_coordinates(rng.standard_normal((h,w)).astype('f'),(y*h,x*w),order=3,mode='grid-wrap')
fine=noise(500,770)
wide=noise(5,8)
# 0..512 (atlas v .50..1) pine / low-knot. Soft paired resin streaks.
Y=y+.003*wide+.001*noise(14,18)
rings=0.
for a,b in [(.08,.138),(.69,.353),(.41,.225)]:
    u=(x-a)/.06;v=(y-b)/.012;r=np.sqrt(u*u+v*v)
    Y-=.007*v*np.exp(-r**2*.64)
    rings=rings+np.where(r<2,(np.cos(12*r)*9-19)*np.exp(-r**2),0.)
f=Y*72+.13*noise(3,13)
g=np.cos(f*6.283)+.6*np.cos(6.283*f*2-.7)
val=4*g+7*noise(3,57)+5*noise(12,187)+3*noise(39,687)+3*wide+rings+1.5*fine
c=np.stack([189+val*.89,140+val,87+val*.95],axis=2)
relief=.009*val+.021*fine
rough=185+2*wide+fine;metal=0*wide
# Row 512..703: greyed end grain on weathered sawn ends.
mask=(y>=.50)&(y<.6875)
rho=np.sqrt((x*8%1-.37)**2+((y-.583)*8-.06)**2)+.012*noise(19,25)
end=np.cos(135*rho)*10+noise(39,48)*6+fine*3
for i,h in enumerate((162,137,106)):c[:,:,i][mask]=h+end[mask]
relief[mask]=end[mask]*.023;rough[mask]=202
# Row 704..887: MAT-04 brushed brass. Row 888..1023: MAT-03 glazed lapis.
mask=(y>=.6875)&(y<.8671875)
brush=noise(13,691)*6+wide*6+fine*1.9
for i,h in enumerate((206,151,63)):c[:,:,i][mask]=h+brush[mask]
relief[mask]=brush[mask]*.004;rough[mask]=86.7+.8*brush[mask];metal[mask]=255
mask=(y>=.8671875)
cloud=noise(12,22)*6+noise(51,81)*2+wide*6
for i,h in enumerate((36,71,136)):c[:,:,i][mask]=h+cloud[mask]
relief[mask]=cloud[mask]*.002;rough[mask]=81.6
dy,dx=np.gradient(relief);nrm=np.stack([-dx,dy,np.ones_like(dx)],axis=2)
nrm/=np.linalg.norm(nrm,axis=2,keepdims=True)
orm=np.stack([np.full_like(x,255),rough,metal],axis=2)
for key,data in [('base',c),('normal',127.5*(1+nrm)),('orm',orm)]:
    Image.fromarray(np.clip(data+.5,0,255).astype('uint8')).save(out/('Orchard_'+key+'.png'))
