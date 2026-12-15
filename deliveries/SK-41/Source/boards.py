"""Produce private review contact sheets from the measured assets' own renders."""
import json,os,sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
Root=Path('Review')
sys.path.insert(0,str(Path.cwd()/'Source'))
from plates import face,text
cream='#F6F2E6';paper='#e6decb';ink='#263932';grey='#5f7068';gold='#906424';line='#bfb9a8';dk='#132e35'
items=[('FLR2-07','Ivy curtain','2 × 3 × 0.35 m'),('FLR2-08','Wisteria','3 × 3 × 1 m')]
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
    text(d,52,39,'SKYKEEPER    /    MOSS TRAIL      •      FIELD NOTES    41',gold,15)
    text(d,w-52,39,'FERN    /    '+tag,grey,15,anchor='rt')
    text(d,50,79,title,ink,48,1)
    d.line([(104,321),((w-52)*2,321)],line,width=2)
def mat():
    W=1440;im,d=panel(W,965)
    header(d,W,'Leaf, flower and wood','BASE COLOUR   +   CUTOUT')
    ids=['17_ivy','17_ivyfar','20_cane','20_pad','17_leaf','18_bells','18_bloom','18_wisfar']
    for i,j in enumerate(ids):
        x=111+326*(i%4);y=210+(i//4)*300
        src=Path('Maps')/('MAT-'+j+'.png')
        d.rectangle([x*2,y*2,(x+196)*2,(y+196)*2],fill=paper)
        photo(im,src,x,y,196,alpha=True)
        text(d,x,y+218,'MAT-'+j[:2]+'   '+j[3:].upper(),ink,15)
        w,h=Image.open(src).size;text(d,x,y+244,f'{w} × {h} px',grey,14)
    for j,(key,value) in enumerate([('Leaf','#497740'),('Bark','#67513a'),('Bloom','#a77ab3')]):
        x=56+j*330
        d.rectangle((2*x,1680,2*(x+47),1774),fill=value)
        text(d,x+66,852,key+'    '+value,ink,18)
    text(d,56,913,'sRGB   /   Metallic 0    •    Masks 0.43    •    TEXCOORD_1.x wind weight    •    Texture chips above, catalogue anchors below',grey,14)
    save(im,'Pigments')
def angles():
    W=1270;im,d=panel(W,949);header(d,W,'A paired survey','FOUR DIRECTIONS')
    for i,s in enumerate(['FRONT','SIDE','REAR','PERSPECTIVE']):
        text(d,53+294*i,194,s,grey,16)
    for j,(k,name,dim) in enumerate(items):
        y=225+j*349
        for i,t in enumerate(['LOD0','side','rear','perspective']):
            photo(im,k+'_'+t+'.png',52+294*i,y,274,274)
        text(d,65,y+292,k,gold,16)
        text(d,205,y+288,name,ink,23,1)
        text(d,W-66,y+292,dim,grey,16,anchor='rt')
    save(im,'FourViews',1.04)
def hero():
    W=1104;im,d=panel(W,875);header(d,W,'The garden wall','FRESH GLB IMPORT    /    BLENDER')
    geom=json.loads(Path('Tests/geometry.json').read_text())
    for j,(k,name,dim) in enumerate(items):
        x=51+j*511
        photo(im,k+'_hero.png',x,188,491)
        text(d,x,703,k,gold,17);text(d,x+490,703,dim,grey,15,anchor='rt')
        text(d,x,741,name,ink,29,1)
        text(d,x,803,'   /   '.join('{:,}'.format(geom[k+'_LOD'+str(i)]['triangles']) for i in range(3))+'  TRI',grey,16)
    save(im,'SK-41_Showcase')
def lod():
    W=1490;im,d=panel(W,1069);header(d,W,'Three viewing distances','CUTOUT SILHOUETTES')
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
def wind():
    from test_geometry import read
    import numpy as np
    W=1470;im,d=panel(W,960);header(d,W,'Pin the stem, free the tips','WIND WEIGHT   /   MOUNT   /   GAP')
    bank=json.loads(Path('Tests/banks.json').read_text())
    ap=json.loads(Path('Tests/contacts.json').read_text())
    for j,(k,name,dim) in enumerate(items):
        key=k+'_LOD0';x=55+j*444
        text(d,x,202,k+'    /    '+name.upper(),gold,15)
        d.rectangle([2*x,468,2*(x+422),1500],fill=dk)
        scale=121;shift=x+(211 if j==0 else 116)
        for i in range(7):
            y=700-i*.5*scale
            d.line((x*2+24,y*2,2*x+811,y*2),fill='#37585a' if i%2 else '#28444e',width=2)
            text(d,x+9,y-18,'{:.1f}'.format(.5*i),line,11)
        for m,img,a,f in read(Path('Models',key+'.glb')):
            for (X,Y,Z),wind in zip(a['POSITION'],a['TEXCOORD_1'][:,0]):
                u=2*(shift+scale*X);v=2*(700-Y*scale)
                shade=tuple(np.round([94+82*wind,141+117*wind,143-72*wind]).astype(int))
                d.ellipse((u-2,v-2,u+2,v+2),fill=shade)
        for X,Y,Z in bank['models'][key]['holdfastsXYZ_glTF']:
            u=2*(shift+scale*X);v=2*(700-Y*scale)
            d.ellipse((u-13,v-13,u+13,v+13),outline='#ffd084',width=4)
        text(d,x,776,'WALL OFFSET  /  '+str(abs(bank['models'][key]['origin'][1]))+' m',grey,15)
        text(d,x,819,'THREE GROUT PADS   •   RIGID',ink,15)
    text(d,970,199,'NEAREST EDGE    /    FULL SWAY',gold,16)
    for i,(key,k) in enumerate([('Approach','route'),('Door','door'),('Window','window'),('Test bed','bed')]):
        n=bank['minimumWindPaddedGap_m'][k]
        text(d,970,262+58*i,key,ink,23,1)
        text(d,W-54,265+58*i,'≥ %.3f m'%(np.floor(n*1e3)/1e3),grey,19,anchor='rt')
    text(d,970,558,'STATIC PROBES   /   THREE BAYS',gold,16)
    for j,(label,val) in enumerate([('Ground',sum(k['baseRays'] for k in ap['contact'].values())),('Mortar',sum(k['padRays'] for k in ap['contact'].values())),('Openings',sum(k['clearRays'] for k in ap['apertures']))]):
        text(d,970,619+j*58,label,ink,23,1)
        text(d,W-54,624+j*58,f'{val:,} rays',grey,19,anchor='rt')
    text(d,55,899,'Lime: moving tips. Teal: rigid support. Gold: rear pads. Sway bound: ±45 mm × weight along the wall. No plant collider.',grey,15)
    save(im,'GroundWind')
def walk():
    W=1660;im,d=panel(W,639);header(d,W,'Sightlines above the path','1.62 M    /    EYE LINE')
    for i,y in enumerate([-7.2,-4.61,-2.7]):
        x=52+525*i;photo(im,'C1_Walk'+str(i+1)+'.png',x,196,505,313)
        text(d,x,537,'STATION  '+str(i+1)+'    /    Y = '+str(y)+' m   /   '+['DOOR','IVY','WISTERIA'][i],grey,17)
    text(d,52,592,'Still views from a 2 m path. Separate swept boxes through a clear 1.50 × 2.40 m opening. Neutral bench, not a live site.',grey,15)
    save(im,'Walk')
if __name__=='__main__':
    for k in sys.argv[1:]:{'angles':angles,'lod':lod,'mat':mat,'hero':hero,'wind':wind,'walk':walk}[k]()

