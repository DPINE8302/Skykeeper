"""Pack the four original, hand-coloured First Light terrain layers.

These textures are game inputs, held with the artist's private First Light
sources. The maps retain original size, colour and Unity's bottom-left UVs.
Do all resampling in linear space, then BC7 encode each level for Metal.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import ispc_texcomp as bc
import numpy as np
from PIL import Image

HERE=Path('../Skykeeper-FirstLight/Assets/FirstLight/Surface')
OUT=Path('Unity/Assets/StreamingAssets/Continent/Meadow.bc7')
NAMES=['Orchard','Ochre','Gneiss','Rime']

def pack(pair):
    name,normal=pair
    m=Image.open(HERE/(name+('_N' if normal else '')+'.png'))
    if m.size!=(1024,1024) or m.mode!='RGB':raise ValueError(name)
    planes=np.asarray(m,dtype='f')[::-1]/255
    if normal:
        planes=planes*2-1
    else:
        planes=np.where(planes<.04045,planes/12.92,((planes+.055)/1.055)**2.4)
    profile=bc.BC7EncSettings.from_profile('basic')
    slices=[]
    while True:
        n=planes.shape[0]
        if normal:
            rgb=.5+.5*planes/np.maximum(1e-7,np.linalg.norm(planes,axis=2,keepdims=True))
        else:
            rgb=np.where(planes<.0031308,planes*12.92,1.055*planes**(1/2.4)-.055)
        rgba=np.full((n,n,4),255,'u1')
        rgba[:,:,:3]=np.clip(rgb*255+.5,0,255)
        if n<4:rgba=np.pad(rgba,((0,4-n),(0,4-n),(0,0)),mode='edge')
        blob=bc.compress_blocks_bc7(bc.RGBASurface(rgba.tobytes(),max(4,n),max(4,n)),profile)
        assert len(blob)==max(16,n*n)
        slices.append(blob)
        if n==1:break
        planes=planes.reshape(n//2,2,n//2,2,3).mean((1,3))
    return b''.join(slices)

if __name__=='__main__':
    with ThreadPoolExecutor(4) as jobs:
        blocks=jobs.map(pack,[(name,normal) for name in NAMES for normal in (False,True)])
        joined=b''.join(blocks)
        print(len(joined),'bytes')
        OUT.write_bytes(joined)
