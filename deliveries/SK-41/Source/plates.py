"""Wireframe plots are generated directly from exported indices; no simulated meshes."""
from test_geometry import *
from PIL import ImageFont, ImageDraw
from pathlib import Path
import sys,os
M='#d1dfdf';G='#eab465';W='#f4f3eb';B='#152b34';L='#2b414a'
def face(n=16,kind=0):
    human=['DejaVuSansMono','DejaVuSerif','DejaVuSans'][kind]
    p=Path('/usr/share/fonts/truetype/dejavu')/(human+'.ttf')
    return ImageFont.truetype(str(p),n*2) if p.exists() else ImageFont.load_default(n*2)
def text(d,x,y,val,hue=M,n=16,kind=0,anchor='lt'):
    d.text((x*2,y*2),val,hue,font=face(n,kind),anchor=anchor)
def wire(name,title):
    im=Image.new('RGB',(3200,1800),B);d=ImageDraw.Draw(im)
    text(d,64,48,'SKYKEEPER     /     SK-41     ·     FERN',G,18)
    text(d,64,86,title,W,47,1)
    text(d,1530,49,name,G,21,0,'rt')
    text(d,1530,92,'GLB   /   INDEXED TRIANGLES',M,16,0,'rt')
    d.line([(128,332),(3060,332)],L,width=3)
    for lod in range(3):
        path=Path('Models')/(name+'_LOD'+str(lod)+'.glb')
        x=299+lod*500; y=670
        width=430; grid=width/8
        scale=420/3
        for i in range(-4,5):
            p=(x+grid*i)*2
            d.line([(p,400),(p,1380)],L,1)
            d.line([((x-width/2)*2,890+grid*i*2),((x+width/2)*2,890+grid*i*2)],L,1)
        edge={'MAT-17':'#b8cf71','MAT-18':'#f3a2fa','MAT-20':'#f7cd89','MAT-37':'#fa8b66'}
        vert=np.vstack([a['POSITION'] for m,t,a,ix in read(path)])
        shift=(vert[:,0].min()+vert[:,0].max())*.5
        entries=[]
        for m,tex,a,f in read(path):
            pos=a['POSITION']-[shift,0,0]; xy=pos@np.array([[1,0],[0,-1],[0,.12]])
            px=2*(np.array([[x,y]])+scale*xy)
            for tri,idx in zip(px[f],f):
                entries.append((np.mean(pos[idx,2]),[tuple(t) for t in tri],edge[m['name'][:6]]))
        for z,t,c in sorted(entries,key=lambda e:e[0]):
            d.polygon(t,fill='#17353f',outline=c,width=1 if lod==0 else 2)
        d.line([((x-width/2)*2,y*2),((x+width/2)*2,y*2)],'#7b8e91',1)
        d.ellipse(((x-scale*shift)*2-7,y*2-7,(x-scale*shift)*2+7,y*2+7),G)
        text(d,x-width/2,738,'LOD '+str(lod),G,20)
        text(d,x+width/2,738,'{:,} TRI'.format(len(entries)),W,20,0,'rt')
    d.line([(128,1584),(3060,1584)],L,width=3)
    text(d,64,833,'GUIDE    ·    Unmasked cutout surfaces shown in full    /    Ground pivot in gold',M,17)
    text(d,1530,833,'SOURCE    /    C1  VERTICAL STUDY',G,17,0,'rt')
    im.resize((1600,900),Image.Resampling.LANCZOS).save('Review/'+name+'_wire.jpg',quality=93,subsampling=0)
if __name__=='__main__':
    for name,title in zip(['FLR2-07','FLR2-08'],['Ivy curtain','Wisteria']):
        if Path('Models/'+name+'_LOD0.glb').exists():wire(name,title)

