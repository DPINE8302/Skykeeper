"""Set the three rendered reviews side by side, without cropping or color grading."""
from pathlib import Path
import os,json,subprocess as sp
os.chdir(Path(__file__).resolve().parents[1])
report=json.loads(Path('qa/report.json').read_text())
art=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1776" height="1326" viewBox="0 0 1776 1326">','<rect width="1776" height="1326" fill="#0e202b"/>']
def txt(x,y,v,size=20,c='#edf4ef',bold='normal'):
    art.append(f'<text x="{x}" y="{y}" fill="{c}" font-family="DejaVu Sans" font-size="{size}" font-weight="{bold}">{v}</text>')
def pic(x,y,w,h,name):
    art.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" xlink:href="{name}.png"/>')
def line(x,y,w):art.append(f'<path d="M{x} {y}h{w}" stroke="#486171"/>')
txt(55,53,'SKYKEEPER   /   BELLWAKE    •    B5',19,'#74c1b5','bold')
txt(54,112,'Cutter cabin   /   One roof, three finishes',42,'#f3deb3','bold')
txt(1408,61,'SHP-02    /    SK-37',23,'#abd1cf','bold')
txt(1408,99,'Material proposal only',20,'#ccdbdb')
line(55,145,1664)
for i,(key,name,descriptor,second,note) in enumerate([
    ('Cobalt','Current cobalt','Flat lapis field','Bright runners','Unmodified v001'),
    ('Smoke','Smoked slate','Cool gray glazing','Aged bronze rim','Broad reveal'),
    ('Glass','Muted sea-glass','Green-gray glazing','Aged bronze rim','Narrow reveal')]):
    x=55+563*i
    tint=['#a6bfd5','#bcc4bc','#85c7b1'][i]
    txt(x,196,'ABC'[i]+'    /    '+name,29,tint,'bold')
    pic(x,222,240,211,key+'Whole')
    txt(x+258,263,'48 mm  /  240 px',17,'#8cb7c2','bold')
    txt(x+258,313,descriptor,21)
    txt(x+258,345,second,21)
    txt(x+258,394,note,19,tint)
    txt(x,488,'CROWN    /    42 mm',17,'#8cb7c2','bold')
    pic(x,508,538,378,key+'Crown')
    txt(x,930,'SHADED DECK    /    22 mm',17,'#8cb7c2','bold')
    pic(x,950,538,324,key+'Deck')
line(55,1289,1664)
txt(55,1313,'Same geometry, stage, lens and exposure across each row. Opaque surface. No new asset, physical recess or change to the original.',17,'#b4cbd2')
art.append('</svg>')
Path('previews/Review.svg').write_text(''.join(art))
sp.run(['inkscape','--export-filename=previews/Review.png','previews/Review.svg'],check=True)
sp.run(['convert','previews/Review.png','-quality','85','previews/Review.webp'],check=True)

