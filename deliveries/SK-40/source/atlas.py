"""Span trim • original limestone, lapis and brass at 512 px/m in one 4 m square."""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image
rng=np.random.default_rng(28051);N=2048
out=Path(__file__).resolve().parents[1]/'maps';out.mkdir(exist_ok=True)
y,x=np.indices((N,N),dtype='f')/N
def noise(u,v=None,order=3):
    if v is None:v=u
    data=rng.standard_normal((v,u),dtype='f')
    return map_coordinates(data,(y*v,x*u),order=order,mode='grid-wrap')
broad=noise(7,9);layers=noise(9,47);grain=noise(243,379);fine=noise(655,843)
# Soft sedimentary strata and minute tool blooms. Slow mineral streaks, few near-white shell flecks.
flow=y+.013*broad+.003*noise(28,38)+.0006*grain
vein=np.exp(-np.square(np.sin(flow*42+.5*layers)*11))*(.4+.24*grain)
pits=np.clip((grain+fine*.65-1.8)*.89,0,1)
calc=.6*broad+.44*noise(12,20)+.21*layers+.17*grain+.08*fine+.25*np.sin(flow*130)
albedo=calc*6.6-vein*12-pits*16
col=np.stack([227+.85*albedo,207+albedo,172+1.20*albedo],axis=-1)
relief=calc*.17+grain*.04+fine*.043-.26*vein-.55*pits
rough=176+calc*3+12*pits;metal=np.zeros_like(rough)
# A long 0.12 m field trim, profile baked at the register lines. All primary blocks have explicit edge breaks too.
mask=(y>=.6640625)&(y<.703125)
ed=np.minimum(abs(y-.6689453125),abs(y-.6989453125))*2048
ed=np.minimum(ed,5.)/5
relief[mask]+=.82*ed[mask]
col[mask]*=(.89+.155*ed[mask])[:,None]
# Tile body; rubbed gold file marks follow the axis selected per face.
mask=(y>=.71875)&(y<.875)
swirl=6*noise(12,21)+2*grain+broad*6+vein*9
for i,h in enumerate((36,71,136)):col[:,:,i][mask]=h+swirl[mask]
rough[mask]=82+.85*swirl[mask];relief[mask]=.004*swirl[mask]
mask=y>=.875
file=5*noise(15,936)+3*noise(24,127)+broad*6
for i,h in enumerate((206,151,63)):col[:,:,i][mask]=h+file[mask]
relief[mask]=.004*file[mask];rough[mask]=86.7+file[mask];metal[mask]=255
dy,dx=np.gradient(relief);nrm=np.stack([-dx,dy,np.ones_like(dx)],axis=2)
nrm/=np.linalg.norm(nrm,axis=2,keepdims=True)
orm=np.stack([np.full_like(x,255),rough,metal],axis=2)
# Keep high-frequency sculpt in normals; subtle 2-code-value quantization removes file noise.
for key,data in [('base',col),('normal',127.5*(1+nrm)),('orm',orm)]:
    z=np.rint(np.clip(data,0,255))
    if key=='base':z=2*np.rint(z*.5)
    if key=='normal':z[:,:,0:2]=2*np.rint(z[:,:,0:2]*.5)
    Image.fromarray(z.clip(0,255).astype('uint8')).save(out/('Span_'+key+'.png'),compress_level=6)
