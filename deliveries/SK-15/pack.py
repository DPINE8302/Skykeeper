"""Create a new private candidate without modifying a prior output. Run in an isolated checkout with generated outputs."""
from pathlib import Path
import zipfile,hashlib,json
p=Path(__file__).resolve().parent
zipname=p/'SK-15-v001.zip'
source=['maps.py','meshkit.py','objects.py','bed.py','trunk.py','rack.py','jug.py','atlas.py','atlascheck.py','studio.py','gallery.py','details.py','sweep.py','pantry.py','room.py','route.py','proof.py','vectors.py','validate.py','boards.sh','pack.py','README.md','L-02.json','review/Route.svg']
proof=['FUR-04','FUR-06','HOM-03','KIT-05','Open','Mouth','Sleeping','Pantry','Glaze','Scale','Materials']
files=[p/f for f in source]+[p/f'review/{f}.jpg' for f in proof]+list((p/'review').glob('*.json'))
files+=sorted(q for q in (p/'out').rglob('*') if q.name!='leather.png' and q.suffix in ('.glb','.blend','.png'))
assert sum(f.suffix=='.glb' for f in files)==24
assert sum(f.suffix=='.blend' for f in files)==13
for k in ('FUR-04','FUR-06','HOM-03','KIT-05'):
 for idx,record in enumerate(json.loads((p/f'review/{k}-readback.json').read_text())):
  assert record['meetsEnvelope'] and record['withinBudget'] and not record['collapsedUV'] and not record['degenerate']
  assert hashlib.sha256((p/f'out/{k}_LOD{idx}.glb').read_bytes()).hexdigest()==record['sha256']
for row in json.loads((p/'review/atlas-import.json').read_text()):
 assert row['maxVertexError']<1e-6 and hashlib.sha256((p/'out/atlas'/row['file']).read_bytes()).hexdigest()==row['sha256']
assert len(json.loads((p/'review/proof.json').read_text())['reopened'])==13
assert len(json.loads((p/'review/vectors.json').read_text()))==24
for row in json.loads((p/'review/room.json').read_text())['stats']:assert row['minExtraMargin']>.1
for row in json.loads((p/'review/sweep.json').read_text())['stats']:assert not row['triangleHits']
for row in json.loads((p/'review/pantry.json').read_text())['tests']:assert not row['pitcherHits'] and not row['liftShelfHits'] and not row['stopperHits']
digests={}
with zipfile.ZipFile(zipname,'x',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for f in sorted(files):
  name=str(f.relative_to(p));digests[name]=hashlib.sha256(f.read_bytes()).hexdigest()
  z.write(f,name)
 z.writestr('SHA256SUMS', ''.join(h+'  '+n+'\n' for n,h in digests.items()))
with zipfile.ZipFile(zipname) as z:
 assert not z.testzip()
 for f,h in digests.items():assert hashlib.sha256(z.read(f)).hexdigest()==h
print(zipname,len(digests),'entries plus checksum file',zipname.stat().st_size,hashlib.sha256(zipname.read_bytes()).hexdigest())
