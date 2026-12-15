"""Print direct triangular cross section at x=1.20 through an installed closed set. PIL / NumPy."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from verify import read
import numpy as np,json
P=Path(__file__).resolve().parents[1]
parts=[]
def cut(id,delta):
    j,at=read(P/'Models'/(id+'_LOD0.glb'))
    def visit(i,d):
        n=j['nodes'][i]
        assert 'rotation' not in n and 'matrix' not in n
        D=d+np.array(n.get('translation',[0.,0.,0.]))
        if 'mesh' in n:
            for p in j['meshes'][n['mesh']]['primitives']:
                v=at(p['attributes']['POSITION'])+D
                tri=v[at(p['indices']).reshape(-1,3)]
                tri=tri[(tri[:,:,0].min(1)<=1.20)&(tri[:,:,0].max(1)>=1.20)]
                for t in tri:
                    hit=[]
                    for a,b in zip(t,t[[1,2,0]]):
                        if (a[0]<1.20)!=(b[0]<1.20):
                            pt=a+((1.20-a[0])/(b[0]-a[0]))*(b-a)
                            hit.append(pt[1:].tolist())
                    if len(hit)==2:parts.append((n['name'],hit))
        for k in n.get('children',[]):visit(k,D)
    for i in j['scenes'][0]['nodes']:visit(i,np.array(delta))
cut('WAL-03',[0.,0.,0.])
cut('WIN-01',[1.5,.85,0.])
sill=[pt for n,seg in parts if n.startswith('Reveal_') for pt in seg if .72<pt[0]<.851]
pane=[pt for n,seg in parts if n.startswith('Pane_') for pt in seg]
stone=min(v[1] for v in sill);glass=min(v[1] for v in pane);h=max(v[0] for v in sill)
assert abs(stone+.15)<1e-5 and abs(glass+.03)<1e-5 and abs(h-.85)<1e-5
im=Image.new('RGB',(1250,938),'#172533');d=ImageDraw.Draw(im)
def X(z):return round(625+2700*z)
def Y(y):return round(792-2700*(y-.789))
def txt(x,y,t,s=30,c='#f0ead9',anchor='lt'):d.text((x,y),t,fill=c,font=ImageFont.truetype('DejaVuSans.ttf',s),anchor=anchor)
def seg(a,b,c='#718396',w=2):d.line((a,b),fill=c,width=w)
for y in [.80,.85,.90,.95,1.,1.05]:
    seg((152,Y(y)),(1170,Y(y)),'#2b4256')
    txt(130,Y(y),'%.2f'%y,24,'#a4b9c6','rm')
for i in range(-3,4):
    xx=X(.05*i)
    seg((xx,110),(xx,835),'#2b4256')
for name,points in parts:
    a,b=[(X(v[1]),Y(v[0])) for v in points]
    c=('#58e5da' if 'Pane_' in name else '#efae41' if 'Muntins' in name else '#2aa7ae' if 'Shutter' in name else '#e2caa1')
    if name.startswith(('Courses','Bedding')):continue
    seg(a,b,c,5 if 'Pane_' in name else 4)
d.rectangle((0,0,1250,108),fill='#172533')
d.rectangle((0,840,1250,938),fill='#172533')
txt(54,36,'SECTION   /   X 1.200 m     ·     CLOSED',36)
txt(1178,42,'Y up   ·   metres',26,'#b1c8d7','rt')
for v in [stone,glass]:
    seg((X(v),318),(X(v),399),'#ffdb8c',3)
    seg((X(v)-8,367),(X(v)+8,347),'#ffdb8c',4)
seg((X(stone),357),(X(glass),357),'#ffdb8c',3)
txt(X((stone+glass)/2),317,'120 mm',33,'#ffdb8c','mb')
txt(581,170,'MAT-09   /   4 mm pane',30,'#58e5da')
txt(581,218,'Z −0.030 m',28,'#c5dbe8')
txt(646,412,'Bronze rail',27,'#efae41')
seg((X(-.053),Y(.889)),(622,427),'#efae41')
txt(806,674,'Sill   +0.850 m',28,'#e2caa1')
txt(72,874,'EXTERIOR   /   Z −0.150',26,'#ffdb8c')
txt(1150,874,'INTERIOR   /   Z +0.150',26,'#b1c8d7','rt')
im.save(P/'Evidence'/'Section.png')
(P/'Tests'/'section.json').write_text(json.dumps({'method':'intersection of exported triangles and x=1.200 m in bay space','segments':len(parts),'sill_y':round(h,6),'outer_z':round(stone,6),'glass_z':round(glass,6),'reveal':round(glass-stone,6)},indent=2))
print('section',len(parts),stone,glass,h)
