"""Create or verify a private delivery receipt for one archive."""
import argparse,hashlib,json,re,zipfile
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('archive',type=Path)
p.add_argument('--check',type=Path)
p.add_argument('--batch',default='01',help='Two-digit batch, e.g. 02')
a=p.parse_args()
f=a.archive
if not re.fullmatch('[0-9]{2}',a.batch) or a.batch=='00':
    p.error('Expected batch 01 through 99')
match=re.fullmatch(r'(SK-[0-9]{2,3})-v([0-9]{3})\.zip',f.name)
if not match: p.error('Expected SK-NN-vNNN.zip')
order,version=match.groups()
if version=='000' or (a.batch=='01' and order not in {f'SK-{i:02}' for i in range(1,7)}) or (a.batch!='01' and int(order[3:])<7):
    p.error('Invalid revision or order outside its batch')
with zipfile.ZipFile(f) as z:
    if z.testzip() or not any(k.lower().endswith('.glb') for k in z.namelist()):
        p.error('Corrupt ZIP or missing GLB')
sha=hashlib.sha256()
with f.open('rb') as stream:
    for block in iter(lambda:stream.read(1048576),b''):sha.update(block)
record=dict(order=order,revision=version,bytes=f.stat().st_size,sha256=sha.hexdigest(),
            relativePath=f'01 - Incoming/Batch-{a.batch}/{order}/{f.name}')
if a.check:
    if record!=json.loads(a.check.read_text()):p.error('Receipt mismatch')
    print('Verified',record['sha256'])
else:print(json.dumps(record,indent=2))

