"""Rig plan from measured box traces in the original wall coordinate frame."""
import json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1];T=P/'Tests';E=P/'Evidence'
ink='#132333';card='#20354a';cream='#f9ebcf';pale='#bcd0d7';gold='#edb460';ice='#6bc5db';hold='#84dfbe';red='#fc9276'
im=Image.new('RGB',(1544,1050),ink);d=ImageDraw.Draw(im,'RGBA')
def txt(x,y,text,size=20,col=cream,b=False,anc='la'):
    f=ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',size)
    d.text((x,y),text,font=f,fill=col,anchor=anc)
txt(45,30,'BELLWAKE      /      ARCHITECTURE LAB      /     07    ·    SK-38',20,gold,True)
txt(43,68,'Clear the opening before crossing',42,cream,True)
txt(1498,88,'PLAN     /     METRES     /     + X →    + Z ↑',18,pale,True,'ra')
q=json.loads((T/'sweep.json').read_text())['records']
for i,r in enumerate([q[0],q[3]]):
    twin=not i;data=r['mechanism'];l=36+750*i
    d.rounded_rectangle((l,157,l+720,870),12,fill=card)
    txt(l+28,180,r['id']+'     /     '+('Facing leaves' if twin else 'Parking track'),28,cream,True)
    txt(l+28,229,'100° each   ·   staggered by two frames' if twin else '1.532 m to the right   ·   3.901 wheel turns',19,gold)
    u=176 if twin else 152
    x0=l+359-u*(1.5 if twin else 1.99);y0=597
    def xy(x,z):return x0+x*u,y0-z*u
    def box(x,z,b,w,c,stroke=None):
        d.rectangle((*xy(x,w),*xy(b,z)),fill=c,outline=stroke,width=2)
    def circle(x,z,r,c,fc=None):
        a,b=xy(x,z);h=r*u;d.ellipse((a-h,b-h,a+h,b+h),fill=fc,outline=c,width=2)
    box(0,-.15,.75,.15,'#a8b0af');box(2.25,-.15,3,.15,'#a8b0af')
    if not twin:box(3.018,-.15,4.146,.15,'#8199a3')
    box(1.15,-.81,1.85,1.67,(97,226,195,40))
    a,b=xy(1.50,-.73);c,e=xy(1.5,1.56)
    d.line((a,b,c,e),fill=hold,width=3)
    d.polygon([(c,e),(c-7,e+12),(c+7,e+12)],fill=hold)
    if twin:
        for sign,x in [(1,.667),(-1,2.333)]:
            def polygon(t):
                a=math.radians(t);s=math.sin(a);c=math.cos(a)
                return [xy(x+sign*(r*c-z*s),.248+r*s+z*c) for r,z in [(.087,-.092),(.827,-.092),(.827,.028),(.087,.028)]]
            for t in range(0,100,3):d.polygon(polygon(t),fill=(231,173,93,28))
            d.polygon(polygon(0),outline=gold,width=3);d.polygon(polygon(100),fill=ice)
            circle(x,.248,.023,cream,ink)
            a,b=xy(x,1.195);txt(a,b,'100°',18,ice,True,'mm')
    else:
        box(.754,.156,2.246,.276,None,gold)
        box(2.286,.156,3.778,.276,ice)
        d.line((*xy(.688,.57),*xy(3.852,.57)),fill=pale,width=2)
        for x in (.688,3.852):d.line((*xy(x,.524),*xy(x,.615)),fill=pale,width=3)
        a,b=xy(3.355,.792);txt(a,b,'+ .852 m',17,gold,True,'mm')
        x,y=xy(2.414,.166);d.line((x,y,x+97,y+114),fill=red,width=2);circle(2.414,.166,.026,red,red)
        txt(x+100,y+119,'blind from yard',16,red,True,'ma')
        a,b=xy(.214,1.88);txt(a,b,'WAL-01   /   solid extension required',17,pale)
    for m in data['hold_clear']:
        x,z=m['xz'];circle(x,z,.35,hold)
        a,b=xy(x,z);d.rectangle((a-23,b-11,a+23,b+11),fill=card);txt(a,b,'WAIT',13,hold,True,'mm')
    txt(l+32,753,'X   .750 – 2.250      /      clear width 1.500',18,cream,True)
    txt(l+32,790,'Closest paired proxies: 1.80 mm' if twin else 'Trailing face beyond jamb: 35 mm minimum',19,pale)
    txt(l+32,822,'Hold at Z 1.54 indoors during motion.' if twin else 'Use the inside pull after walking through.',19,pale)
txt(43,899,'CLOSED',17,gold,True);txt(180,899,'OPEN',17,ice,True);txt(301,899,'0.70 m BODY',17,hold,True)
txt(564,896,'161 stations each way per LOD     /     0.40 m minimum side clearance',20,cream,True)
txt(43,955,'WAL-02 / SOCKET_Hinge fixed at (.667, 0, .248).   Shoulder endpoints are reach checks, not an IK or motor test.',21,pale)
txt(43,996,'THEO    ·    ISOLATED TEST ONLY    /    TRACK ANNOTATION OFFSET FOR LEGIBILITY    /    NO BUILDING OR WORLD CHANGE',16,gold,True)
im.save(E/'Measured.png')
