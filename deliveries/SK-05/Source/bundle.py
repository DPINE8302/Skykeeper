"""Build an immutable SK-05 archive from the delivery root; refuse overwrites."""
from pathlib import Path
import sys,hashlib,json,io,zipfile,subprocess
from PIL import Image
r=Path(sys.argv[1])
assert not r.exists() and r.name.startswith('SK-05-v') and r.suffix=='.zip'
models=sorted(Path('Models').glob('*.glb'))
assert len(models)==9
geo=json.loads(Path('Tests/geometry.json').read_text())
reopen=json.loads(Path('Tests/reopen.json').read_text())
for p in models:
    g=geo[p.stem];key=p.stem.split('_LOD')[0]
    a=json.loads(Path('Tests/'+key+'_import.json').read_text())['records'][p.stem]
    assert a['triangles']==g['triangles']==reopen[key][p.stem]['triangles']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==g['sha256']
    assert a['minFaceArea']>0 and g['pinnedGroundVertices']>0
    assert all(m['backwardMeanNormals']==0 for m in g['materials'].values())
    assert g.get('ladderAABBHits',0)==0 and g.get('rigidLadderHitsBelow3.25',0)==0
assert len(list(Path('Source').glob('*.blend')))==3
assert all(Path('Review',name+'.jpg').exists() for name in ['SK-05_Showcase','FourViews','LODs','Pigments'])
staged={}
for d,ext in [('Models',['glb']),('Source',['py','blend']),('Tests',['json']),('Maps',['png']),('Review',['jpg','png'])]:
    for e in ext:
        for p in sorted(Path(d).glob('*.'+e)):
            if d=='Review' and e=='png':
                im=Image.open(p);f=io.BytesIO();im.convert('RGB').save(f,format='JPEG',quality=93,optimize=True,subsampling=0)
                staged[str(p.with_suffix('.jpg'))]=f.getvalue()
            else:staged[str(p)]=p.read_bytes()
staged['README.md']=Path('README.md').read_bytes()
staged['SHA256SUMS.txt']=''.join(hashlib.sha256(data).hexdigest()+'  '+key+'\n' for key,data in sorted(staged.items())).encode()
with zipfile.ZipFile(r,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for key,data in sorted(staged.items()):
        z.writestr(key,data)
with zipfile.ZipFile(r) as z:
    assert z.testzip() is None and len(z.infolist())==len(staged)
    for key,data in staged.items():assert z.read(key)==data
print('Verified',len(staged),'members,',r.stat().st_size,'bytes, SHA256',hashlib.sha256(r.read_bytes()).hexdigest())

