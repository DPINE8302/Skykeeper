"""Create a new private candidate without modifying a prior output. Run in an isolated checkout with generated outputs."""
from pathlib import Path
import zipfile,hashlib,json
p=Path(__file__).resolve().parent
zipname=p/'SK-27-v001.zip'
source=["maps.py","meshkit.py","objects.py","stove.py","pot.py","atlas.py","atlascheck.py","studio.py","gallery.py","service.py","bearing.py","surface.py","room.py","route.py","vectors.py","validate.py","boards.sh","plans.json","review/Routes.svg","details.py","proof.py","motion.py","README.md","pack.py","review/Operation.webp"]
proof=["HOM-01","KIT-03","Hearth","Lift","Bearing","Scale","Materials","Walk"]
files=[p/f for f in source]+[p/f'review/{f}.jpg' for f in proof]+list((p/'review').glob('*.json'))
tiles=set(json.loads((p/'review/atlas.json').read_text())['region_xywh'])
files+=sorted(q for q in (p/'out').rglob('*') if (q.parent.name!='maps' or q.stem in tiles) and q.suffix in ('.glb','.blend','.png'))
assert sum(f.suffix=='.glb' for f in files)==12
assert sum(f.suffix=='.blend' for f in files)==8
for k in ('HOM-01','KIT-03'):
 for idx,record in enumerate(json.loads((p/f'review/{k}-readback.json').read_text())):
  assert record['meetsEnvelope'] and record['withinBudget'] and not record['collapsedUV'] and not record['degenerate']
  assert hashlib.sha256((p/f'out/{k}_LOD{idx}.glb').read_bytes()).hexdigest()==record['sha256']
for row in json.loads((p/'review/atlas-import.json').read_text()):
 assert row['maxVertexError']<1e-6 and hashlib.sha256((p/'out/atlas'/row['file']).read_bytes()).hexdigest()==row['sha256']
assert len(json.loads((p/'review/proof.json').read_text())['reopened'])==8
assert len(json.loads((p/'review/vectors.json').read_text()))==12
for room in ['L-03','L-04']:
 for row in json.loads((p/'review/room.json').read_text())[room]['stats']:
  assert row['pathMargin']>.15 and not row['stoveIntersections']
for row in json.loads((p/'review/service.json').read_text())['stats']:
 assert not row['lidHits'] and not row['lidFirstHits'] and not row['stoveHits'] and row['maxGapM']<1e-5
for row in json.loads((p/'review/surface.json').read_text()):
 assert not any(row['coincident'].values())
for seq in json.loads((p/'review/proof.json').read_text())['results'].values():
 assert seq['walkFrames']>600
assert len(files)==len(set(files))
from PIL import Image
with Image.open(p/'review/Operation.webp') as im:
 assert im.n_frames==json.loads((p/'review/clip.json').read_text())['frameCount']
 for i in range(im.n_frames):im.seek(i);im.load()
for contact in json.loads((p/'review/bearing.json').read_text())['samples']:assert contact['minimumSampledSupportM']>0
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
