"""Build Skykeeper's local First Light Herbarium without changing the source packs.

From Projects/World, use python3.11 tools/continent/herbarium_pack.py --output DIR
with NumPy, Pillow (including BC7 decoding), ispc_texcomp and a Blender executable.
Only Runtime FBX, pigment PNG and per-specimen notes are unpacked, into scratch.

FLnnn-{0,1,2}.meshdata uses the standard 32-byte Art vertex format and no
embedded layers. COLOR is the fallback sRGB pigment. TEXCOORD0 is the author's
unmodified UV. TEXCOORD1.xyz is linear Breeze (sway, flutter, phase), .w is the
zero-based array slice / 255. Use Cull Off and the front-face semantic for back
lighting. Herbarium.bc7 has no header: FL001..100, bottom row first, all ten
mips of each 640-square sRGB slice, padded to complete 4-pixel blocks.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import ispc_texcomp as bc
import numpy as np
from PIL import Image


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[3] / 'Assets/3D/World Handoff/First Light Vegetation - 100 Species'
SIZE = 640
MIPS = tuple(SIZE >> k for k in range(SIZE.bit_length()))
STRIDE = sum(((n+3)//4)**2*16 for n in MIPS)
# Keep the extractor runnable in the same isolated interpreter as stone_library.
# In particular Blender and the game meshoptimizer are not Python dependencies.
VERTEX = np.dtype([('p','<3f'), ('n','4i1'), ('color','4u1'), ('uv','<2f'), ('pbr','4u1')])
HEADER = struct.Struct('<5i')


def require(test, label, cause):
    if not test:
        raise ValueError(f'{label}: {cause}')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def blender_path(value=None):
    candidates = [
        value, os.environ.get('BLENDER'), shutil.which('blender'),
        '/Applications/Blender.app/Contents/MacOS/Blender',
        Path.home() / 'Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender',
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return str(Path(candidate).resolve())
    raise FileNotFoundError('Pass --blender /path/to/Blender or set BLENDER.')


def prepare(source, work):
    manifest = json.loads((source / 'FirstLight_Herbarium_Manifest.json').read_text())
    rows = sorted(manifest['species'], key=lambda q:q['code'])
    require([p['code'] for p in rows] == [f'FL{i+1:03}' for i in range(100)],
            source, 'expected the complete FL001 to FL100 set')
    for volume in manifest['volumes']:
        file = source / volume['file']
        require(file.stat().st_size == volume['bytes'] and digest(file.read_bytes()) == volume['sha256'],
                file, 'handoff ZIP differs from manifest')
        with ZipFile(file) as archive:
            for p in rows:
                if p['volume'] != volume['volume']:
                    continue
                code = p['code']
                folder = work / code
                folder.mkdir()
                base = manifest['archive_root']+p['within_zip']+'/'
                details = archive.read(base+code+'.json')
                info = json.loads(details)
                require(info['id'] == p['key'] and len(info['meshes']) == 3, code, 'identity mismatch')
                (folder / (code+'.json')).write_bytes(details)
                for key in ('fbx', 'base_map'):
                    name = info['integration'][key]
                    require(Path(name).name == name, code, 'unexpected runtime filename')
                    relative = 'Runtime/'+name
                    content = archive.read(base+relative)
                    require(digest(content) == info['sha256'][relative], code, 'changed '+name)
                    (folder / name).write_bytes(content)
    require(all((work / p['code']).is_dir() for p in rows), source, 'missing archive members')
    return manifest, rows


# IEC sRGB. Average light, not display values, as coverage decreases.
u = np.arange(256, dtype='f')/255
LINEAR = np.where(u <= .04045, u/12.92, ((u+.055)/1.055)**2.4)


def srgb(linear):
    v = np.where(linear <= .0031308, 12.92*linear, 1.055*linear**(1./2.4)-.055)
    return np.clip(v*255+.5, 0, 255).astype('u1')


def pigments(file):
    with Image.open(file) as im:
        require(im.size == (SIZE,SIZE) and im.mode == 'RGB', file, 'unexpected pigment atlas')
        return np.ascontiguousarray(np.asarray(im)[::-1])


def mip_chain(rgb):
    data = LINEAR[rgb]
    for n in MIPS:
        yield rgb if n == SIZE else srgb(data)
        if n == 1:
            break
        if n == 5:
            # 5 -> 2: the middle row and column contribute equally to both sides.
            weights = np.array([[.4,.4,.2,0,0],[0,0,.2,.4,.4]],dtype='f')
            data = np.einsum('ai,ijc,bj->abc', weights, data, weights)
        else:
            data = data.reshape(n//2,2,n//2,2,3).mean((1,3),dtype='f')


def sample_atlas(rgb, uv):
    """Match the GPU's linear-light bilinear sample at each original corner."""
    q = uv*SIZE-.5
    floor = np.floor(q).astype('i')
    x,y = floor.T
    u,v = (q-floor).T[:,:,None]
    a = LINEAR[rgb[y, x]]*(1-u) + LINEAR[rgb[y, x+1]]*u
    b = LINEAR[rgb[y+1, x]]*(1-u) + LINEAR[rgb[y+1, x+1]]*u
    return srgb(a*(1-v) + b*v)


def atlas_layer(folder):
    rgb = pigments(next(folder.glob('*_Pigments.png')))
    settings = bc.BC7EncSettings.from_profile('basic')
    stats = []
    with (folder / 'slice.bc7').open('wb') as out:
        for mip in mip_chain(rgb):
            size = len(mip)
            side = (size+3)//4*4
            padded = np.full((side,side,4),255,'u1')
            padded[:,:,:3] = np.pad(mip, ((0,side-size),(0,side-size),(0,0)), mode='edge')
            encoded = bc.compress_blocks_bc7(bc.RGBASurface(padded.tobytes(),side,side),settings)
            require(len(encoded) == side*side, folder.name, f'BC7 length for mip {size}')
            out.write(encoded)
            decoded = Image.frombytes('RGBA',(side,side),encoded,'bcn',(7,'BC7'))
            # Compare stored color bytes directly to the source, including
            # orientation, the 5 -> 2 level, and partial blocks at the edge.
            error = np.abs(np.asarray(decoded)[:size,:size,:3].astype('i2')-mip)
            stats.append((float(error.mean()), int(error.max())))
        require(out.tell() == STRIDE, folder.name, 'incomplete pigment slice')
    require(stats[0][0] < 2., folder.name, 'excessive pigment error')
    return stats


def packed_vertices(data, rgb, index):
    # Blender's Z is up. Swapping Y/Z is a reflection, so reverse each winding
    # exactly once and transform the authored normals without a second flip.
    rows = np.zeros(len(data['pos']), VERTEX)
    rows['p'] = data['pos'][:,[0,2,1]]
    rows['n'][:,:3] = np.rint(data['normal'][:,[0,2,1]]*127)
    rows['n'][:,3] = 127
    rows['uv'] = data['uv']
    rows['pbr'][:,:3] = np.rint(np.clip(data['wind'][:,:3],0,1)*255)
    rows['pbr'][:,3] = index
    rows['color'][:,:3] = sample_atlas(rgb, data['uv'])
    rows['color'][:,3] = 255
    # Reuse only identical *packed corners*, retaining every painted seam,
    # hard normal and spatial wind field. Preserve first use for GPU locality.
    _, first, lookup = np.unique(rows.view('V32').ravel(),return_index=True,return_inverse=True)
    order = np.argsort(first)
    reverse = np.empty(len(order),'<u4')
    reverse[order] = np.arange(len(order), dtype='<u4')
    ix = reverse[lookup.reshape(-1)[data['triangles'][:,[0,2,1]]]]
    return rows[first[order]], np.ascontiguousarray(ix)


def normal_of(tri):
    edges = tri[:,1:]-tri[:,:1]
    return np.cross(edges[:,0],edges[:,1])


def xyz(v):
    return {key:float(x) for key,x in zip('xyz',v)}


def audit_mesh(file, data, rgb, index, spec):
    """Read the exported buffer independently, including the indexed corner domains."""
    with file.open('rb') as stream:
        count, opaque, glass, layers, dim = HEADER.unpack(stream.read(HEADER.size))
        require(opaque == spec['triangles']*3 and not (glass or layers or dim), file, 'mesh header')
        v = np.fromfile(stream,VERTEX,count)
        t = np.fromfile(stream,'<u4',opaque).reshape(-1,3)
        require(stream.tell() == file.stat().st_size and t.max() < count, file, 'mesh size or index')
    source = data['triangles'][:,[0,2,1]]
    require(np.array_equal(v['p'][t],data['pos'][source][:,:,[0,2,1]]),file,'positions')
    require(np.array_equal(v['uv'][t],data['uv'][source]),file,'UV seam lost')
    require(np.all(v['pbr'][:,3] == index) and np.all(v['color'][:,3] == 255),file,'slice or opacity')
    require(np.array_equal(v['color'][:,:3],sample_atlas(rgb, v['uv'])),file,'sRGB vertex pigment')
    breeze = np.abs(v['pbr'][t,:3].astype('f')/255.-data['wind'][source,:3])
    require(breeze.max() <= .5/255+.000001 and not np.any(v['pbr'][v['p'][:,1]<.00005,0]),
            file,'wind quantization or moving root')
    n = v['n'][:,:3].astype('f')/127
    err = np.max(np.abs(n[t]-data['normal'][source][:,:,[0,2,1]]))
    require(err <= .5/127+.000001, file, 'corner normal quantization')
    after = normal_of(v['p'][t])
    before = normal_of(data['pos'][data['triangles']])[:,[0,2,1]]
    require(np.all((before*after).sum(axis=1)>0),file,'triangle flipped or collapsed')
    u = v['uv'][t]
    a,b = (u[:,1]-u[:,0]),(u[:,2]-u[:,0])
    require(np.all(a[:,0]*b[:,1]-a[:,1]*b[:,0] != 0),file,'collapsed UV')
    lo, hi = v['p'].min(0), v['p'].max(0)
    delta = np.max(np.abs(np.array([lo,hi])-np.array(spec['bounds_m_z_up'])[:,[0,2,1]]))
    require(delta < .00002, file, 'metre bounds or pivot')
    return dict(vertices=count, triangles=len(t), lo=xyz(lo), hi=xyz(hi),
                maxBoundsError=float(delta), maxWindError=float(breeze.max()), maxNormalError=float(err))


def pack_species(folder, out, p):
    code = p['code']
    info = json.loads((folder / (code+'.json')).read_text())
    integration = info['integration']
    atlas = pigments(folder / integration['base_map'])
    index = int(code[2:])-1
    record = {k:p[k] for k in ('code','key','name','region','site','habit','height_m')}
    record.update(slice=index, character=info['character'], collision=integration['collision'],
                  lod_screen_heights=integration['lod_screen_heights'], meshes=[])
    for level,spec in enumerate(info['meshes']):
        name = f'{code}-{level}'
        with np.load(folder / (name+'.npz'),allow_pickle=False) as arrays:
            data = dict(arrays)
        v, t = packed_vertices(data, atlas, index)
        file = out / (name+'.meshdata')
        with file.open('wb') as stream:
            stream.write(HEADER.pack(len(v),t.size,0,0,0))
            v.tofile(stream)
            t.tofile(stream)
        record['meshes'].append(audit_mesh(file,data,atlas,index,spec))
    return record

def build(output, source=SOURCE, blender=None, jobs=3, scratch=None):
    """Validate in isolation. Replace only herbarium products after all checks pass."""
    output = Path(output).resolve()
    source = Path(source).resolve()
    blender = blender_path(blender)
    if scratch:
        Path(scratch).mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='Herbarium-',dir=scratch) as tmp:
        root = Path(tmp).resolve()
        out = root / 'built'
        out.mkdir()
        manifest, rows = prepare(source, root)
        folders = [root / r['code'] for r in rows]
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            textures = [pool.submit(atlas_layer, folder) for folder in folders]
            subprocess.run([blender,'--background','--factory-startup','--disable-autoexec',
                            '-t','3','--python-exit-code','1','-P',str(HERE/'herbarium_extract.py'),
                            '--',str(root)],check=True)
            plants = []
            with (out / 'Herbarium.bc7').open('wb') as atlas:
                for p, folder, job in zip(rows,folders,textures):
                    errors = job.result()
                    record = pack_species(folder, out, p)
                    layer = (folder / 'slice.bc7').read_bytes()
                    require(len(layer) == STRIDE and atlas.tell() == STRIDE*record['slice'],
                            p['code'], 'unexpected BC7 offset')
                    atlas.write(layer)
                    record.update(pigmentMeanError=errors[0][0], pigmentMaxError=errors[0][1],
                                  sliceSHA256=digest(layer))
                    plants.append(record)
                    print('Verified pack', p['code'], flush=True)
        counts = [sum(p['meshes'][i]['triangles'] for p in plants) for i in range(3)]
        require(counts == manifest['validation']['LOD_combined_triangle_counts'], out, 'LOD totals')
        catalogue = dict(version=manifest['version'], blender=(root / 'blender.txt').read_text(),
                         size=SIZE, stride=STRIDE, levels=len(MIPS), species=plants)
        (out / 'herbarium.json').write_text(json.dumps(catalogue, indent=2, ensure_ascii=False)+'\n')
        # JSON is the last product published. Copy only known names, atomically
        # replacing the corresponding old file without deleting unrelated data.
        output.mkdir(parents=True, exist_ok=True)
        for file in sorted(out.iterdir(),key=lambda f:f.suffix == '.json'):
            path = output / file.name
            if path.is_file() and digest(file.read_bytes()) == digest(path.read_bytes()):
                continue
            temp = path.with_suffix(path.suffix+'.part')
            shutil.copyfile(file, temp)
            temp.replace(path)
    print('Checked', len(plants), 'species. LOD triangles', counts, flush=True)
    return catalogue


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--source',type=Path,default=SOURCE)
    parser.add_argument('--scratch',type=Path)
    parser.add_argument('--blender')
    parser.add_argument('--jobs',type=int,default=3)
    build(**vars(parser.parse_args()))
