"""Produce private review contact sheets from the measured assets' own renders."""
import json,os,sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
Root=Path('Review')
sys.path.insert(0,str(Path.cwd()/'Source'))
from plates import face,text
cream='#F6F2E6';paper='#e6decb';ink='#263932';grey='#5f7068';gold='#906424';line='#bfb9a8';dk='#132e35'
items=[('TRE-02','Orchard apple','4.00 × 4.00 × 4.00 m'),('FLR2-01','Unfurling fern','0.95 × 0.64 × 0.95 m'),('FLR2-02','Violet & meadow gold','1.00 × 0.60 × 1.00 m')]
def panel(w,h):
    im=Image.new('RGB',(w*2,h*2),cream)
    return im,ImageDraw.Draw(im)
def photo(im,src,x,y,w,h=None,alpha=False):
    h=h or w
    if isinstance(src,str):src=Root/src
    f=Image.open(src)
    if alpha:
        f=f.convert('RGBA')
        bg=Image.new('RGB',f.size,paper);bg.paste(f,mask=f.getchannel('A'));f=bg
    f=f.convert('RGB');f.thumbnail((w*2,h*2),Image.Resampling.LANCZOS)
    if min(f.width,f.height)<2*min(w,h):
        sc=min(w*2/f.width,h*2/f.height);f=f.resize((round(f.width*sc),round(f.height*sc)),Image.Resampling.LANCZOS)
    im.paste(f,(round(x*2+w-f.width*.5),round(y*2+h-f.height*.5)))
def save(im,path,r=.96):
    im.resize((round(im.width*r/2),round(im.height*r/2)),Image.Resampling.LANCZOS).save(Root/(path+'.jpg'),quality=91,subsampling=0)
def header(d,w,title,tag):
    text(d,52,39,'SKYKEEPER    /    APPLE LANE      •      FIELD NOTES    05',gold,15)
    text(d,w-52,39,'FERN    /    '+tag,grey,15,anchor='rt')
    text(d,50,79,title,ink,48,1)
    d.line([(104,321),((w-52)*2,321)],line,width=2)
def mat():
    W=1440;im,d=panel(W,965)
    header(d,W,'Canopy, bark & flower pigment','BASE COLOUR   +   CUTOUT')
    ids=['20_bark','37_wax','37_far','17_canopy','17_spray','17_pinna','17_frond','17_lance','18_silk','18_violet','17_stem']
    for i,j in enumerate(ids):
        x=56+227*(i%6);y=210+(i//6)*300
        src=Path('Maps')/('MAT-'+j+'.png')
        d.rectangle([x*2,y*2,(x+196)*2,(y+196)*2],fill=paper)
        photo(im,src,x,y,196,alpha=True)
        text(d,x,y+218,'MAT-'+j[:2]+'   '+j[3:].upper(),ink,15)
        w,h=Image.open(src).size;text(d,x,y+244,f'{w} × {h} px',grey,14)
    for j,(key,value) in enumerate([('Bark','#67513a'),('Fruit','#b53b26'),('Leaf','#497740'),('Blossom','#a77ab3')]):
        x=56+j*330
        d.rectangle((2*x,1680,2*(x+47),1774),fill=value)
        text(d,x+66,850,key+'    '+value,ink,18)
    text(d,56,913,'sRGB   /   Metallic 0    •    Masks 0.43    •    TEXCOORD_1.x wind weight    •    Rendered chips above, catalogue anchors below',grey,14)
    save(im,'Pigments')
def angles():
    W=1460;im,d=panel(W,1378);header(d,W,'The orchard kit','CAMERA STUDIES')
    for i,s in enumerate(['FRONT','SIDE','REAR','PERSPECTIVE']):
        text(d,52+344*i,193,s,grey,15)
    for j,(k,name,dim) in enumerate(items):
        y=226+j*385
        for i,t in enumerate(['LOD0','side','rear','perspective']):
            photo(im,k+'_'+t+'.png',52+344*i,y,321)
        text(d,52,y+334,k,ink,17)
        text(d,212,y+332,name,ink,20,1)
        text(d,W-62,y+334,dim,grey,16,anchor='rt')
    save(im,'FourViews',1.02)
def hero():
    W=1620;im,d=panel(W,875);header(d,W,'Lantern orchard','FRESH GLB IMPORT    /    BLENDER')
    geom=json.loads(Path('Tests/geometry.json').read_text())
    for j,(k,name,dim) in enumerate(items):
        x=51+j*511
        photo(im,k+'_hero.png',x,188,491)
        text(d,x,703,k,gold,17);text(d,x+490,703,dim,grey,15,anchor='rt')
        text(d,x,741,name,ink,29,1)
        text(d,x,803,'   /   '.join('{:,}'.format(geom[k+'_LOD'+str(i)]['triangles']) for i in range(3))+'  TRI',grey,16)
    save(im,'SK-05_Showcase')
def lod():
    W=1490;im,d=panel(W,1470);header(d,W,'Three viewing distances','CUTOUT SILHOUETTES')
    geom=json.loads(Path('Tests/geometry.json').read_text())
    for i,s in enumerate(['LOD 0     /     NEAR','LOD 1     /     MID','LOD 2     /     FAR']):
        text(d,68+466*i,191,s,grey,16)
    for j,(k,name,dim) in enumerate(items):
        y=218+j*413
        for i in range(3):
            code=k+'_LOD'+str(i)
            x=61+466*i
            photo(im,code+'.png',x,y,366)
            text(d,x,y+373,k,grey,16)
            text(d,x+366,y+373,str(geom[code]['triangles'])+' TRI',ink,16,anchor='rt')
    save(im,'LODs')
if __name__=='__main__':
    for k in sys.argv[1:]:{'angles':angles,'lod':lod,'mat':mat,'hero':hero}[k]()

