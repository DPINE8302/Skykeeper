"""Create or verify a private delivery receipt for one archive."""
import argparse,hashlib,json,re,zipfile
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('archive',type=Path)
p.add_argument('--check',type=Path)
a=p.parse_args()
f=a.archive
match=re.fullmatch(r'(SK-0[1-6])-v([0-9]{3})\.zip',f.name)
if not match: p.error('Expected SK-01-v001.zip through SK-06-v999.zip')
order,version=match.groups()
with zipfile.ZipFile(f) as z:
    if z.testzip() or not any(k.lower().endswith('.glb') for k in z.namelist()):
        p.error('Corrupt ZIP or missing GLB')
sha=hashlib.sha256()
with f.open('rb') as stream:
    for block in iter(lambda:stream.read(1048576),b''):sha.update(block)
record=dict(order=order,revision=version,bytes=f.stat().st_size,sha256=sha.hexdigest(),
            relativePath=f'01 - Incoming/Batch-01/{order}/{f.name}')
if a.check:
    if record!=json.loads(a.check.read_text()):p.error('Receipt mismatch')
    print('Verified',record['sha256'])
else:print(json.dumps(record,indent=2))
