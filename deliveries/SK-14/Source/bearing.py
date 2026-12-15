"""Technical cut from final GLB triangles, roof and reference wall tops. No structural claims."""
from pathlib import Path
from verify import read
import numpy as np
import math,sys,json,hashlib
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
test=json.loads((P/'Tests'/'closure.json').read_text())
plan=json.loads((P/'Tests'/'placements.json').read_text())
X=1.37;segments=[]
def trace(q):
    tag=q['part'];im=tag.startswith('WAL')
    if tag not in ('ROF-01','ROF-02','WAL-01','WAL-02'):return
    f=(Path(sys.argv[1]) if im else P/'Models')/(tag+'_LOD0.glb')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==plan['sources'][f.name]
    j,attr=read(f)
    def visit(i,at):
        n=j['nodes'][i];d=at+np.array(n.get('translation',[0,0,0]))
        if 'mesh' in n:
            for part in j['meshes'][n['mesh']]['primitives']:
                v=attr(part['attributes']['POSITION'])+d
                if q['yaw_Y']==180:v*=np.array([-1,1,-1])
                else:assert q['yaw_Y']==0
                v+=np.asarray(q['origin'])
                triangles=v[attr(part['indices']).reshape(-1,3)]
                for t in triangles[(triangles[:,:,0].min(1)<X)&(triangles[:,:,0].max(1)>=X)]:
                    hits=[]
                    for a,b in zip(t,t[[1,2,0]]):
                        if (a[0]<X)!=(b[0]<X):hits.append((a+(X-a[0])/(b[0]-a[0])*(b-a))[1:].tolist())
                    if len(hits)==2 and min(p[0] for p in hits)>3.12:segments.append((tag,n['name'],hits))
        for k in n.get('children',[]):visit(k,d)
    for i in j['scenes'][0]['nodes']:visit(i,np.array([0.,0.,0.]))
for q in plan['placements']:trace(q)
ink='#132335';sand='#eee3cc';gold='#fac769';teal='#79d9cb'
W=1650;H=980
im=Image.new('RGB',(W,H),ink);d=ImageDraw.Draw(im)
def pt(y,z):return (round(165+220*z),round(564-(y-3.6)*220))
def txt(x,y,t,s=30,c=sand,anchor='lt',b=False):d.text((x,y),t,fill=c,font=ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',s),anchor=anchor)
def line(a,b,c='#304863',w=2):d.line([a,b],fill=c,width=w)
for a in np.arange(3.2,5.56,.3):
    y=pt(a,0)[1]
    line((115,y),(1535,y),'#20374a')
for x in range(7):
    line(pt(3.15,x),pt(5.5,x),'#20374a')
    txt(pt(3.12,x)[0],696,str(x)+' m',24,'#a4b7c7','mm')
for tag,k,pp in segments:
    color=(sand if tag.startswith('WAL') else gold if tag=='ROF-02' else '#d57855' if 'KilnBed' in k else '#ffad74')
    line(pt(*pp[0]),pt(*pp[1]),color,3)
d.rectangle((0,663,W,680),fill=ink)
d.rectangle((0,720,W,H),fill=ink)
txt(78,55,'SK-14    /    Eave to crest',47,sand,'lt',True)
txt(1575,67,'GLB SECTION   ·   X 1.370 m',28,gold,'rt',True)
txt(825,166,'ROF-02    /    5.165 m peak',29,gold,'mm',True)
line((825,190),pt(5.1749,3),gold)
txt(311,288,'ROF-01',35,'#ffad74','mm',True);txt(311,333,'3.00 m run   /   1.35 m rise',26,'#cfdae3','mm')
txt(1280,289,'24.23°',39,'#ffad74','mm',True)
txt(1280,336,'+ 0.15 m tile envelope',26,'#cfdae3','mm')
txt(825,448,'Continuous landing strip',32,teal,'mm',True)
txt(825,491,'112 mm at each heel',28,sand,'mm')
for i,s in [(0,1),(6,-1)]:
    x0=pt(3.60,i)[0]
    d.ellipse((x0-14,550,x0+14,578),outline=teal,width=4)
    line((x0+s*17,564),(x0+s*140,564),teal,3)
    txt(x0+s*158,564,'3.600 m',26,teal,'lm' if s==1 else 'rm',True)
txt(825,620,'WAL-02                       6 m bearing centres                       WAL-01',29,sand,'mm')
txt(78,766,'Contact path',33,gold,'lt',True)
txt(78,817,'Ridge → field → wall heads. The gable carries the verge over the end wall.',29)
txt(78,877,'The 0.1 mm bed seats on the mortar. Timber supports and the full L-02 span require CORE.',28,'#bed1dd')
im.save(P/'Evidence'/'Bearing.png')
print('section',len(segments),'segments')

