"""Repack only originals; no dependency models, credentials, logs or previous packages."""
from pathlib import Path
import hashlib,zipfile,json,sys,subprocess as sp,os
os.chdir(Path(__file__).resolve().parents[1])
out=Path(sys.argv[1])
assert not out.exists() and out.name.startswith('SK-19-v') and out.suffix=='.zip'
assert json.loads(sp.check_output([sys.executable,'source/audit.py']))==json.loads(Path('qa/audit.json').read_bytes())
items={}
for pat in ['source/*.py','source/SK-19.blend','exports/SHP-*.glb','maps/*.jpg','qa/*.json','README.md']:
    found=list(Path().glob(pat));assert found,pat
    for f in found:items[str(f)]=f.read_bytes()
for stamp in ["MastFull","MastPerspective","MastFront","MastSide","MastRear","MastWire","MastMaterials","SailPerspective","SailFront","SailSide","SailRear","SailWire","SailMaterials","Reef1","Reef31","Reef61","Eye","BridgeScale","Route","RigScale","Bellwake1","Bellwake61"]:
    p=Path('previews',stamp+'.png')
    assert p.stat().st_size>1000,stamp
    if stamp in ['Eye','BridgeScale','RigScale','Bellwake1','Bellwake61']:assert p.stat().st_mtime>Path('source/studio.py').stat().st_mtime,stamp
    data=sp.check_output(['convert',str(p),'-quality','95','webp:-'])
    assert data[:4]==b'RIFF'
    items['previews/'+stamp+'.webp']=data
assert sum(s.endswith('.glb') for s in items)==10
digest=lambda b:hashlib.sha256(b).hexdigest()
retarget=json.loads(items['qa/retarget.json'])
assert len(retarget)==3 and all(len(m['blocked_frames'])==0 and m['poses']==61 and m['lowest_projected_area_fraction']>0 for m in retarget.values())
manifest={k:digest(v) for k,v in sorted(items.items())}
items['FILE_HASHES.json']=json.dumps(manifest,indent=2).encode()
with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
    for k,z in sorted(items.items()):archive.writestr(k,z)
with zipfile.ZipFile(out) as archive:
    assert archive.testzip() is None
    assert set(archive.namelist())==set(items)
    for f,h in manifest.items():assert digest(archive.read(f))==h
print(len(manifest),'hashes and archive CRC verified',out,digest(out.read_bytes()))

