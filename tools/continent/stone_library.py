"""Compile CC0 surface measurements into contiguous, mipmapped BC7 slices.

Run with python3.11 and numpy, Pillow, ispc_texcomp. Only --fetch uses the
network. The asset id and SHA256 in scans.json pin each 2K JPG source archive.
No file is executed or extracted from those archives.
"""
import io, os, struct, json, zipfile, subprocess, argparse, hashlib
from pathlib import Path
import concurrent.futures
from PIL import Image
import ispc_texcomp as bc
import numpy as np

root=Path('Unity/Assets/StreamingAssets/Continent')
cache=Path(os.environ.get('SKY_CACHE','Library/Continent'))/'scans'
index=json.loads(Path(__file__).with_name('scans.json').read_text())
sources=('Rock024','Rock042L','Wood059','Rock049','Plaster007','Wood063',
         'Metal052C','Metal048C','Clay002','Concrete012','Ground108','Ground109',
         'Ground037','Rock018','Fabric045','Bark016','Ground068','Rock040')
res=2048

def source(key,fetch):
    path=cache/(key+'.zip')
    if not path.exists() and fetch:
        url='https://ambientcg.com/get?file='+key+'_2K-JPG.zip'
        tmp=path.with_suffix('.part')
        subprocess.run(['curl','-fsSL','--retry','3','--connect-timeout','10','--max-time','100',url,'-o',str(tmp)],check=True)
        if hashlib.sha256(tmp.read_bytes()).hexdigest()!=index[key]:raise ValueError('Review new source digest for '+key)
        tmp.replace(path)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=index[key]:raise ValueError('Corrupt surface '+key)
    return path

def maps(file):
    with zipfile.ZipFile(file)as z:
        def read(channel,gray=False,fallback=None):
            name=file.stem+'_2K-JPG_'+channel+'.jpg'
            if name not in z.namelist():
                if fallback is None:raise ValueError('Missing map '+name)
                return np.full((res,res),fallback,dtype='f')
            im=Image.open(io.BytesIO(z.read(name)))
            if im.size!=(res,res):raise ValueError(im.size)
            # PixelData starts at the bottom row. Retain the positive-green
            # tangent convention used by the source GL normal maps.
            return np.asarray(im.convert('L' if gray else 'RGB'),dtype='f')[::-1]/255.
        albedo=read('Color')
        gl=read('NormalGL')
        cavity=read('Metalness' if file.stem.startswith('Metal') else 'AmbientOcclusion',True,1.)
        height=read('Displacement',True)
        rough=read('Roughness',True)
        pigment=np.zeros((res,res,4),'u1')
        mineral=np.zeros_like(pigment)
        def unit(a):return np.clip(a*255+.5,0,255).astype('u1')
        # Preserve the scan's chromatic ratios and variations. At the material
        # mean the renderer uses the tint chosen for this specific stone.
        for i in range(3):
            c=albedo[:,:,i]
            pigment[:,:,i]=unit(.5+(c-c.mean())*.8/max(.29,c.mean()))
        pigment[:,:,3]=unit(.5+rough-rough.mean())
        mineral[:,:,:2]=unit(gl[:,:,:2])
        mineral[:,:,2]=unit(cavity)
        mineral[:,:,3]=unit(.5+height-height.mean())
        # Geometry can sample the very same residual relief used by the shader.
        (cache/(file.stem+'.height')).write_bytes(mineral[:,:,3].tobytes())
        return pigment,mineral

def mips(a,settings):
    while True:
        n=len(a)
        source=a if n>=4 else np.tile(a,(4//n,4//n,1))
        src=bc.RGBASurface(source.tobytes(),max(4,n),max(4,n))
        packet=bc.compress_blocks_bc7(src,settings)
        assert len(packet)==max(16,n*n)
        yield packet
        if n==1:break
        # Data is linear, including the residual colour and perceptual roughness.
        a=(a.reshape(n//2,2,n//2,2,4).mean((1,3),dtype='f')+.5).astype('u1')

def compile_layer(args):
    key,fetch,force=args
    file=source(key,fetch)
    path=cache/(key+'.bc7')
    if force or not path.exists() or path.stat().st_mtime<max(file.stat().st_mtime,Path(__file__).stat().st_mtime):
        settings=bc.BC7EncSettings.from_profile('alpha_basic')
        data=maps(file)
        with open(path.with_suffix('.tmp'),'wb') as f:
            for a in data:
                for chunk in mips(a,settings):f.write(chunk)
        path.with_suffix('.tmp').replace(path)
        print(key,flush=True)
    return path

def build(args):
    cache.mkdir(exist_ok=True,parents=True)
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.jobs) as pool:
        assets=list(pool.map(compile_layer,[(k,args.fetch,args.force) for k in sources]))
    file=root/'surfaces.bc7'
    size=sum(max(16,(res>>j)**2) for j in range(res.bit_length()))
    with open(file.with_suffix('.tmp'),'wb')as f:
        f.write(struct.pack('<4siii',b'STC1',res,len(sources),size))
        for layer in assets:
            packet=layer.read_bytes()
            if len(packet)!=2*size:raise ValueError(layer)
            f.write(packet)
    file.with_suffix('.tmp').replace(file)
    print(file.stat().st_size,hashlib.sha256(file.read_bytes()).hexdigest(),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fetch',action='store_true')
    p.add_argument('--force',action='store_true')
    p.add_argument('--jobs',type=int,default=3)
    build(p.parse_args())
