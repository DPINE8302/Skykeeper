"""Build a dimensioned plan from the exact SK-01 vertex sets and validated route points."""
import os,sys,math,struct,json,hashlib
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
qa=json.loads(Path('qa/fit.json').read_text())
p=Path(sys.argv[1])/'SK-01_LOD0.glb'
d=p.read_bytes();assert hashlib.sha256(d).hexdigest()==qa['dependencies'][p.name]
n=struct.unpack_from('<I',d,12)[0];j=json.loads(d[20:20+n]);buf=d[28+n:]
def hull(points):
    def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    def half(pts):
        out=[]
        for p in pts:
            while len(out)>1 and cross(out[-2],out[-1],p)<=0:out.pop()
            out.append(p)
        return out[:-1]
    pts=sorted(set(points));return half(pts)+half(pts[::-1])
def project(stem):
    mesh=next(m for m in j['meshes'] if m['name'].startswith(stem))
    out=[]
    for group in mesh['primitives']:
        acc=j['accessors'][group['attributes']['POSITION']];bb=j['bufferViews'][acc['bufferView']]
        for i in range(acc['count']):
            x,y,z=struct.unpack_from('<fff',buf,acc.get('byteOffset',0)+bb.get('byteOffset',0)+i*bb.get('byteStride',12))
            if stem!='SHP-02' or (.8<y<1.8):out.append((x,z))
    return hull(out)
bufsvg=['<svg xmlns="http://www.w3.org/2000/svg" width="1760" height="1020">','<rect width="1760" height="1020" fill="#102739"/>']
def label(x,y,s,size=24,color='#e9f0ee',weight='normal'):
    bufsvg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" font-family="DejaVu Sans">{s}</text>')
def pos(x,z):return 880+136*z,495+136*x
def path(coords,fill,stroke,width,dash=''):
    p=' '.join('{:.2f},{:.2f}'.format(*pos(x,z)) for x,z in coords)
    bufsvg.append(f'<polyline points="{p}" stroke="{stroke}" fill="{fill}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" {dash}/>')
def dot(x,z,r,c):
    a,b=pos(x,z);bufsvg.append(f'<circle cx="{a}" cy="{b}" r="{r*136}" fill="{c}"/>')
label(66,62,'SKYKEEPER    /    BELLWAKE    /    FINN    /    SK-19',22,'#77d9c7','bold')
label(66,130,'One mast socket. Two clear crew routes.',48,'#ffe6a8','bold')
label(66,171,'Exact GLB fit • looking down • bow +Z right • helm and mast at their existing sockets • cross-section outlines simplified',22)
for stem,fill,color in [('SHP-01','#1c4552','#4e7580'),('SHP-03','#264a55','#97ad9f'),('SHP-02','#132e3a','#7a9ca1')]:
    ring=project(stem);path(ring+[ring[0]],fill,color,3)
for x in range(-2,3):
    path([(x,-5.53),(x,5.53)],'none','#a1d1dc',1,'stroke-dasharray="2 12" opacity=".53"')
for z in range(-5,6):
    path([(-2,z),(2,z)],'none','#a1d1dc',1,'stroke-dasharray="2 12" opacity=".53"')
    P,Q=pos(2.19,z);label(P-10,Q,str(z),19,'#a9c2c7')
for key,color in [('existing','#62ddbf'),('foredeck','#ffaf56')]:
    path(qa['proxy'][key],'none',color,81.6,'opacity=".105"')
    path(qa['proxy'][key],'none',color,6)
    for pt in qa['proxy'][key]:dot(*pt,.036,color)
path([(-.04,1.74),(.86,1.74)],'none','#c9975e',27)
dot(0,2.61,.14,'#e9a244');dot(0,2.61,.095,'#35291e')
dot(.41,1.324,.060,'#fff6ce')
path([(.41,1.324),(.41,5.50)],'none','#fff6ce',3,'stroke-dasharray="10 10"')
label(688,451,'CABIN',20,'#8fabb8','bold');label(1069,335,'HELM',19,'#f3d199','bold')
path([(-1.09,1.67),(-.19,1.73)],'none','#eedba8',2)
label(1213,335,'MAST',19,'#f3d199','bold');path([(-1.09,2.65),(-.18,2.61)],'none','#eedba8',2)
label(102,845,'841   existing path + entry',28,'#62ddbf','bold')
label(667,845,'307   foredeck loop',28,'#ffaf56','bold')
label(1211,845,'Helm sightline',28,'#fff6ce','bold')
label(102,897,'Per set: 0.60 × 1.80 m capsule proxy • 61 axis points per position • 3 visual LODs + separate collision • off-engine',22)
label(102,943,'39 mm smallest visual margin, 40 mm collision.   |   Forward bearing clear. The mast crosses the −22° to −14° sight sector.',22,'#bbd2dc')
bufsvg.append('</svg>')
Path('previews/Route.svg').write_text(''.join(bufsvg))

