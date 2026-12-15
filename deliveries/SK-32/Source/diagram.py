from pathlib import Path
import json,math
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1];T=P/'Tests';E=P/'Evidence'
q=json.loads((T/'motion.json').read_text())['levels'][0]
t=json.loads((T/'trace.json').read_text());n=q['navigation']
ink='#172432';pale='#f5efdf';cool='#abcbdb';gold='#efbb6e';accent='#165068';green='#217965'
font=lambda n,b=False:ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
canvas=Image.new('RGB',(1580,1120),ink);d=ImageDraw.Draw(canvas,'RGBA')
def text(x,y,msg,size,color=pale,b=False,anchor='la'):
    d.text((x,y),msg,fill=color,font=font(size,b),anchor=anchor)
text(40,27,'SKYKEEPER      /      SHARED ARCHITECTURE       +       06      /      SK-32',20,gold,True)
text(38,62,'A return at the half landing',45,pale,True)
text(1534,85,'THEO     ·     ISOLATED FIT / 01',19,cool,True,'ra')
# Plan PNG is 140 px per m, centered about X=3 m, Z=2.1 m, +Z downward.
im=Image.open(E/'Plan.png').convert('RGB').crop((63,9,1001,915))
canvas.paste(im,(36,140))
def pt(x,z):return (36+532-63+(x-3)*140,140+462-9+(z-2.1)*140)
path=[pt(x,z) for x,z,u,v in t['xz_dir'][:540]]
matte=Image.new('L',canvas.size,0)
f=ImageDraw.Draw(matte)
for a,b in path:f.ellipse((a-49,b-49,a+49,b+49),fill=78)
canvas.paste(Image.new('RGB',canvas.size,accent),mask=matte)
d=ImageDraw.Draw(canvas,'RGBA')
d.line(path,fill=accent,width=7,joint='curve')
for idx in (72,135,271,410,490):
    a,b=path[idx];dx,dz=t['xz_dir'][idx][2:]
    d.polygon([(a+16*dx,b+16*dz),(a-13*dx+10*dz,b-13*dz-10*dx),(a-13*dx-10*dz,b-13*dz+10*dx)],fill=gold,outline=ink,width=2)
def label(x,y,s,fc=ink,tc=pale):
    a,b=pt(x,y);w=font(17,True).getlength(s)/2+12
    d.rounded_rectangle((a-w,b-16,a+w,b+16),6,fill=fc)
    text(a,b,s,17,tc,True,'mm')
for i,row in enumerate(q['treads']):
    x,z=row['centre_xz'];a,b=pt(.18 if i<12 else 5.82,z);text(a,b,'%02d'%(i+1),17,ink,True,'mm')
    if i in [0,5,11,12,17,23]:label(2.46 if i<12 else 3.54,z,'+%.2f'%row['top_m'],accent)
label(1.5,-.80,'ENTRY    /    0.00');label(4.50,-.8,'EXIT    /    +3.60')
label(3,3.71,'STR-04   ·   +1.80')
for x in [1.50,4.50]:label(x,5.02,'STR-11   /   1.00 guard')
label(2.90,-.25,'X →     + Z ↓',ink)
def group(y,h,ls):
    text(1010,y,h,21,gold,True)
    for j,s in enumerate(ls):text(1010,y+40+31*j,s,19,cool if j else pale)
group(147,'01    /    24 RISERS',[
    'STR-01     12 × 150 rise / 275 going, mm',
    'Two runs 3 m wide, the second yawed 180°.',
    'Five rays per step per LOD, all at target.',
    'Paired deck seam: %.3f to %.3f m.'%(q['deck_seam']['min_top_m'],q['deck_seam']['max_top_m'])])
group(346,'02    /    PLAYER ENVELOPE',[
    '1.83 m high   ·   0.70 m diameter   ·   %.3f m plan'%n['one_way_plan_m'],
    'Teal band: two-way route at body width.',
    'Centre-height snapping clips at %d/1,080.'%n['naive_centres_intersecting'],
    'Tangent height + 2 mm: no sampled overlap.',
    'Margin to guard after radius: %.3f m.'%n['min_horizontal_rail_margin_m']])
group(576,'03    /    CAMERA ORBIT',[
    '7,560 chase rays clear   ·   eye at 1.60 m',
    'At low shoulder height, %d/3,240 orbits hit.'%n['orbit_obstructed'],
    'Stop 35 mm before the expanded box:',
    'shortest arm %.3f m, zero residual hits.'%n['shortest_clamped_m']])
a,b=pt(1.5,1.60);c,_=pt(3.85,1.6);m,_=pt(2.805,1.6)
d.line((a,b,c,b),fill='#ba3826',width=7);d.line((a,b,m,b),fill=green,width=8)
for k in [a,m,c]:d.ellipse((k-7,b-7,k+7,b+7),fill=pale,outline=ink,width=2)
label(2.76,1.18,'orbit: retract at X 2.805')
group(775,'04    /    OFFLINE ONLY',[
    'Two virtual pads at Z < 0. No ceiling above.',
    'Open sides need a return rail or enclosure.',
    'No routes below the treads authorised.',
    'CORE: test motor, step, camera and guards.'])
d.line((1010,977,1538,977),fill=gold,width=2)
for i in range(3):text(1010+i*140,995,str(i)+' m',16,cool,True)
for i in range(4):d.rectangle((1010+70*i,1023,1080+70*i,1031),fill=gold if i%2==0 else cool)
text(39,1068,'Plan from imported LOD 0 geometry    /    +Y is height    /    teal path sampled at ≤25 mm    /    not a site placement',19,pale)
canvas.save(E/'Measured.png')
