"""Build an immutable SK-35 archive from the delivery root; refuse overwrites."""
from pathlib import Path
import sys,hashlib,json,io,zipfile,subprocess
from PIL import Image
r=Path(sys.argv[1])
assert not r.exists() and r.name.startswith('SK-35-v') and r.suffix=='.zip'
models=sorted(Path('Models').glob('*.glb'))
assert len(models)==6
geo=json.loads(Path('Tests/geometry.json').read_text())
reopen=json.loads(Path('Tests/reopen.json').read_text())
audit=json.loads(Path('Tests/banks.json').read_text())
assert len(audit['models'])==6 and audit['instances']==12
assert audit['minimumWindPaddedGap_m']['route']>=2
for p in models:
    assert audit['models'][p.stem]['peakGroundMotion_m']==0
    g=geo[p.stem];key=p.stem.split('_LOD')[0]
    a=json.loads(Path('Tests/'+key+'_import.json').read_text())['records'][p.stem]
    assert a['triangles']==g['triangles']==reopen[key][p.stem]['triangles']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==g['sha256']
    assert a['minFaceArea']>0 and g['pinnedGroundVertices']>0
    assert all(m['backwardMeanNormals']==0 for m in g['materials'].values())
    assert g['minSlopeSignedDistance_m']==0 and g['pathMinGapFromEdge_m']>=2
assert len(list(Path('Source').glob('*.blend')))==2
assert all(Path('Review',name+'.jpg').exists() for name in ['SK-35_Showcase','FourViews','LODs','Pigments','GroundWind','Walk'])
assert all(Path('Review',name+'.png').exists() for name in ['C5_Eye','C5_Transect','C5_Margin','C5_Root','C5_Walk1','C5_Walk2','C5_Walk3','C5_Feet','C5_Cones'])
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

