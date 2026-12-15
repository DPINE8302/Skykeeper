"""Samples of the actual tile maps with a separately lit crop of the rail."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
P=Path(__file__).resolve().parents[1];T=P/'Tests';E=P/'Evidence';M=P/'Maps'
a=json.loads((T/'Atlas.json').read_text())
im=Image.new('RGB',(1350,802),'#172432');d=ImageDraw.Draw(im)
def text(x,y,s,size=17,c='#f0ead9',b=False):
    d.text((x,y),s,font=ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',size),fill=c)
text(42,28,'SKYKEEPER     /     ARCHITECTURE     06      ·      THEO',18,'#eabc6b',True)
text(42,68,'At the turn',37,b=True)
text(44,124,'Cycles LOD 0   /   tangent normals, base colour × Patina vertex tint.',17,'#bfcedb')
rail=Image.open(E/'Rail.png').convert('RGB')
rail.thumbnail((732,570),Image.Resampling.LANCZOS);im.paste(rail,(43,174))
text(45,742,'STR-11    ·    turned balusters, lapis inserts and low acorn finials',18,b=True)
text(840,71,'BASE COLOUR',17,'#eabc6b',True);text(996,71,'NORMAL',17,'#eabc6b',True);text(1153,71,'SURFACE',17,'#eabc6b',True)
for i,m in enumerate(a['materials']):
    y=122+i*226
    text(840,y,m['id']+'   /   '+m['name'],19,b=True)
    for j,type in enumerate(['BaseColor','Normal']):
        tx=Image.open(M/(m['id']+'_'+type+'.png')).convert('RGB')
        im.paste(tx.resize((139,139),Image.Resampling.LANCZOS),(840+j*156,y+39))
    for k,s in enumerate([str(tx.width)+' px',str(m['tile'])+' m tile','metal  '+str(m['metal']),'smooth  '+str(m['smooth'])]):text(1154,y+40+33*k,s,18,'#d0dce8')
im.save(E/'Materials.png')
