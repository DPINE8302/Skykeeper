"""Orthographic inspection of actual exported undersides. Height tint, not a PBR capture."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,struct,json
base=Path(__file__).resolve().parents[1]
def plan(k):
    d=(base/'models'/(k+'.glb')).read_bytes();n=struct.unpack_from('<I',d,12)[0]
    g=json.loads(d[20:20+n]);raw=d[28+n:]
    prim=g['meshes'][0]['primitives'][0]
    def points(i,n):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
        return np.frombuffer(raw,{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],count=a['count']*n,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape((-1,n))
    tris=points(prim['attributes']['POSITION'],3)[points(prim['indices'],1).reshape(-1,3)]
    ts=tris[np.argsort(tris[:,:,1].mean(1))[::-1]]
    for t in ts:
        a,b,c=t;s=np.cross(b-a,c-a)
        if s[1]>=-1.e-8:continue
        y=max(0.,float(t[:,1].mean()))
        if k=='BRG-11':
            uv=t[:,[0,2]]*590+[1170,549];r=min(1.,y/.18)
        else:
            uv=t[:,[0,2]]*590+[1170,1035];r=min(1.,y/.04)
        lane=np.array([191,143,65]) if y<.0001 else np.array([31,88,112])*(1-r)+np.array([120,176,169])*r
        pen.polygon([tuple(p)for p in uv],fill=tuple(int(q)for q in lane))
canvas=Image.new('RGB',(2340,1472),'#F9F3E6');pen=ImageDraw.Draw(canvas)
def text(x,y,msg,size,serif=False,c='#142E44'):pen.text((x,y),msg,fill=c,font=ImageFont.truetype('DejaVuSerif.ttf' if serif else 'DejaVuSans.ttf',size))
text(109,67,'S U P P O R T    /    0 3                                    K A I   •   S K - 4 0',27,False,'#167976')
text(109,133,'What bears on the seat?',68,True)
text(288,298,'BRG-11      /      WEIR LIP',32)
text(2055-488,298,'Two end bearings',31,False,'#556C76')
text(288,870,'BRG-12      /      LINING',32)
text(2055-488,870,'Two 75 mm ribbons',31,False,'#556C76')
plan('BRG-11');plan('BRG-12')
text(111,1240,'Ochre shows contact at Y 0. The central channel on BRG-12 holds three keyed locators.',36)
text(111,1330,'Orthographic projections of downward-facing LOD0 triangles at one scale. Blue to green = recess depth per part.',29,False,'#556C76')
canvas.resize((1540,968),Image.Resampling.LANCZOS).save(base/'renders/Reach-bearings.png')
