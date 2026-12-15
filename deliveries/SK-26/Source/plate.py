"""Dimensioned drawings from LOD0 cut edges, not hand-drawn silhouettes."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,json
P=Path(__file__).resolve().parents[1]
cuts=json.loads((P/'Tests'/'cut.json').read_text());fit=json.loads((P/'Tests'/'fit.json').read_text())['levels'][0]
z=2
bg=(22,35,48);panel=(29,46,61);ink=(232,238,238);muted=(150,181,197);gold=(240,186,104)
colors={'entry':(152,165,173),'rear':(152,165,173),'run':(197,99,75),'ridge':(195,92,70),'band':(235,200,143),'truss':(184,129,74),'rafter':(68,182,162)}
I=Image.new('RGB',(1560*z,1080*z),bg);draw=ImageDraw.Draw(I)
def label(x,y,v,n=18,col=ink,b=True,anchor="la"):
    draw.text((x*z,y*z),v,font=ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',n*z),fill=col,anchor=anchor)
def profile(key,x,y,w,h,x0,y0,scale,lines):
    tar=Image.new('RGB',(w*z,h*z),panel);D=ImageDraw.Draw(tar)
    def XY(a,b):return ((w*.5+(a-x0)*scale)*z,(h*.5-(b-y0)*scale)*z)
    for p in lines:
        yy=XY(0,p)[1]
        for i in range(0,w,12):D.line([(i*z,yy),((i+6)*z,yy)],fill=(77,105,122),width=2)
    for role,poly in cuts[key]:
        if role not in colors:continue
        a=[XY(*pt) for pt in poly]
        if len(a)>3 and math.dist(a[0],a[-1])<z*.055:
            D.polygon(a,fill=colors[role],outline=bg,width=2)
        else:D.line(a,fill=colors[role],width=2)
    I.paste(tar,(x*z,y*z))
    for p in lines:
        label(x+9,y+XY(0,p)[1]/z-11,'%.3f'%p,15,muted,False,'lm')
label(40,32,'SKYKEEPER    /    THEO     ·     SK-26     /     L-02   +   L-03',20,gold)
label(39,74,'The eave, cut through its bearings',41)
label(1515,80,'Imported LOD0  ·  metres',19,muted,False,'ra')
label(1515,108,'Local section, not a structural design',17,muted,False,'ra')
profile('timber',40,153,1480,427,3.,4.37,187,[3.60,3.835,5.4])
label(63,174,'01   /   Pair at X = 0.75411',20)
label(780,441,'%.3f mm ridge seam'%fit['gaps_mm']['crest_0'],23,ink,True,'ma')
label(780,476,'3.60 m stock   ·   25.05381° pitch   ·   no scale applied',18,muted,False,'ma')
for i,(key,t,x0,y0,scale,lines,l1,l2) in enumerate([
 ('timber','02   /   Birdsmouth',.041,3.741,534,[3.612,3.835],'3.612 m heel bed','Full notch under the rafter.'),
 ('king','03   /   King-post shoe',.074,3.754,525,[3.60,3.823],'12 mm seat rebate','The plate bears above the cap.'),
 ('slot','04   /   Width at Z = 0.0253',.75,3.726,820,[3.612,3.835],'206 mm pocket','200 mm over pegs; 3 mm each side.')]):
    x=40+i*501
    label(x,606,t,19,gold)
    profile(key,x,645,478,270,x0,y0,scale,lines)
    label(x,938,l1,20,ink)
    label(x,970,l2,17,muted,False)
for i,(role,name) in enumerate([('band','Cornice'),('rafter','Rafter'),('truss','Truss'),('entry','Wall'),('run','Tile')]):
    x=41+i*192;draw.rectangle([x*z,1030*z,(x+19)*z,1048*z],fill=colors[role])
    label(x+29,1026,name,17)
label(1519,1026,'09 contact sets   /   03 LODs',17,muted,True,'ra')
I.resize((1560,1080),Image.Resampling.LANCZOS).save(P/'Evidence'/'Measured.png')

