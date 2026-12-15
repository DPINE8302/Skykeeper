"""Private slope and wind board from the actual indexed GLBs and measured placements."""
import os,json,math
from pathlib import Path
from test_geometry import *
from plates import face,text
from boards import panel,save
from PIL import Image,ImageColor,ImageDraw
from bank import ANGLE,EDGE,BREAK
q=json.loads(Path('Tests/banks.json').read_text())
g=json.loads(Path('Tests/geometry.json').read_text())
ivory='#fff8e6';gold='#f6bf60';sage='#A2CEC2';grid='#284951';floor='#25444a';tracer='#3ad5ae';blue='#356382'
im=Image.new('RGB',(3200,1860),'#132d35');d=ImageDraw.Draw(im)
text(d,57,44,'SKYKEEPER    /    C1    •    TEST TRANSECT     11',gold,16)
text(d,1540,44,'FERN    /    GLB GEOMETRY    •    NOT UNITY',sage,16,anchor='rt')
text(d,54,84,'Root contact and wind response',ivory,45,1)
d.line([(110,317),(3090,317)],grid,3)
def line(pts,c,w=1):d.line([(2*x,2*y) for x,y in pts],fill=c,width=2*w)
def dot(x,y,r,c):d.ellipse(((x-r)*2,(y-r)*2,(x+r)*2,(y+r)*2),fill=c)
def rect(a,b,c,e,col):d.rectangle((a*2,b*2,c*2,e*2),fill=col)
def shade(t):
    c=np.array(ImageColor.getrgb(blue));e=np.array(ImageColor.getrgb(tracer))
    return tuple(np.round((1-t)*c+t*e).astype(int))
for j,(key,scale) in enumerate([('FLR2-03',390),('FLR2-04',1150)]):
    x=522+j*58;y=431+j*325
    name=key+'_LOD0';rec=q['models'][name]
    text(d,58,184+325*j,key+'  /  '+('CANE' if not j else 'CUSHION'),gold,18)
    for yy in range(0,5):
        line([(58,y-yy*44),(984,y-yy*44)],grid,1)
    for xx in range(58,990,66):
        line([(xx,y-176),(xx,y+8)],grid,1)
    # Side view of the sloped site: vertical ground normal rotated 18 degrees.
    a=radians(-ANGLE);b=cos(a);c=sin(a)
    def pp(h,v):
        return x+scale*(h*b-v*c),y-scale*(h*c+v*b)
    # Shift centre to keep the entire side silhouette visible within each panel.
    scale=(211,753)[j];x=493;y=426+294*j
    line([pp(-.85 if not j else -.35,0),pp(.85 if not j else .35,0)],gold,2)
    allpts=[];base=[]
    for m,t,v,idx in read(Path('Models/'+name+'.glb')):
        pos=v['POSITION']
        for (u,height,z),w in zip(pos,v['TEXCOORD_1'][:,0]):
            p=pp(z,height)
            if height<1e-5:base.append(p)
            else:allpts.append((float(u),p,w))
    for u,point,w in sorted(allpts):dot(*point,1.20,shade(min(1,float(w)/.52)))
    for point in base:dot(*point,2.2,gold)
    dot(x,y,4.8,ivory)
    text(d,58,228+j*325,str(rec['allPinnedVertices'])+'  REST VERTICES ON PLANE',sage,15)
    text(d,58,258+j*325,'0.00 mm  GROUND SWAY',sage,15)
    text(d,990,206+j*325,'18°',ivory,30,1,anchor='rt')
    text(d,990,253+j*325,'PEAK  %.1f mm'%(1000*rec['peakLateralOffset_m']),sage,16,anchor='rt')
# Plan map based on per-instance bounds in the independent study.
x=1280;y=475;S=37
rect(x-S*6,y-S*7.6,x+S*6,y+S*7.6,'#193944')
for side in [-1,1]:
    rect(min(x+side*S*3,x+side*S),y-S*7.6,max(x+side*S*3,x+side*S),y+S*7.6,'#274b51')
    line([(x+side*S*3,y-S*7.6),(x+side*S*3,y+S*7.6)],gold,1)
    line([(x+side*S,y-S*7.6),(x+side*S,y+S*7.6)],ivory,1)
for item in q['placements']:
    u,v,h=item['originXYZ'];m=item['model'];w=2 if m.startswith('FLR2-03') else .6
    dx=.45 if w==2 else .19;dy=.45*w
    a=x+u*S;b=y-v*S
    d.rounded_rectangle(((a-dx*S)*2,(b-dy*S)*2,(a+dx*S)*2,(b+dy*S)*2),radius=10,fill='#487f67' if w==2 else '#bbca64')
    dot(a,b,1.65,ivory)
for nm,(x0,x1,y0,y1) in q['reservationsXY'].items():
    if nm=='route':continue
    rect(x+S*x0,y-S*y1,x+S*x1,y-S*y0,'#957044')
text(d,1280,355,'2 m',ivory,15,0,'mt')
text(d,1280,428,'PATH',ivory,15,0,'mt')
text(d,1280,782,'60 placements  /  origins + guides',sage,15,0,'mt')
line([(55,820),(1545,820)],grid,2)
text(d,57,847,'GROUND',gold,15);text(d,180,847,'LOW',sage,15)
for t in range(80):rect(239+t*2,845,242+t*2,862,shade(t/79))
text(d,415,847,'HIGH    /    UV1.x     ·     24 OFFLINE PHASES',sage,15)
text(d,1538,845,'WIND-PADDED EDGE GAP   %.3f m'%q['minimumWindPaddedGap_m']['route'],ivory,17,0,'rt')
text(d,57,885,'Vertex projections at LOD0. Gold rectangles reserve the door and ladder. Authoring XY guides only; no final placement.',sage,15)
save(im,'GroundWind',.98)
