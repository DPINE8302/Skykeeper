"""Second-copy procedural rebuild; compare exact GLB and pigment bytes."""
import sys,tempfile,subprocess,json,hashlib,shutil
from pathlib import Path
result={}
with tempfile.TemporaryDirectory() as work:
    d=Path(work)
    for k in ['Maps','Models','Source','Tests']:(d/k).mkdir()
    for src in Path('Source').glob('*.py'):shutil.copy(src,d/'Source'/src.name)
    for cmd in [['paint.py'], ['build.py','FLR2-09','FLR2-12'], ['test_geometry.py'], ['bank.py']]:
        subprocess.run([sys.executable,'Source/'+cmd[0],*cmd[1:]],cwd=d,check=True)
    for pat in ['Maps/*.png','Models/*.glb','Tests/geometry.json','Tests/banks.json']:
        original=sorted(Path('.').glob(pat));rebuilt=sorted(p.relative_to(d) for p in d.glob(pat))
        assert original==rebuilt
        for fname in original:
            raw=fname.read_bytes();assert (d/fname).read_bytes()==raw,fname
            result[str(fname)]=hashlib.sha256(raw).hexdigest()
assert len(result)==14
Path('Tests/repeat.json').write_text(json.dumps(result,indent=2))
print('Verified exact independent rebuild:',len(result),'files')
