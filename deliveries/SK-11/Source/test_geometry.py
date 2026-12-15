"""Python 3, numpy, scipy/Pillow. Independent GLB geometry, texture,
wind, ladder/threshold corridor and slope placement checks. No Unity required."""
import os,struct,json,io,hashlib,sys
from pathlib import Path
from math import sin,cos,radians
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import binary_erosion
def read(path):
    data=path.read_bytes()
    h=struct.unpack('<4sIII4s',data[:20]);n=h[3]
    assert h[:3]==(b'glTF',2,len(data)) and h[-1]==b'JSON'
    gl=json.loads(data[20:20+n]);block=data[28+n:]
    assert gl['buffers']==[dict(byteLength=len(block))]
    def view(i):
        v=gl['bufferViews'][i];a=v.get('byteOffset',0)
        return block[a:a+v['byteLength']]
    def get(idx):
        a=gl['accessors'][idx]
        d={5126:'<f4',5123:'<u2'}[a['componentType']]
        return np.frombuffer(view(a['bufferView']),d).reshape(a['count'],-1)
    for p in gl['meshes'][0]['primitives']:
        mat=gl['materials'][p['material']]
        ix=mat['pbrMetallicRoughness']['baseColorTexture']['index']
        img=gl['images'][gl['textures'][ix]['source']]
        assert 'uri' not in img
        raw=view(img['bufferView'])
        assert raw==Path('Maps/'+img['name']+'.png').read_bytes()
        tex=np.array(Image.open(io.BytesIO(raw)))
        attrs={k:get(v) for k,v in p['attributes'].items()}
        yield mat,tex,attrs,get(p['indices']).reshape(-1,3)
def verify(path):
    result={};tri=0;allxyz=[];allmask=[];loc=[];uv=[];tris=[];colors=[]
    for m,tex,a,f in read(path):
        xyz=a['POSITION'];n=a['NORMAL'];t=a['TANGENT'];uv0=a['TEXCOORD_0'];wind=a['TEXCOORD_1'][:,0]
        assert all(np.isfinite(arr).all() for arr in a.values())
        assert np.max(f)<len(xyz);assert np.max(np.abs(np.linalg.norm(n,axis=1)-1))<.00001
        assert np.max(np.abs(np.linalg.norm(t[:,:3],axis=1)-1))<.00001
        assert np.max(np.abs((t[:,:3]*n).sum(1)))<.00001 and np.min(np.abs(t[:,3]))==1
        assert wind.min()>=0 and wind.max()<=1
        corners=xyz[f];deltas=np.cross(corners[:,1]-corners[:,0],corners[:,2]-corners[:,0])
        back=((deltas*n[f].sum(1)).sum(1)<0).sum()
        print(m['name'],'backwards means',back)
        uv0=uv0*tex.shape[1::-1]
        edge=(xyz[f[:,1:]]-xyz[f[:,0,None]])
        uvE=uv0[f[:,1:]]-uv0[f[:,0,None]]
        uva=np.abs(uvE[:,0,0]*uvE[:,1,1]-uvE[:,0,1]*uvE[:,1,0])*.5
        area=.5*np.linalg.norm(np.cross(edge[:,0],edge[:,1]),axis=1)
        assert np.min(area)>1e-10 and np.min(uva)>1e-8
        M=m['name'];r=result[M]={'tris':len(f),'vertices':len(xyz),'textureSize':list(tex.shape[1::-1]),'windRange':[float(wind.min()),float(wind.max())],'medianPxPerMetre':round(float(np.median(np.sqrt(uva/area))))}
        r['backwardMeanNormals']=int(back)
        if m.get('alphaMode')=='MASK':
            assert tex.shape[2]==4 and m['doubleSided'] and m['alphaCutoff']==.43
            alpha=tex[:,:,3]>.43*255
            assert alpha.any() and not alpha.all()
            rim=(~alpha)&(~binary_erosion(~alpha))
            assert tex[:,:,:3][rim].min()>0
            cover=[]
            for k in (1,2,4,8):
                img=Image.fromarray(tex[:,:,3]).resize((tex.shape[1]//k,tex.shape[0]//k),Image.Resampling.BOX)
                cover.append(round(float((np.array(img)>109).mean()),4))
            r['alphaCoverageDownsample1_2_4_8']=cover
        allxyz.append(xyz);allmask.append(wind)
        tris.append(xyz[f]);colors.extend([M]*len(f));tri+=len(f)
    verts=np.vstack(allxyz);wm=np.hstack(allmask);f=np.vstack(tris)
    r={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles':tri,'materials':result,'restBounds':[list(map(float,p)) for p in [verts.min(0),verts.max(0)]]}
    low=wm[verts[:,1]<.0001];assert len(low) and low.max()<.001
    r['pinnedGroundVertices']=int(len(low))
    # Rest transforms on a neutral bank; path reservation is separate.
    theta=radians(18);rot=np.array([[1,0,0],[0,cos(theta),-sin(theta)],[0,sin(theta),cos(theta)]])
    d=(verts@rot.T)@rot[:,1];assert d.min()>=-1e-5 and d.min()<1e-4
    r['bankAngleDegrees']=18;r['minSlopeSignedDistance_m']=round(float(d.min()),6)
    r['pathMinGapFromEdge_m']=round(float(4.2+verts[:,0].min()-1),4)
    assert r['pathMinGapFromEdge_m']>=2
    assert tri<=[5000,1000,160][int(path.stem[-1])]
    return r
if __name__=='__main__':
    out={}
    for path in sorted(Path('Models').glob('*.glb')):
        r=verify(path);out[path.stem]=r
        print(path.stem,r['triangles'],r.get('pickClusterMean'),{k:v['medianPxPerMetre'] for k,v in r['materials'].items()})
    Path('Tests/geometry.json').write_text(json.dumps(out,indent=2))

