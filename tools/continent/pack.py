"""Bake private Refresh GLBs into bounded, streamable meshes. Run at repository root."""
from glb import load,instances
from pigments import recover
import io,os,ctypes,json,sys,re,struct,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
import meshoptimizer as mo

ROOT=Path('Unity/Assets/StreamingAssets/Continent')
CACHE=Path(os.environ.get('SKY_CACHE','Library/Continent'))
DT=np.dtype([('p','<3f'),('n','i1',4),('color','u1',4),('uv','<2f'),('pbr','u1',4)])
def rgb(c):
    return np.clip(np.where(c<.0031308,12.92*c,1.055*np.maximum(c,0)**(1/2.4)-.055)*255+.5,0,255).astype('u1')

def bake(v,ix,count):
    sky=ctypes.CDLL(str(CACHE/'sky.dylib')).sky
    p=np.ascontiguousarray(v['p']);n=np.ascontiguousarray(v['n'][:,:3],dtype='f')/127
    result=np.zeros(len(v),'f')
    def ptr(a):return ctypes.c_void_p(a.ctypes.data)
    sky(len(v),ptr(p),ptr(n),ix.size,ptr(ix),ptr(result),count)
    v['color'][:,3]=np.clip(255*result,0,255)

def compact(indices,n):
    used=np.zeros(n,bool)
    used[indices]=True
    return used,np.cumsum(used,dtype=np.uint32)[indices]-1

def reduced(ix,xyz,n,sloppy=True):
    ix=ix.ravel()
    if not len(ix) or ix.size<=n*3:return ix
    dest=np.empty_like(ix)
    size=(mo.simplify_sloppy if sloppy else mo.simplify)(dest,ix,xyz,target_index_count=int(n*3),target_error=.15 if sloppy else .0007)
    return dest[:size] if size else ix

def collider(name,p,indices):
    # Weld coincident UV seams. Keep stair treads and trim, omit detached
    # leaves, water, invisible annotations and decorative glass fragments.
    p=np.ascontiguousarray(np.round(p,4))
    _,unique,remap=np.unique(p.view('V12'),return_index=True,return_inverse=True)
    xyz=p[unique]
    ix=remap[indices].astype('<u4').reshape(-1,3)
    ix=ix[(ix[:,0]!=ix[:,1])&(ix[:,0]!=ix[:,2])&(ix[:,1]!=ix[:,2])]
    ix=reduced(ix,xyz,36000,False)
    used,ix=compact(ix,len(xyz))
    with open(ROOT/(name+'.hull'),'wb') as f:
        f.write(struct.pack('ii',used.sum(),len(ix)))
        xyz[used].tofile(f);ix.tofile(f)

def write(name,v,opaque,glass,layers=(),dim=0):
    ix=np.concatenate([opaque.ravel(),glass.ravel()]).astype('<u4')
    used,ix=compact(ix,len(v))
    assert np.isfinite(v['p']).all() and np.isfinite(v['uv']).all()
    with open(ROOT/(name+'.meshdata'),'wb') as f:
        f.write(struct.pack('iiiii',used.sum(),opaque.size,glass.size,len(layers),dim))
        v[used].tofile(f);ix.tofile(f)
        for layer in layers:layer.tofile(f)

def build(name,source,select=None,pivot=None,alloy=None):
    g,offset=load(source)
    raw=source.read_bytes()
    hero=name.startswith('ST')
    dim=512 if hero else 256
    def view(i):
        b=g['bufferViews'][i];base=offset+b.get('byteOffset',0)
        return memoryview(raw)[base:base+b['byteLength']]
    def read(i):
        a=g['accessors'][i]
        fmt={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        d={'VEC3':3,'VEC2':2,'VEC4':4,'SCALAR':1}[a['type']]
        assert not g['bufferViews'][a['bufferView']].get('byteStride')
        return np.frombuffer(view(a['bufferView']),fmt,a['count']*d,offset=a.get('byteOffset',0)).reshape(-1,d)
    def image(item):
        k=g['textures'][item['index']]['source']
        im=Image.open(io.BytesIO(view(g['images'][k]['bufferView']))).convert('RGB')
        return np.array(im.resize((dim,dim),Image.Resampling.LANCZOS))
    layers=[];cache={};mats=[]
    include=None
    if select:
        include={p.get('material',0) for node,_,prims in instances(g) if select(node.get('name','').lower()) for p in prims}
    for mi,m in enumerate(g['materials']):
        if include!=None and mi not in include:
            mats.append(None)
            continue
        p=m.get('pbrMetallicRoughness',{});mat=m.get('name','').lower()
        metal=p.get('metallicFactor',1);rough=p.get('roughnessFactor',1)
        base=np.array(p.get('baseColorFactor',[1,1,1,1])[:3])
        glow=max(m.get('emissiveFactor',[0]))*m.get('extensions',{}).get('KHR_materials_emissive_strength',{}).get('emissiveStrength',1)
        transparent='KHR_materials_transmission' in m.get('extensions',{}) or m.get('alphaMode')=='BLEND' or bool(re.search(r'cobalt glass|thin glazing|thin glass|window glass',mat))
        keys=[p.get('baseColorTexture'),m.get('normalTexture'),p.get('metallicRoughnessTexture')]
        pigment=recover(mat) if not keys[0] and 'baseColorFactor' not in p and 'emissiveFactor' not in m else None
        if pigment:
            col,order,metal,rough=pigment
            mats.append((np.array(col,dtype='u1'),0,[order,metal*255,rough*255,0],transparent or 'glazing' in mat,np.ones(3)))
            continue
        ids=tuple(t['index'] if t else -1 for t in keys)
        k=0;avg=np.ones(3)
        if max(ids)>=0:
            if ids not in cache:
                tex=np.full((2,dim,dim,4),255,'u1');tex[1,:,:,:2]=128
                if keys[0]:tex[0,:,:,:3]=image(keys[0])
                if keys[1]:tex[1,:,:,:2]=image(keys[1])[:,:,:2]
                if keys[2]:tex[1,:,:,2:]=image(keys[2])[:,:,1:3]
                layers.append(tex)
                cache[ids]=(len(layers),np.mean(tex[0,:,:,:3],axis=(0,1))/255)
            k,avg=cache[ids]
        # Refitted clockwork has its own fired and polished alloys.
        if alloy and mat in alloy:
            metal,rough=.81,.258
            mats.append((np.array(alloy[mat],dtype='u1'),0,[246,metal*255,rough*255,0],False,avg))
            continue
        mats.append((rgb(base),k,np.clip([k,metal*255,rough*255,min(1,glow*.55)*255],0,255),transparent,avg))
    assert len(layers)<226
    vs=[];groups=[[],[]];hit=[];far=[];start=0
    for node,m,primitives in instances(g):
        label=node.get('name','').lower()
        if select and not select(label):continue
        if re.search('removable ceramic|studio sweep|studio ground|photography only|non-export cyc|stage only|^ucx_|^col_|collision only|mannequin|scale reference|test figure',label):continue
        m[2,:]*=-1
        # The turnarounds close paired doors for display. Open each real leaf
        # about its jamb, preserving ironwork and collision in the same transform.
        hinge=None
        if name=='ST01' and 'gate • ' in label and 'leaf' in label:
            hinge=(4.19 if 'east' in label else 2.17,-.94,'east' in label)
        if name=='ST02' and 'entry | door hinges' in label:
            east=m[0,3]>-7.5;hinge=(-6.76 if east else -8.23,-.06,east)
        if name=='ST04' and 'door • inward' in label:hinge=(1.2 if 'east' in label else -1.2,-6.7,'east' in label)
        if name=='ST05' and label.startswith('door ·'):hinge=(.77 if 'east' in label else -.77,-6.37,'east' in label)
        if hinge:
            a,b,right=hinge;t=np.deg2rad(101 if right else -101);s,c=np.sin(t),np.cos(t)
            rot=np.array([[c,0,s],[0,1,0],[-s,0,c]]);pivot=np.array([a,0,b])
            m[:3,3]=rot@(m[:3,3]-pivot)+pivot;m[:3,:3]=rot@m[:3,:3]
        normal=np.linalg.inv(m[:3,:3]).T
        for prim in primitives:
            if prim.get('mode',4)!=4:continue
            attr=prim['attributes'];p=read(attr['POSITION']);tri=read(prim['indices']).astype('<u4').reshape(-1,3)
            v=np.zeros(len(p),DT);v['p']=p@m[:3,:3].T+m[:3,3]
            if 'NORMAL' in attr:n=read(attr['NORMAL'])@normal.T
            else:
                a,b,c=v['p'][tri].transpose(1,0,2)
                n=np.zeros_like(p);np.add.at(n,tri,np.cross(b-a,c-a)[:,None,:])
            n/=np.maximum(.00001,np.linalg.norm(n,axis=1))[:,None]
            v['n'][:,:3]=np.round(n*127);v['n'][:,3]=127
            if 'TEXCOORD_0' in attr:v['uv']=read(attr['TEXCOORD_0'])
            col,k,pbr,glass,avg=mats[prim.get('material',0)]
            v['color'][:,:3]=col;v['pbr']=pbr
            if 'COLOR_0' in attr and not alloy:
                a=read(attr['COLOR_0'])[:,:3]
                if a.dtype.kind=='u':a=a.astype('f')/np.iinfo(a.dtype).max
                v['color'][:,:3]=col*(rgb(a)/255)
            fc=v['color'][:,:3].copy()
            if k:
                uv=np.floor((v['uv']%1)*dim).astype(int)%dim
                tint=layers[k-1][0,uv[:,1],uv[:,0],:3]
                fc[:]=fc*(.68*tint/255+.32*avg)
            far.append(fc)
            if np.linalg.det(m[:3,:3])<0:tri=tri[:,[0,2,1]]
            ix=(start+tri).ravel()
            if not re.search('leaves|petals|blossom|vine|wisteria|waterfall|spray|chain drop|mist |ivy |runoff|overflow skin|spindrift|pollen|flowing water|puddle',label):hit.append(ix)
            groups[int(glass)].append(ix);vs.append(v);start+=len(v)
    v=np.concatenate(vs);del vs
    if pivot is not None:v['p']-=np.array(pivot,dtype='f')
    xyz=np.ascontiguousarray(v['p']);ix,glass=[np.concatenate(a) if a else np.empty(0,'<u4') for a in groups]
    print(name, 'bounds',xyz.min(0).round(2), xyz.max(0).round(2),'tri',ix.size//3,'glass',glass.size//3,'textures',len(layers),flush=True)
    assert np.abs(xyz).max()<125
    bake(v,ix,24 if hero else 14)
    write(name+'-0',v,ix,glass,layers,dim)
    collider(name,xyz,np.concatenate(hit))
    v['color'][:,:3]=np.concatenate(far)
    v['pbr'][v['pbr'][:,0]<245,0]=0
    for level,target in [(1,92000 if hero else 29000),(2,10500 if hero else 2600)]:
        write(name+'-'+str(level),v,reduced(ix,xyz,target),reduced(glass,xyz,max(120,target//18)))
    return dict(sha256=hashlib.sha256(raw).hexdigest(),lo=xyz.min(0).tolist(),hi=xyz.max(0).tolist(),tri=(ix.size+glass.size)//3)

if __name__=='__main__':
    sources=json.load(open('tools/continent/library.json'))
    ROOT.mkdir(exist_ok=True,parents=True)
    for name,src in sources.items():
        if len(sys.argv)>1 and not any(re.fullmatch(a,name) for a in sys.argv[1:]):continue
        f=CACHE/src if name.startswith('ST') else Path('../../Assets/3D/Refresh/20_Buildings')/src
        info=build(name,f)
        (CACHE/(name+'.json')).write_text(json.dumps(info))
