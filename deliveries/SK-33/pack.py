"""Create a new private candidate without modifying a prior output. Run in an isolated checkout with generated outputs."""
from pathlib import Path
import zipfile,hashlib,json
p=Path(__file__).resolve().parent
zipname=p/'SK-33-v001.zip'
source=["maps.py","meshkit.py","objects.py","oven.py","crock.py","atlas.py","atlascheck.py","studio.py","gallery.py","service.py","surface.py","room.py","route.py","vectors.py","validate.py","boards.sh","plan.json","review/Routes.svg","details.py","proof.py","motion.py","README.md","pack.py","review/Operation.webp"]
proof=["HOM-02","KIT-02","Bakery","Seal","Crumb","Scale","Materials","Walk"]
files=[p/f for f in source]+[p/f'review/{f}.jpg' for f in proof]+list((p/'review').glob('*.json'))
tiles=set(json.loads((p/'review/atlas.json').read_text())['region_xywh'])
files+=sorted(q for q in (p/'out').rglob('*') if (q.parent.name!='maps' or q.stem in tiles) and q.suffix in ('.glb','.blend','.png'))
assert sum(f.suffix=='.glb' for f in files)==12
assert sum(f.suffix=='.blend' for f in files)==7
for k in ('HOM-02','KIT-02'):
 for idx,record in enumerate(json.loads((p/f'review/{k}-readback.json').read_text())):
  assert record['meetsEnvelope'] and record['withinBudget'] and not record['collapsedUV'] and not record['degenerate']
  assert hashlib.sha256((p/f'out/{k}_LOD{idx}.glb').read_bytes()).hexdigest()==record['sha256']
for row in json.loads((p/'review/atlas-import.json').read_text()):
 assert row['maxVertexError']<1e-6 and hashlib.sha256((p/'out/atlas'/row['file']).read_bytes()).hexdigest()==row['sha256']
assert len(json.loads((p/'review/proof.json').read_text())['reopened'])==7
assert len(json.loads((p/'review/vectors.json').read_text()))==12
for row in json.loads((p/'review/room.json').read_text())['stats']:
 assert row['pathMargin']>.15 and not row['hits']
for row in json.loads((p/'review/service.json').read_text())['stats']:
 assert not row['jarHits'] and not row['ovenHits'] and not row['breadHits'] and row['minRimWidthM']>.016
for row in json.loads((p/'review/surface.json').read_text()):
 assert not any(row['coincident'].values())
assert json.loads((p/'review/proof.json').read_text())['results']['walkFrames']==1400
assert len(files)==len(set(files))
from PIL import Image
with Image.open(p/'review/Operation.webp') as im:
 assert im.n_frames==json.loads((p/'review/clip.json').read_text())['frameCount']
 for i in range(im.n_frames):im.seek(i);im.load()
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
