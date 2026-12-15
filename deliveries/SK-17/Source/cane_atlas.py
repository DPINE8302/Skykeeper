"""Generate individual, shaped far seed clusters from the original GLB triangles.
Run after build.py. No screen captures or external texture sources.
"""
from build import Build,palette,V,O,Z,UP,mix,unit
from test_geometry import read
from paint import save_alpha
from PIL import Image
from pathlib import Path
from math import atan2,cos,sin,pi
import numpy as np
def project(pieces,origin,k,axis):
    t=axis
    right=UP(t);face=UP(t-pi*.5)
    def uvmap(q):return np.column_stack([q@right,q[:,2]])
    bbox=np.vstack([uvmap(a[0]-origin) for a in pieces])
    lo=bbox.min(0);hi=bbox.max(0)
    W=204;H=256;sz=np.array([W,H]);area=hi-lo
    lo=lo-area*.009;hi=hi+area*.009;lo[1]=0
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
def make():
    key='FLR2-09'
    inputs=[]
    for m,tex,a,idx in read(Path('Models/FLR2-09_LOD0.glb')):
        xyz=a['POSITION'][:,[0,2,1]]*[1,-1,1]
        n=a['NORMAL'][:,[0,2,1]]*[1,-1,1]
        inputs.append((xyz,n,a['TEXCOORD_0'],a['COLOR_0'],tex,idx,a['TEXCOORD_1'][:,1]))
    g=Build(key,2)
    palette['sheaf']=('MAT-16',.87,1)
    atlas=Image.new('RGBA',(1024,1024))
    for k in range(10):
        phase=.16+.072*k
        parts=[]
        for xyz,n,uv,col,tex,indices,ph in inputs:
            mask=np.abs(ph-phase)<.001
            faces=indices[mask[indices].all(1)]
            if not len(faces):continue
            ids,inv=np.unique(faces,return_inverse=True)
            parts.append((xyz[ids],n[ids],uv[ids],col[ids],tex,inv.reshape(-1,3)))
        pts=parts[0][0]
        origin=pts[pts[:,2]<1e-5].mean(0)
        angle=atan2(*(pts.mean(0)-origin)[[1,0]])
        for side in range(2):
            slot=k*2+side;theta=angle+pi*.5*side
            im,lo,hi,right,face=project(parts,origin,k,theta)
            u0=(slot%5)*204;v0=(slot//5)*256
            atlas.paste(Image.fromarray(im),(u0,v0))
            pts3=[];norms=[];fs=[];wt=[];uv=[]
            for j in range(3):
                v=j*.5
                for i in range(3):
                    u=i*.5
                    center=origin+right*mix(lo[0],hi[0],u)+Z*v*hi[1]
                    curl=face*(.016+.016*v)*(1-abs(i-1))*v
                    center+=curl
                    pts3.append(center)
                    norms.append(unit(face+Z*.50+right*(i-1)*.17))
                    wt.append(v*.72)
                    uv.append(((u0+4+196*u)/1024,(v0+4+248*(1-v))/1024))
                    if j<2 and i<2:
                        a=j*3+i;fs.extend([(a,a+1,a+4),(a,a+4,a+3)])
            g.block('sheaf',pts3,uv,fs,(1,1,1),wt,phase,norms)
    save_alpha(atlas,'MAT-16_sheaf.png',1024,1024)
    g.fit(1,1,.85)
    g.export(dict(site='C1',assetId=g.asset,source='SK-17',collision='none',ground='align local +Y to slope normal',wind='UV1.x response / UV1.y phase',material='MAT-16',construction='2 section projections per waving clump; far only'))
if __name__=='__main__':make()
