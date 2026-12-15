"""Local packaging utility; originals and exported geometry remain intact."""
from PIL import Image,ImageDraw,ImageFont
import json,os,sys,hashlib,zipfile,datetime
from pathlib import Path
P=Path('pack');ev=P/'Evidence';assets=['DOR-02','DOR-03']
def font(n,bold=False):return ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',n)
def compose(name,title,files,cols=3,width=1320,height=368):
    row=(len(files)+cols-1)//cols
    canvas=Image.new('RGB',(width,123+row*(height+62)),(21,32,46));d=ImageDraw.Draw(canvas)
    d.text((34,24),'BELLWAKE     /     ARCHITECTURE      /      SK-38                                     SKYKEEPER     ·     THEO',font=font(17,True),fill=(225,175,96))
    d.text((32,56),title,font=font(32,True),fill=(244,236,217))
    colw=(width-58)//cols
    for j,(file,label) in enumerate(files):
        im=Image.open(ev/(file+'.png')).convert('RGB');x=30+j%cols*colw;y=111+(j//cols)*(height+62)
        d.rectangle((x,y,x+colw-12,y+height),fill=(27,42,60))
        im.thumbnail((colw-12,height),Image.Resampling.LANCZOS)
        canvas.paste(im,(x+(colw-12-im.width)//2,y+(height-im.height)//2))
        d.text((x,y+height+10),label,font=font(16,True),fill=(237,233,222))
    canvas.save(name+'.jpg',quality=84,optimize=True)
compose('Orthos','Front, side, rear   /   hardware included',[(a+'-'+v,a+'   ·   '+v) for a in assets for v in ['Front','Side','Rear']],cols=3,width=1208,height=322)
compose('Geometry','Two mechanisms   /   actual reimported wires',[(a+'-'+v,a+'   ·   '+v) for a in assets for v in ('Perspective','Wireframe')],cols=2,width=1310,height=433)
if 'first' in sys.argv:sys.exit()
compose('Fit','Same opening   /   different reserve',[(k+'-'+v,k+'   ·   '+label) for k in assets for v,label in [('Closed','closed'),('Travel','frame 49'),('Scale','1.83 m reference')]],cols=3,width=1470,height=392)
compose('Materials','Twin pulls, pine grain and bearing details',[('DOR-02-Grip','MAT-03    /    ceramic and brass rings'),('DOR-03-Grip','MAT-07    /    captured roller over pine'),('DOR-02-Bolt','DOR-02    /    clasp links both leaves'),('DOR-03-Bolt','DOR-03    /    bolt returns to the wall')],cols=2,width=1280,height=380)
compose('Motion','Motion readback   /   frames 1, 46, 84 and 124',[(k+'-Frame%03d'%n,k+'   ·   '+lbl) for k in assets for n,lbl in [(1,'latched'),(46,'opening'),(84,'clear'),(124,'return')]],cols=4,width=1560,height=205)
for board in ['Measured','DOR-02-Closed','DOR-03-Travel']:
    with Image.open(ev/(board+'.png')) as im:
        im.thumbnail((1580,1120),Image.Resampling.LANCZOS)
        im.convert('RGB').save(board+'.jpg',quality=86,optimize=True)
if 'boards' in sys.argv:sys.exit()
def sha(data):return hashlib.sha256(data).hexdigest()
records=json.loads((P/'Tests/reimport.json').read_text())['models']
info={'batch':'07','order':'SK-38','version':'v001','owner':'Theo','consumer':'Bellwake architecture lab; slider catalogue only','source':'Atlas 1.2','assets':{}}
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
assert (ev/'Measured.png').exists()
assert len(json.loads((P/'Tests/sweep.json').read_text())['records'])==6
assert json.loads((P/'Tests/film.json').read_text())['probe']['streams'][0]['nb_read_frames']=='336'
assert (ev/'Mechanisms.mp4').stat().st_size>1e6
def keep(f):return f.is_file() and not f.name.endswith(('.pyc','.blend1','-Test.png')) and f.name!='SHA256SUMS.txt' and '__pycache__' not in str(f)
files=sorted(f for f in P.rglob('*') if keep(f))
assert len([f for f in files if f.suffix=='.glb'])==6
assert len([f for f in files if f.suffix=='.blend'])==4
for file in files:
    if file.suffix=='.png':
        with Image.open(file) as bitmap:bitmap.verify()
    if file.suffix=='.json':json.loads(file.read_text())
checks={f.relative_to(P).as_posix():sha(f.read_bytes()) for f in files}
inside=P/'SHA256SUMS.txt'
inside.write_text(''.join('%s  %s\n'%(v,k) for k,v in checks.items()))
archive=Path('SK-38-v001.zip')
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
    for f in [inside]+files:z.write(f,f.relative_to(P))
with zipfile.ZipFile(archive) as z:
    assert all(sha(z.read(k))==v for k,v in checks.items())
print('ARCHIVE',len(checks),'files checked + inventory',sha(archive.read_bytes()),archive.stat().st_size)

