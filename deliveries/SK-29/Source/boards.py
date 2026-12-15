"""Produce private review contact sheets from the measured assets' own renders."""
import json,os,sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
Root=Path('Review')
sys.path.insert(0,str(Path.cwd()/'Source'))
from plates import face,text
cream='#F6F2E6';paper='#e6decb';ink='#263932';grey='#5f7068';gold='#906424';line='#bfb9a8';dk='#132e35'
items=[('TRE-06','Willow','8.0 × 9.0 × 8.0 m'),('FLR2-05','Reed cluster','1.0 × 1.6 × 1.0 m')]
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
    text(d,52,39,'SKYKEEPER    /    RIVER BANK      •      FIELD NOTES    29',gold,15)
    text(d,w-52,39,'FERN    /    '+tag,grey,15,anchor='rt')
    text(d,50,79,title,ink,48,1)
    d.line([(104,321),((w-52)*2,321)],line,width=2)
def mat():
    W=1440;im,d=panel(W,965)
    header(d,W,'Cattails, willow and bark','BASE COLOUR   +   CUTOUT')
    ids=['17_stem','17_flag','17_seed','17_iris','17_bundle','20_trunk','17_frill','17_drape','17_far']
    for i,j in enumerate(ids):
        x=88+264*(i%5);y=210+(i//5)*300
        src=Path('Maps')/('MAT-'+j+'.png')
        d.rectangle([x*2,y*2,(x+196)*2,(y+196)*2],fill=paper)
        photo(im,src,x,y,196,alpha=True)
        text(d,x,y+218,'MAT-'+j[:2]+'   '+j[3:].upper(),ink,15)
        w,h=Image.open(src).size;text(d,x,y+244,f'{w} × {h} px',grey,14)
    for j,(key,value) in enumerate([('Leaf','#497740'),('Bark','#67513a')]):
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
    W=1104;im,d=panel(W,875);header(d,W,'At the water’s edge','FRESH GLB IMPORT    /    BLENDER')
    geom=json.loads(Path('Tests/geometry.json').read_text())
    for j,(k,name,dim) in enumerate(items):
        x=51+j*511
        photo(im,k+'_hero.png',x,188,491)
        text(d,x,703,k,gold,17);text(d,x+490,703,dim,grey,15,anchor='rt')
        text(d,x,741,name,ink,29,1)
        text(d,x,803,'   /   '.join('{:,}'.format(geom[k+'_LOD'+str(i)]['triangles']) for i in range(3))+'  TRI',grey,16)
    save(im,'SK-29_Showcase')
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
    W=1450;im,d=panel(W,980);header(d,W,'Riverbank clearance','REST   /   FULL SWAY   /   APERTURE')
    bank=json.loads(Path('Tests/banks.json').read_text())
    ap=json.loads(Path('Tests/aperture.json').read_text())
    caps=json.loads(Path('Tests/capsules.json').read_text())
    for j,(k,name,dim) in enumerate(items):
        key=k+'_LOD0';x=55+j*321
        text(d,x,202,k+'    /    '+name.upper(),gold,15)
        d.rectangle([2*x,468,2*(x+299),1710],fill=dk)
        scale=32 if j==0 else 244
        for l in range(10 if j==0 else 9):
            l=l if j==0 else l*.2
            y=688-l*scale
            d.line((x*2+24,y*2,2*x+573,y*2),fill='#28444e',width=2)
            text(d,x+14,y-8,'{:.1f}'.format(l),line,11)
        for m,img,a,f in read(Path('Models',key+'.glb')):
            for (X,Y,Z),wind in zip(a['POSITION'],a['TEXCOORD_1'][:,0]):
                u=2*(x+151+scale*X);v=2*(688-Y*scale)
                shade=tuple(np.round([103+64*wind,130+122*wind,132-66*wind]).astype(int))
                d.ellipse((u-2,v-2,u+2,v+2),fill=shade)
        if j:
            text(d,x,873,'PINNED    /    NO COLLISION',grey,16)
            continue
        c=caps[key]['recipe'];h,r=c['height']*scale,c['radius']*scale
        d.rounded_rectangle((2*(x+151-r),2*(688-h),2*(x+151+r),2*688),radius=2*r,outline='#ffd084',width=4)
        text(d,x,873,'R '+str(c['radius'])+' m   /   H '+str(c['height'])+' m',grey,16)
    text(d,745,199,'DISTANCE TO THE NEAREST EDGE',gold,16)
    for i,(key,n) in enumerate([('Walk',bank['minimumWindPaddedGap_m']['route']),('Ladder pad',bank['minimumWindPaddedGap_m']['ladder']),('Between crowns',bank['minimumWindPaddedCrownGap_m'])]):
        text(d,746,255+52*i,key,ink,23,1)
        text(d,W-52,259+52*i,'≥ %.3f m'%(np.floor(n*1e3)/1e3),grey,19,anchor='rt')
    text(d,745,475,'OPEN RAYS    /    PATH AND EYE LEVEL',gold,16)
    for j in range(4):
        a,b=ap['rows'][2*j:2*j+2]
        y=537+68*j;text(d,746,y,a['label'].title(),ink,20,1)
        for i,t in enumerate([a,b]):
            x=926+i*226;d.rectangle([2*x,2*y,2*(x+114),2*(y+20)],fill=paper)
            d.rectangle([2*x,2*y,2*(x+114*t['clear']/207),2*(y+20)],fill=['#597144','#26665e'][i])
            text(d,x+122,y+1,str(t['clear'])+'/207',grey,13)
    text(d,746,830,'Olive: 5 cm off ground.  Teal: 1.62 m eye.',grey,15)
    text(d,746,867,'All triangles opaque, including spray cutouts.',grey,15)
    text(d,55,937,'Different vertical scales.   Pale green: wind weight.   Gold: trunk recipe.   Authoring metres, not engine output.',grey,15)
    save(im,'GroundWind')
def walk():
    W=1660;im,d=panel(W,639);header(d,W,'Through the test stand','1.62 M    /    EYE LINE')
    for i,y in enumerate([-9.21,-3.11,5.82]):
        x=52+525*i;photo(im,'Bank_Walk'+str(i+1)+'.png',x,196,505,313)
        text(d,x,537,'STATION  '+str(i+1)+'    /    Y = '+str(y)+' m'+('    /    RETURN' if i==2 else ''),grey,17)
    text(d,52,592,'Three stills along the same 2 m path, tested separately with continuous capsule sweeps. Neutral layout; no world placement.',grey,15)
    save(im,'Walk')
if __name__=='__main__':
    for k in sys.argv[1:]:{'angles':angles,'lod':lod,'mat':mat,'hero':hero,'wind':wind,'walk':walk}[k]()
