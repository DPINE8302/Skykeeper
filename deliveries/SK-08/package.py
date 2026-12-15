"""Local packaging utility; originals and exported geometry remain intact."""
from PIL import Image,ImageDraw,ImageFont
import json,os,sys,hashlib,zipfile,datetime
from pathlib import Path
P=Path('pack');ev=P/'Evidence';assets=['WAL-03','WIN-01','FLR-01']
def font(n,bold=False):return ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',n)
def compose(name,title,files,cols=3,width=1320,height=368):
    row=(len(files)+cols-1)//cols
    canvas=Image.new('RGB',(width,123+row*(height+62)),(21,32,46));d=ImageDraw.Draw(canvas)
    d.text((34,24),'ORCHARD COTTAGE      /      L-02      /      SK-08                                     SKYKEEPER     ·     THEO',font=font(17,True),fill=(225,175,96))
    d.text((32,56),title,font=font(32,True),fill=(244,236,217))
    colw=(width-58)//cols
    for j,(file,label) in enumerate(files):
        im=Image.open(ev/(file+'.png')).convert('RGB');x=30+j%cols*colw;y=111+(j//cols)*(height+62)
        d.rectangle((x,y,x+colw-12,y+height),fill=(27,42,60))
        im.thumbnail((colw-12,height),Image.Resampling.LANCZOS)
        canvas.paste(im,(x+(colw-12-im.width)//2,y+(height-im.height)//2))
        d.text((x,y+height+10),label,font=font(16,True),fill=(237,233,222))
    canvas.save(name+'.jpg',quality=84,optimize=True)
compose('Orthos','Front, side and rear   /   clean imports',[(a+'-'+v,a+'   ·   '+v) for a in assets for v in ['Front','Side','Rear']],width=1130,height=296)
compose('Geometry','Surface and structure   /   imported triangle wires',[(a+'-'+v,a+'   ·   '+v) for v in ('Perspective','Wireframe') for a in assets],width=1250,height=385)
if 'first' in sys.argv:sys.exit()
compose('Materials','Stone, glazing and brass   /   player scale', [('Glazing','MAT-09   /   lapis crest and leading'),('FLR-01-Top','MAT-01   /   orchard knot'),('Player-183cm','1.83 m scale   /   SK-02 entry, 100° open'),('Floor-Join','2 × 2 seam   /   zero collision step')],cols=2,width=1190,height=378)
compose('Motion','Shutters   /   paired ±142°   /   120 mm pane recess', [('Shut','Default   /   0°'),('Open','Open   /   ±142°'),('Quarter','Detail   /   pivots at Z −144 mm'),('Section','X = 1.20 m   /   sill to pane section')],cols=2,width=1190,height=418)
if 'boards' in sys.argv:sys.exit()
with Image.open(ev/'Orchard-Fit.png') as im:im.convert('RGB').save('Orchard-Fit.jpg',quality=89,optimize=True)
def sha(data):return hashlib.sha256(data).hexdigest()
records=json.loads((P/'Tests/reimport.json').read_text())['models']
info={'batch':'02','order':'SK-08','version':'v001','owner':'Theo','consumer':'L-02','source':'Atlas 1.2','assets':{}}
for k in assets:
    assert (P/'Source'/(k+'.blend')).exists()
    for v in ('Front','Rear','Side','Perspective','Wireframe'):
        with Image.open(ev/(k+'-'+v+'.png')) as im:im.verify()
    row={'status':'clean GLB reimport in Blender 4.3.2','onedrive':'pending external receipt','nativeUnity':'pending CORE','sourceBlendSHA256':sha((P/'Source'/(k+'.blend')).read_bytes()),'files':{}}
    for i in range(3):
        fn=k+'_LOD%d.glb'%i
        assert records[fn]['sha256']==sha((P/'Models'/fn).read_bytes())
        row['files'][fn]=records[fn]['sha256']
    info['assets'][k]=row
(P/'Tests'/'state.json').write_text(json.dumps(info,indent=2))
assert (ev/'Orchard-Fit.png').exists()
def keep(f):return f.is_file() and not f.name.endswith(('.pyc','.blend1','-Test.png')) and f.name!='SHA256SUMS.txt' and '__pycache__' not in str(f)
files=sorted(f for f in P.rglob('*') if keep(f))
assert len([f for f in files if f.suffix=='.glb'])==9
assert len([f for f in files if f.suffix=='.blend'])==4
for file in files:
    if file.suffix=='.png':
        with Image.open(file) as bitmap:bitmap.verify()
    if file.suffix=='.json':json.loads(file.read_text())
checks={f.relative_to(P).as_posix():sha(f.read_bytes()) for f in files}
inside=P/'SHA256SUMS.txt'
inside.write_text(''.join('%s  %s\n'%(v,k) for k,v in checks.items()))
archive=Path('SK-08-v001.zip')
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
    for f in [inside]+files:z.write(f,f.relative_to(P))
with zipfile.ZipFile(archive) as z:
    assert all(sha(z.read(k))==v for k,v in checks.items())
print('ARCHIVE',len(checks),'files checked + inventory',sha(archive.read_bytes()),archive.stat().st_size)
