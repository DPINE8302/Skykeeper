"""Local packaging utility; originals and exported geometry remain intact."""
from PIL import Image,ImageDraw,ImageFont
import json,os,sys,hashlib,zipfile,datetime
from pathlib import Path
P=Path('pack');ev=P/'Evidence';assets=['STR-01','STR-04','STR-11']
def font(n,bold=False):return ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',n)
def compose(name,title,files,cols=3,width=1320,height=368):
    row=(len(files)+cols-1)//cols
    canvas=Image.new('RGB',(width,123+row*(height+62)),(21,32,46));d=ImageDraw.Draw(canvas)
    d.text((34,24),'SWITCHBACK      /      SHARED      /      SK-32                                     SKYKEEPER     ·     THEO',font=font(17,True),fill=(225,175,96))
    d.text((32,56),title,font=font(32,True),fill=(244,236,217))
    colw=(width-58)//cols
    for j,(file,label) in enumerate(files):
        im=Image.open(ev/(file+'.png')).convert('RGB');x=30+j%cols*colw;y=111+(j//cols)*(height+62)
        d.rectangle((x,y,x+colw-12,y+height),fill=(27,42,60))
        im.thumbnail((colw-12,height),Image.Resampling.LANCZOS)
        canvas.paste(im,(x+(colw-12-im.width)//2,y+(height-im.height)//2))
        d.text((x,y+height+10),label,font=font(16,True),fill=(237,233,222))
    canvas.save(name+'.jpg',quality=84,optimize=True)
compose('Orthos','Front, side and rear   /   clean imports',[(a+'-'+v,a+'   ·   '+v) for a in assets for v in ['Front','Side','Rear']],width=1110,height=195)
compose('Geometry','Surface and structure   /   imported triangle wires',[(a+'-'+v,a+'   ·   '+v) for v in ('Perspective','Wireframe') for a in assets],cols=3,width=1344,height=302)
if 'first' in sys.argv:sys.exit()
compose('Switchback','A single 3.60 m rise   /   two half landings', [('Bench','LOD 0   /    1.83 m scale reference'),('Reverse','Open edge     ·    no building or side guard'),('First','First rise     /    eye at 1.60 m'),('Rail','Lapis braid, bonded limestone and brass')],cols=2,width=1284,height=425)
compose('Walk','Camera check   /   extracted frames', [('Frame000','01    /    lower pad'),('Frame093','02    /    turn in'),('Frame150','03    /    turn out'),('Frame330','04    /    upper return'),('Frame405','05    /    descending turn'),('Frame568','06    /    lower pad approach')],cols=3,width=1478,height=270)
for board in ['Measured','Rail','Bench','Materials']:
    with Image.open(ev/(board+'.png')) as im:
        im.thumbnail((1580,1120),Image.Resampling.LANCZOS)
        im.convert('RGB').save(board+'.jpg',quality=78 if board=='Measured' else 87,optimize=True)
if 'boards' in sys.argv:sys.exit()
def sha(data):return hashlib.sha256(data).hexdigest()
records=json.loads((P/'Tests/reimport.json').read_text())['models']
info={'batch':'06','order':'SK-32','version':'v001','owner':'Theo','consumer':'Isolated switchback bench','source':'Atlas 1.2','assets':{}}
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
assert len(json.loads((P/'Tests/motion.json').read_text())['levels'])==3
assert json.loads((P/'Tests/film.json').read_text())['probe']['streams'][0]['nb_read_frames']=='584'
assert (ev/'Walk.mp4').stat().st_size>1e6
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
archive=Path('SK-32-v001.zip')
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
    for f in [inside]+files:z.write(f,f.relative_to(P))
with zipfile.ZipFile(archive) as z:
    assert all(sha(z.read(k))==v for k,v in checks.items())
print('ARCHIVE',len(checks),'files checked + inventory',sha(archive.read_bytes()),archive.stat().st_size)

