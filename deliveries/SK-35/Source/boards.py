"""Produce private review contact sheets from the measured assets' own renders."""
import json,os,sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
Root=Path('Review')
sys.path.insert(0,str(Path.cwd()/'Source'))
from plates import face,text
cream='#F6F2E6';paper='#e6decb';ink='#263932';grey='#5f7068';gold='#906424';line='#bfb9a8';dk='#132e35'
items=[('TRE-04','Silver fir','5.0 × 14.0 × 5.0 m'),('TRE-08','Hazel','4.0 × 5.0 × 4.0 m')]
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
    text(d,52,39,'SKYKEEPER    /    CLOUDWOOD   C5      •      FIELD NOTES    35',gold,15)
    text(d,w-52,39,'FERN    /    '+tag,grey,15,anchor='rt')
    text(d,50,79,title,ink,48,1)
    d.line([(104,321),((w-52)*2,321)],line,width=2)
def mat():
    W=1640;im,d=panel(W,680)
    header(d,W,'Needles, leaves, bark and fruit','BASE COLOUR   +   CUTOUT')
    ids=['17_herring','20_cone','20_trunk','17_fan','20_nut','20_coppice','17_farleaf']
    for i,j in enumerate(ids):
        x=46+225*i;y=210
        src=Path('Maps')/('MAT-'+j+'.png')
        d.rectangle([x*2,y*2,(x+196)*2,(y+196)*2],fill=paper)
        photo(im,src,x,y,196,alpha=True)
        text(d,x,y+218,'MAT-'+j[:2]+'   '+j[3:].upper(),ink,15)
        w,h=Image.open(src).size;text(d,x,y+244,f'{w} × {h} px',grey,14)
    for j,(key,value) in enumerate([('Leaf','#497740'),('Bark','#67513a')]):
        x=56+j*330
        d.rectangle((2*x,1110,2*(x+47),1204),fill=value)
        text(d,x+66,565,key+'    '+value,ink,18)
    text(d,56,625,'sRGB   /   Metallic 0    •    Masks 0.43    •    TEXCOORD_1.x wind weight    •    Texture chips above, catalogue anchors below',grey,14)
    save(im,'Pigments')
def angles():
    W=1270;im,d=panel(W,1230);header(d,W,'A paired survey','FOUR DIRECTIONS')
    for i,s in enumerate(['FRONT','SIDE','REAR','PERSPECTIVE']):
        text(d,53+294*i,194,s,grey,16)
    for j,(k,name,dim) in enumerate(items):
        y=225+j*618
        for i,t in enumerate(['LOD0','side','rear','perspective']):
            photo(im,k+'_'+t+'.png',52+294*i,y,274,543 if j==0 else 298)
        text(d,65,y+(560 if j==0 else 318),k,gold,16)
        text(d,205,y+(556 if j==0 else 314),name,ink,23,1)
        text(d,W-66,y+(560 if j==0 else 318),dim,grey,16,anchor='rt')
    save(im,'FourViews',1.04)
def hero():
    W=1520;im,d=panel(W,1090);header(d,W,'Two layers of Cloudwood','FRESH GLB IMPORT   /   BLENDER')
    geom=json.loads(Path('Tests/geometry.json').read_text())
    for j,(k,name,dim) in enumerate(items):
        x=52+j*392;w=367 if not j else 536
        photo(im,k+'_hero.png',x,193,w,747)
        text(d,x,959,k,gold,16);text(d,x+w,959,dim,grey,14,anchor='rt')
        text(d,x,987,name,ink,26,1)
        text(d,x,1032,'  /  '.join('{:,}'.format(geom[k+'_LOD'+str(i)]['triangles']) for i in range(3))+'  TRI',grey,15)
    for i,(k,label) in enumerate([('Cones','04    /    SILVER FIR    •    HANGING CONES'),('Margin','08    /    HAZEL     •    LOW LEADERS')]):
        y=193+437*i
        photo(im,'C5_'+k+'.png',995,y,477,372)
        text(d,996,y+390,label,grey,15)
    save(im,'SK-35_Showcase')
def lod():
    W=1560;im,d=panel(W,882);header(d,W,'Three viewing distances','SILHOUETTE STUDY')
    geom=json.loads(Path('Tests/geometry.json').read_text())
    for j,(k,name,dim) in enumerate(items):
        text(d,49+j*746,196,k+'    /    '+name.upper(),gold,18)
        for i in range(3):
            code=k+'_LOD'+str(i);x=48+242*i+746*j
            photo(im,code+'.png',x,239,226,495)
            text(d,x,767,'LOD '+str(i),grey,15)
            text(d,x+224,767,str(geom[code]['triangles'])+' TRI',ink,15,anchor='rt')
    text(d,48,824,'Equal frame per species. Each column is a distinct GLB, not a camera-distance simulation.',grey,15)
    save(im,'LODs')
def wind():
    from test_geometry import read
    import numpy as np
    W=1450;im,d=panel(W,980);header(d,W,'Standing clearance','REST   /   FULL SWAY   /   APERTURE')
    bank=json.loads(Path('Tests/banks.json').read_text())
    ap=json.loads(Path('Tests/aperture.json').read_text())
    caps=json.loads(Path('Tests/capsules.json').read_text())
    for j,(k,name,dim) in enumerate(items):
        key=k+'_LOD0';x=55+j*321
        text(d,x,202,k+'    /    '+name.upper(),gold,15)
        d.rectangle([2*x,468,2*(x+299),1710],fill=dk)
        scale=39 if not j else 58
        for l in range(15 if not j else 6):
            y=843-l*scale
            d.line((x*2+24,y*2,2*x+573,y*2),fill='#28444e',width=2)
            text(d,x+14,y-8,str(l),line,11)
        for m,img,a,f in read(Path('Models',key+'.glb')):
            for (X,Y,Z),wind in zip(a['POSITION'],a['TEXCOORD_1'][:,0]):
                u=2*(x+151+scale*X);v=2*(843-Y*scale)
                shade=tuple(np.round([103+64*wind,130+122*wind,132-66*wind]).astype(int))
                d.ellipse((u-2,v-2,u+2,v+2),fill=shade)
        c=caps[key]['recipe'];h,r=c['height']*scale,c['radius']*scale
        d.rounded_rectangle((2*(x+151-r),2*(843-h),2*(x+151+r),2*843),radius=2*r,outline='#ffd084',width=4)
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
            d.rectangle([2*x,2*y,2*(x+114*t['clear']/219),2*(y+20)],fill=['#597144','#26665e'][i])
            text(d,x+122,y+1,str(t['clear'])+'/219',grey,13)
    text(d,746,830,'Olive: 5 cm off ground.  Teal: 1.62 m eye.',grey,15)
    text(d,746,867,'All triangles opaque, including spray cutouts.',grey,15)
    text(d,55,937,'Unequal scales.   Pale green: wind weight.   Gold: trunk collision recipe.   Authoring metres, not engine output.',grey,15)
    save(im,'GroundWind')
def walk():
    W=1660;im,d=panel(W,639);header(d,W,'Through the test stand','1.62 M    /    EYE LINE')
    for i,y in enumerate([-9.21,-3.11,5.82]):
        x=52+525*i;photo(im,'C5_Walk'+str(i+1)+'.png',x,196,505,313)
        text(d,x,537,'STATION  '+str(i+1)+'    /    Y = '+str(y)+' m'+('    /    RETURN' if i==2 else ''),grey,17)
    text(d,52,592,'Three stills along the same 2 m path, tested separately with sweeps of enclosing boxes. Neutral layout; no world placement.',grey,15)
    save(im,'Walk')
if __name__=='__main__':
    for k in sys.argv[1:]:{'angles':angles,'lod':lod,'mat':mat,'hero':hero,'wind':wind,'walk':walk}[k]()
