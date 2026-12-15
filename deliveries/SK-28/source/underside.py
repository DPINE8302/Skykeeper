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
        if k=='BRG-02':
            uv=t[:,[0,2]]*176+[910,613];r=min(1.,y/2.54)
        else:
            uv=t[:,[0,2]]*176+[2075,613];r=min(1.,y/.133)
        lane=np.array([191,143,65]) if y<.0001 else np.array([31,88,112])*(1-r)+np.array([120,176,169])*r
        pen.polygon([tuple(p)for p in uv],fill=tuple(int(q)for q in lane))
canvas=Image.new('RGB',(2464,1184),'#F9F3E6');pen=ImageDraw.Draw(canvas)
def text(x,y,msg,size,serif=False,c='#142E44'):pen.text((x,y),msg,fill=c,font=ImageFont.truetype('DejaVuSerif.ttf' if serif else 'DejaVuSans.ttf',size))
text(99,64,'W A T E R W O R K S      /      0 3                     K A I      •      S K - 2 8',25,False,'#167976');text(99,139,'The underside, in one scale',67,True)
text(99,249,'BRG-02     /     NINE METRES',28);text(1811,249,'BRG-06     /     THREE METRES',28)
plan('BRG-02');plan('BRG-06')
text(115,940,'Ochre: bearing faces at the base of each asset. Blue-green: the rising vault and recessed soffit.',34)
text(115,1033,'Direct orthographic projections of the exported downward-facing triangles. See Fit.json for measured support.',28,False,'#556C76')
canvas.resize((1540,740),Image.Resampling.LANCZOS).save(base/'renders/Span-invert.png')
