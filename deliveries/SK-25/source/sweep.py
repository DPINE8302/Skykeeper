"""Orthogonal projections of the evaluated LOD0 solids across the sampled motion."""
import sys,os,bpy,json,hashlib,math,numpy as np
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1]);qa=json.loads(Path('qa/fit.json').read_text())
def hull(points):
    def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    def half(pts):
        out=[]
        for p in pts:
            while len(out)>1 and cross(out[-2],out[-1],p)<=0:out.pop()
            out.append(p)
        return out[:-1]
    pts=sorted(set(points));return half(pts)+half(pts[::-1])

svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1736" height="1096">','<rect width="1736" height="1096" fill="#102739"/>']
def label(x,y,s,size=24,color='#e9f0ee',weight='normal'):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" font-family="DejaVu Sans">{s}</text>')
label(72,65,'SKYKEEPER    /    FINN    /    SK-25    /    30 FPS',22,'#77d9c7','bold')
label(72,138,'Two independent hinge studies',49,'#ffe6a8','bold')
label(72,184,'GLB outlines from 61-key motion. Return strokes omitted where they retrace the same path. Not flight or navigation.',22)
label(78,259,'SHP-08   /   Top view, aft down',29,'#f0e8d7','bold')
label(888,259,'GLD-10   /   View from behind',29,'#f0e8d7','bold')
def dot(x,y,r,c):
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
def poly(pts,fill,col,w,opacity):
    section=' '.join('%.2f,%.2f'%v for v in pts)
    svg.append(f'<polygon points="{section}" fill="{fill}" stroke="{col}" stroke-width="{w}" opacity="{opacity}"/>')
for idx,stem in enumerate(['SHP-08','GLD-10']):
    path=Path('exports')/(stem+'_Motion.glb')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==qa['dependencies'][path.name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    scale=587 if idx==0 else 636
    x0,y0=((435,333) if idx==0 else (1266,612))
    def xy(x,y):return (x0+x*scale,y0-y*scale)
    for tick in range(-5,6):
        x,y=xy(tick*.10,0)
        svg.append(f'<line x1="{x}" y1="300" x2="{x}" y2="895" stroke="#496473" stroke-dasharray="3,7"/>')
    verts={}
    for ob in sc.objects:
        if ob.type=='MESH' and any(k in ob.name for k in ['Skeg','Port','Starboard']):
            verts[ob]=np.array([[*v.co[:],1] for v in ob.data.vertices])
    snaps={}
    for frame in (range(1,62) if not idx else range(1,32)):
        sc.frame_set(frame);bpy.context.view_layer.update()
        lines=[]
        for ob,vs in verts.items():
            data=vs@np.array(ob.matrix_world).T
            p=zip(data[:,0],data[:,2] if idx else -data[:,1])
            ring=hull([xy(x,y) for x,y in p])
            if frame%2:poly(ring,'none','#637f8e',1.6,.69)
            lines.append(ring)
        snaps[frame]=lines
    for frame,col in ([(1,'#4cc8bc'),(16,'#f8af45'),(46,'#f8af45')] if not idx else [(1,'#4cc8bc'),(31,'#f8af45')]):
        for r in snaps[frame]:poly(r,col,col,3,.24);poly(r,'none',col,3,1)
    for x,y in ([(0,-.232)] if not idx else [(-.098,-.366),(.098,-.366)]):
        X,Y=xy(x,y);dot(X,Y,11,'#e5d9a5');dot(X,Y,7,'#0f3447')
label(76,969,'±37° rudder    /    1.094 m swept width',28,'#f8af45','bold')
label(882,969,'24° each    /    1.019 m service width',28,'#f8af45','bold')
label(76,1035,'Teal: neutral    •    Amber: limits    •    Dots: hinge axes    •    Vertical guides: 0.10 m spacing    •    Static mounts omitted',22,'#c1d9e3')
svg.append('</svg>');Path('previews/Sweep.svg').write_text(''.join(svg))

