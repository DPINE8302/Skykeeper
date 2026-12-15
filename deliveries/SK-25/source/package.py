"""Repack only originals; no dependency models, credentials, logs or previous packages."""
from pathlib import Path
import hashlib,zipfile,json,sys,subprocess as sp,os
os.chdir(Path(__file__).resolve().parents[1])
out=Path(sys.argv[1])
assert not out.exists() and out.name.startswith('SK-25-v') and out.suffix=='.zip'
assert json.loads(sp.check_output([sys.executable,'source/audit.py']))==json.loads(Path('qa/audit.json').read_bytes())
items={}
for pat in ['source/*.py','source/SK-25.blend','exports/SHP-*.glb','exports/GLD-*.glb','maps/*.jpg','qa/*.json','README.md']:
    found=list(Path().glob(pat));assert found,pat
    for f in found:items[str(f)]=f.read_bytes()
for stamp in ["RudderPerspective","RudderFront","RudderSide","RudderRear","RudderWire","RudderDetail","RudderMaterials","PackPerspective","PackFront","PackSide","PackMaterials","Sweep","Harness1","Stern1","PackRear","PackWire","PackDetail","Stern16","Stern46","Carrier","Afterdeck","Harness16","Harness31","HarnessSide","Sets"]:
    p=Path('previews',stamp+'.png')
    assert p.stat().st_size>1500,stamp
    if stamp.startswith(('Pack','Harness','Sets','Sweep')):assert p.stat().st_mtime>Path('exports/GLD-10_LOD0.glb').stat().st_mtime,stamp
    data=sp.check_output(['convert',str(p),'-quality','95','webp:-'])
    assert data[:4]==b'RIFF'
    items['previews/'+stamp+'.webp']=data
assert sum(s.endswith('.glb') for s in items)==10
digest=lambda b:hashlib.sha256(b).hexdigest()
seat=json.loads(items['qa/seat.json'])
assert len(seat['fit'])==3
assert all(m['carrier_vs_light_pairs']==m['carrier_vs_hull_after_0_1mm_aft']==0 and m['carrier_vs_hull_after_0_1mm_forward']>0 for m in seat['fit'].values())
manifest={k:digest(v) for k,v in sorted(items.items())}
items['FILE_HASHES.json']=json.dumps(manifest,indent=2).encode()
with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
    for k,z in sorted(items.items()):archive.writestr(k,z)
with zipfile.ZipFile(out) as archive:
    assert archive.testzip() is None
    assert set(archive.namelist())==set(items)
    for f,h in manifest.items():assert digest(archive.read(f))==h
print(len(manifest),'hashes and archive CRC verified',out,digest(out.read_bytes()))

