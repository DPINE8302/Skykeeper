"""Willow far level. Four fixed draped views reprojected from actual near geometry.
The foot and lower trunk remain three dimensional to avoid a billboard ground seam.
"""
from math import *
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt
from PIL import Image
from build import Build,palette,pipe,V,X,Y,Z,O,mix,axis,unit,willow_export
from bank_atlas import project
from test_geometry import read
def make():
    g=Build('TRE-06',2)
    # 64 triangles grounded trunk; 96 triangle cards starting just below the lowest pendants.
    pipe(g,'trunk',[O,V(-.083,.023,.63),V(-.074,.075,1.78),V(.25,.11,3.51)],[.822,.52,.432,.316],8,749,(.92,.93,.89))
    N=2048
    parts=[]
    for m,tex,a,idx in read(Path('Models/TRE-06_LOD0.glb')):
        pos=a['POSITION'][:,[0,2,1]]*[1,-1,1]
        n=a['NORMAL'][:,[0,2,1]]*[1,-1,1]
        parts.append((pos,n,a['TEXCOORD_0'],a['COLOR_0'],tex,idx))
    atlas=Image.new('RGBA',(2*N,2*N))
    for i in range(4):
        theta=i*pi/4
        chip,lo,hi,across,face=project(parts,O,i,theta,(N,N),.975)
        # Restrict colour bleed to 10 pixels. Projections are intended for small screen height.
        alphaMask=chip[:,:,3]<110
        dist,ix=distance_transform_edt(alphaMask,return_indices=True)
        chip[:,:,:3]=chip[ix[0],ix[1],:3]
        chip[dist>10,:3]=[71,108,48]
        chip[:,:,:3]=chip[:,:,:3]//8*8+4
        del dist,ix
        u0,v0=N*(i%2),N*(i//2)
        atlas.paste(Image.fromarray(chip),(u0,v0))
        pts=[];uv=[];faces=[];w=[];ns=[]
        for j in range(4):
            v=j/3
            for k in range(5):
                u=k/4;h=lo[1]+v*(hi[1]-lo[1])
                depth=(.137+.032*i)*sin(pi*u)*sin(pi*v)
                pt=across*mix(lo[0],hi[0],u)+Z*h+face*depth
                pts.append(pt);uv.append(((u0+4+(N-8)*u)/(2*N),(v0+4+(N-8)*(1-v))/(2*N)))
                ns.append(unit(face+Z*.47+across*(u-.5)*.49))
                w.append(.28 if k in [0,4] else 0.)
                if j<3 and k<4:
                    b=j*5+k;faces.extend([(b,b+1,b+6),(b,b+6,b+5)])
        g.block('far',pts,uv,faces,(1,1,1),w,.083*i,ns)
    atlas.save("Maps/MAT-17_far.png")
    g.fit(8,8,9);willow_export(g)
if __name__=='__main__':make()
