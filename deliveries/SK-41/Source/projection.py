"""Generate distant wall plant projections from the original GLB triangles.
Run after build.py. No screen captures or external texture sources.
"""
from build import Build,palette,V,O,Z,UP,mix,unit
from test_geometry import read
from paint import save_mask
from PIL import Image
from pathlib import Path
from math import atan2,cos,sin,pi
import numpy as np
def project(pieces,origin,k,axis,size=(300,512),low=0):
    t=axis
    right=UP(t);face=UP(t-pi*.5)
    def uvmap(q):return np.column_stack([q@right,q[:,2]])
    bbox=np.vstack([uvmap(a[0]-origin) for a in pieces])
    lo=bbox.min(0);hi=bbox.max(0)
    W,H=size;sz=np.array([W,H]);area=hi-lo
    lo=lo-area*.009;hi=hi+area*.009;lo[1]=low
    scale=(sz-[8,8])/(hi-lo)
    Zb=np.full((H,W),-1000.)
    rgba=np.zeros((H,W,4),dtype='uint8')
    for v,n,uv,col,tex,idx in pieces:
        xyz=v-origin
        uvp=(uvmap(xyz)-lo)*scale+[4,4]
        uvp[:,1]=H-uvp[:,1]
        depth=xyz@face
        th,tw=tex.shape[:2]
        for j in idx:
            tri=uvp[j]
            a,b,c=tri;b=b-a;c=c-a;det=b[0]*c[1]-b[1]*c[0]
            if abs(det)<1e-7:continue
            x0,y0=np.maximum(0,np.floor(tri.min(0)).astype(int));x1,y1=np.minimum(sz,np.ceil(tri.max(0)).astype(int))
            if x1<=x0 or y1<=y0:continue
            x=np.arange(x0,x1)+.5-a[0];y=np.arange(y0,y1)[:,None]+.5-a[1]
            s=(x*c[1]-y*c[0])/det;t0=(b[0]*y-b[1]*x)/det
            Y,X=np.where((s>=0)&(t0>=0)&(s+t0<=1))
            if not len(Y):continue
            weight=np.column_stack([1-s[Y,X]-t0[Y,X],s[Y,X],t0[Y,X]])
            z=weight@depth[j];px,py=X+x0,Y+y0
            u=(weight@uv[j])%1
            rgb=tex[np.floor(u[:,1]*th).astype(int),np.floor(u[:,0]*tw).astype(int)]
            keep=(Zb[py,px]<z)
            if rgb.shape[1]==4:keep&=rgb[:,3]>.43*255
            l=.87+.21*np.abs((weight@n[j])[:,2])
            albedo=rgb[:,:3]*np.power((weight@col[j])[:,:3],1/2.2)*l[:,None]
            Zb[py[keep],px[keep]]=z[keep]
            rgba[py[keep],px[keep],:3]=np.clip(albedo[keep],1,255).astype('uint8')
            rgba[py[keep],px[keep],3]=255
    return rgba,lo,hi,right,face
def make(g):
    # A folded coverage sheet away from the path. Three actual pads and a low stem remain solid.
    ivy=g.asset=='FLR2-07'
    tag='ivyfar' if ivy else 'wisfar'
    spec=(768,1152) if ivy else (1152,1152)
    ob=Path('Models')/(g.asset+'_LOD0.glb')
    parts=[]
    for m,tex,a,idx in read(ob):
        if m['name']=='MAT-20_pad':continue
        xyz=a['POSITION'][:,[0,2,1]]*[1,-1,1]
        n=a['NORMAL'][:,[0,2,1]]*[1,-1,1]
        parts.append((xyz,n,a['TEXCOORD_0'],a['COLOR_0'],tex,idx))
    start=.115
    arr,lo,hi,_,_=project(parts,O,0,0,spec,start)
    im=Image.fromarray(arr)
    save_mask(im,tag,*spec)
    a,b=parts[0][0][:,2].min(),3.
    x0=min(t[0][:,0].min() for t in parts);x1=max(t[0][:,0].max() for t in parts)
    cols=6;rows=[start,.57,1.22,1.78,2.27,2.61,b]
    pts=[];uv=[];faces=[];ws=[];phase=[]
    for j,z in enumerate(rows):
        for i in range(cols+1):
            u=i/cols;x=mix(x0,x1,u)
            # Crest behind the stem, broadest wave towards the hanging tips.
            depth=.267 if ivy else .844
            k=.765+.176*cos(i*2.6+j*.56)+.055*sin(3.3*i+j*2.7)
            y=-depth*k
            spine=-.06 if ivy else .071
            if abs(x-spine)<(.259 if ivy else .414):
                y=[-.051,-.083,-.061,-.115,-.125,.015,-.129][j]*(1 if ivy else 1.8)
            pts.append(V(x,y,z))
            du=(x-lo[0])/(hi[0]-lo[0]);dv=(z-lo[1])/(hi[1]-lo[1])
            uv.append(((4+(spec[0]-8)*du)/spec[0],(4+(spec[1]-8)*(1-dv))/spec[1]))
            ws.append(0 if abs(x-spine)<.31 else .53*min(1,(3.-z)*.77))
            phase.append((i%3)*.27)
            if i<cols and j<6:
                t=j*(cols+1)+i;faces.extend([(t,t+1,t+cols+2),(t,t+cols+2,t+cols+1)])
    g.block(tag,pts,uv,faces,(1.,1.,1.),ws,phase)

