"""Annotate the measured orthographic view; cut a technical route video with eye-height Cycles stills."""
import math,subprocess,json,sys,bisect
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
P=Path(__file__).resolve().parents[1];E=P/'Evidence'
D=json.loads((P/'Tests/fit.json').read_text())
way=D['waypoints'];dists=[0.]
for a,b in zip(way,way[1:]):dists.append(dists[-1]+math.dist(a,b))
total=dists[-1];assert abs(total-D['levels'][0]['walk_m'])<.001
nav=(16,31,46);snow=(248,241,217);title=(238,182,93);mint=(82,219,193);faint=(153,182,194)
from functools import lru_cache
@lru_cache(None)
def font(n,bold=False):return ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',n)
def mark(draw,x,y,s,n=18,c=snow,b=False,anchor='la'):draw.text((x,y),s,font=font(n,b),fill=c,anchor=anchor)
def pin(draw,u,v,text,col):
    draw.ellipse((u-14,v-14,u+14,v+14),fill=nav,outline=col,width=2)
    mark(draw,u,v,text,15,col,True,'mm')
plan=Image.open(E/'Plan.png').convert('RGB')
assert plan.size==(1278,1080)
# 60 pixels/m. +X to right, +Z down the page. The render is centred on (9,7.5).
def project(pt):return tuple(round(a) for a in (639+60*(pt[0]-9),540+60*(pt[1]-7.5)))
points=[project(q) for q in way];draw=ImageDraw.Draw(plan)
for w,c in [(15,nav),(6,mint)]:draw.line(points,fill=c,width=w,joint='curve')
pin(draw,*project((4.5,0.0)),'A',title)
for j in [3,7,15,17]:pin(draw,*points[j],{3:'B',7:'C',15:'D',17:'E'}[j],title)
for s,x,z in [('GRAFTING BENCH',8.77,1.38),('PANTRY',16.04,5.65),('SLEEPING',14.38,13.73)]:
    u,v=project((x,z));w=font(18,True).getlength(s)/2+13
    draw.rounded_rectangle((u-w,v-18,u+w,v+18),6,fill=nav)
    mark(draw,u,v,s,18,snow,True,'mm')
keys=[('A','Entrance','Measured door anchor'),('B','Grafting bench','Bench and lamp on socket'),('C','Pantry','Pitcher on rack socket'),('D','Linen trunk','Lid open at 104°'),('E','Bedside','Use the side, not the lid gap')]
board=Image.new('RGB',(1728,1080),nav);board.paste(plan,(0,0));d=ImageDraw.Draw(board)
mark(d,1307,48,'SKYKEEPER    /    THEO    /    04',18,title,True)
mark(d,1305,96,'Orchard cottage',38,snow,True)
mark(d,1306,155,'L-02     18 × 15 m     /     dry fit',22,faint)
for i,(t,a,b) in enumerate(keys):
    y=251+106*i
    pin(d,1323,y+13,t,title)
    mark(d,1355,y-6,a,24,snow,True);mark(d,1355,y+30,b,18,faint)
d.line((1309,798,1691,798),fill=faint,width=1)
mark(d,1307,824,'80.26 m   /   out and back',23,mint,True)
mark(d,1307,873,'0.70 × 1.83 × 0.70 m prism',19)
mark(d,1307,906,'60 mm minimum extra margin',19)
mark(d,1307,987,'Blue walls are layout tests only.',17,faint)
mark(d,1307,1016,'Open doors. No Unity run.',17,faint)
board.save(E/'Route.png')
if 'still' in sys.argv:sys.exit()
# Advance along the actual measured line. The four inset frames are fixed photo stations, not gameplay.
stills=[]
for name in ['A-Threshold','B-Bench','C-Pantry','D-Bed']:
    stills.append(Image.open(E/(name+'.png')).convert('RGB').resize((403,262),Image.Resampling.LANCZOS))
f=24;seconds=24
proc=subprocess.Popen(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-f','rawvideo','-vcodec','rawvideo','-s','1280x720','-pix_fmt','rgb24','-r',str(f),'-i','-','-an','-vcodec','libx264','-threads','2','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(E/'Route.mp4')],stdin=subprocess.PIPE)
video=Image.new('RGB',(1280,720),nav);video.paste(plan.resize((852,720),Image.Resampling.LANCZOS),(0,0))
ds=ImageDraw.Draw(video)
mark(ds,875,32,'L-02     /     THEO    ·    SK-20',16,title,True)
mark(ds,873,69,'Orchard cottage',32,snow,True)
mark(ds,875,124,'Measured route   ·   eye-level stills',18,faint)
mark(ds,875,595,'Open doors    /    three rooms',18,faint)
mark(ds,875,630,'Blue partitions are QA fixtures.',16,faint)
mark(ds,875,666,'Trace, not gameplay.',16,faint)
for i in range(f*seconds):
    sofar=total*i/(f*seconds-1)
    k=min(len(dists)-2,bisect.bisect_right(dists,sofar)-1);t=(sofar-dists[k])/(dists[k+1]-dists[k])
    u,v=[round((x*(1-t)+y*t)*2/3) for x,y in zip(points[k],points[k+1])]
    im=video.copy();draw=ImageDraw.Draw(im)
    for r,c in [(16,nav),(12,title),(4,nav)]:
        draw.ellipse((u-r,v-r,u+r,v+r),fill=c)
    j=0 if k<2 or k>=22 else 1 if k<5 else 2 if k<13 or k>=20 else 3
    im.paste(stills[j],(864,167))
    label=['A    /    Threshold','B    /    Grafting bench','C    /    Pantry','D + E    /    Sleeping'][j]
    mark(draw,875,452,label,22,snow,True)
    mark(draw,875,506,'%.2f m    /    %.2f m'%(sofar,total),20,mint,True)
    draw.rectangle((875,556,1255,560),fill=(60,80,90))
    draw.rectangle((875,556,875+380*sofar/total,560),fill=mint)
    proc.stdin.write(im.tobytes())
proc.stdin.close();assert proc.wait()==0
subprocess.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(E/'Route.mp4'),'-f','null','-'],check=True)
print('DECODED',f*seconds,'frames',round(total,3),'m')

