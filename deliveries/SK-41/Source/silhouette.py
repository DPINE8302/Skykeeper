"""Orthographic alpha-mask union from indexed triangles, not painted proxies.
Five oblique or frontal views. Keep values descriptive: no engine acceptance.
"""
from test_geometry import *
from math import tau
from PIL import ImageFont
def raster(path,deg,w):
    n=path.stem;phi=radians(deg)
    right=np.array([cos(phi),0,-sin(phi)])
    up=np.array([0,1,0])
    pitch=.09;up=up*cos(pitch)-np.cross(right,up)*sin(pitch)
    out=np.zeros((w,w),dtype=bool)
    scale=w/3.58
    mid=1.5
    vert=np.vstack([a["POSITION"] for m,t,a,ix in read(path)])
    center=(vert.min(0)+vert.max(0))*.5
    for m,tex,a,indices in read(path):
        uv=a['TEXCOORD_0']
        xyz=a['POSITION'].astype(float)-center+[0.,1.5,0.]
        p=np.column_stack([w/2+(xyz@right)*scale,w/2-(xyz@up-mid)*scale])
        mask=m.get('alphaMode')=='MASK'
        if mask:H,W=tex.shape[:2]
        for ix in indices:
            q=p[ix];a1,b,c=q
            xmin,ymin=np.maximum(0,np.floor(q.min(0)).astype(int))
            xmax,ymax=np.minimum(w,np.ceil(q.max(0)).astype(int))
            if xmax<=xmin or ymax<=ymin:continue
            b=b-a1;c=c-a1
            det=b[0]*c[1]-b[1]*c[0]
            if abs(det)<1e-7:continue
            x=np.arange(xmin,xmax)+.5-a1[0];y=np.arange(ymin,ymax)[:,None]+.5-a1[1]
            u=(x*c[1]-y*c[0])/det;v=(b[0]*y-b[1]*x)/det
            hit=(u>=0)&(v>=0)&(u+v<=1)
            if mask and hit.any():
                r,s,t=uv[ix];coords=r+(s-r)*u[hit,None]+(t-r)*v[hit,None]
                px=np.floor((coords%1)*np.array([W,H])).astype(int)
                hit[hit]=tex[px[:,1],px[:,0],3]>.43*255
            out[ymin:ymax,xmin:xmax]|=hit
    return out
def study(asset):
    res={};w=380
    for angle in [0,35,65,90,145]:
        a,b,c=[raster(Path('Models')/(asset+'_LOD'+str(l)+'.glb'),angle,w) for l in range(3)]
        part={}
        for i,m in enumerate([a,b,c]):
            part['LOD'+str(i)]={'pixels':int(m.sum()),'IoUvsNear':round(float((m&a).sum()/(m|a).sum()),4),'areaRatioVsNear':round(float(m.sum()/a.sum()),4)}
        res[str(angle)]=part
    print(asset,res,flush=True)
    return res
if __name__=='__main__':
    report={k:study(k) for k in sys.argv[1:]}
    Path('Tests/silhouettes.json').write_text(json.dumps(report,indent=2))

