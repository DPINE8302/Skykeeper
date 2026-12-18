"""Repack only originals; no dependency models, credentials, logs or previous packages."""
from pathlib import Path
import hashlib,zipfile,json,sys,subprocess as sp,os
os.chdir(Path(__file__).resolve().parents[1])
out=Path(sys.argv[1])
assert not out.exists() and out.name.startswith('SK-07-v') and out.suffix=='.zip'
assert json.loads(sp.check_output([sys.executable,'source/audit.py']))==json.loads(Path('qa/audit.json').read_bytes())
items={}
for pat in ['source/*.py','source/SHP-10.blend','exports/SHP-10_*.glb','maps/*.jpg','qa/*.json','README.md','previews/Fold.mp4']:
    found=list(Path().glob(pat));assert found,pat
    for f in found:items[str(f)]=f.read_bytes()
for stamp in ['Perspective','Side','Front','Rear','Oak','Stowed','Wireframe','Materials','Deploy1','Deploy31','Deploy61','Berth','Scale']:
    p=Path('previews',stamp+'.png')
    assert p.stat().st_mtime>Path('source/docking.py').stat().st_mtime or stamp=='Materials',stamp
    data=sp.check_output(['convert',str(p),'-quality','95','webp:-'])
    assert data[:4]==b'RIFF'
    items['previews/'+stamp+'.webp']=data
assert sum(s.endswith('.glb') for s in items)==7
digest=lambda b:hashlib.sha256(b).hexdigest()
manifest={k:digest(v) for k,v in sorted(items.items())}
items['FILE_HASHES.json']=json.dumps(manifest,indent=2).encode()
with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
    for k,z in sorted(items.items()):archive.writestr(k,z)
with zipfile.ZipFile(out) as archive:
    assert archive.testzip() is None
    assert set(archive.namelist())==set(items)
    for f,h in manifest.items():assert digest(archive.read(f))==h
print(len(manifest),'hashes and archive CRC verified',out,digest(out.read_bytes()))
