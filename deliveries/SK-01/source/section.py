"""Build a true section SVG from the reimported assembly vertices."""
from pathlib import Path
from math import *
import bpy, os, json
here=Path(__file__).resolve().parents[1]
os.chdir(here)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(here/'exports/SK-01_LOD0.glb'))
S=214;X=675;Y=812;CUT=-.93
def xy(x,y):return '%.2f,%.2f'%(X+x*S,Y-y*S)
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1350" height="1100" viewBox="0 0 1350 1100">','<rect width="1350" height="1100" fill="#102334"/>']
def txt(x,y,t,f=20,fill='#e6efe9',anchor='start',bold='normal'):
    svg.append('<text font-family="DejaVu Sans" x="%s" y="%s" font-weight="%s" font-size="%s" text-anchor="%s" fill="%s">%s</text>'%(x,y,bold,f,anchor,fill,t))
def ln(a,b,col,w=.8,t=''):
    svg.append('<polyline points="%s %s" fill="none" stroke="%s" stroke-width="%g" %s/>'%(xy(*a),xy(*b),col,w,t))
for i in range(-8,9):ln((i/4,-.923),(i/4,3.19),'#223e4f')
for i in range(-3,13):ln((-2.17,i/4),(2.17,i/4),'#223e4f')
txt(67,55,'SKYKEEPER    /    SK–01     +     RF–02',17,'#72d7c8',bold='bold')
txt(67,111,'Walk the gunwale',42,'#f3d7a3',bold='bold')
txt(1277,55,'TRANSVERSE SECTION   /   Z −0.93 m',19,'#72d7c8','end')
txt(1277,95,'Assembled LOD0 • fresh GLB import',17,'#c8dbdd','end')
for obj in bpy.context.scene.objects:
    if obj.type!='MESH':continue
    verts=[obj.matrix_world@v.co for v in obj.data.vertices]
    col={'01':'#5dc4bb','02':'#e6be83','03':'#f7f7ce'}[obj.name[4:6]]
    for f in obj.data.polygons:
        p=[verts[k] for k in f.vertices]
        q=[]
        for a,b in zip(p,p[1:]+p[:1]):
            if (a.y<=-CUT<b.y or b.y<=-CUT<a.y):
                t=(-CUT-a.y)/(b.y-a.y)
                x=a.lerp(b,t);q.append((x.x,x.z))
        if len(q)==2:ln(*q,col,2.20)
ln((-2.3,0),(2.3,0),'#6cbbf4',1.8,'stroke-dasharray="12 8"')
ln((-2.3,.7),(2.3,.7),'#fcdf98',1.8,'stroke-dasharray="12 8"')
txt(1176,Y+6,'WL   0.00',17,'#6cbbf4')
txt(1176,Y-.70*S+6,'+0.70 m',17,'#fcdf98')
txt(114,Y+6,'ROOT',17,'#6cbbf4','end')
for s in [-1,1]:
    xx=X+s*1.392*S
    svg.append(f'<rect x="{xx-.3*S}" y="{Y-2.5*S}" width="{.6*S}" height="{1.8*S}" rx="{.3*S}" fill="#87c7f3" fill-opacity=".13" stroke="#87c7f3" stroke-width="1.8" stroke-dasharray="6 5"/>')
    txt(xx,Y-1.59*S,'0.60 m',16,'#abe0ff','middle')
txt(X,Y-1.78*S,'Cabin shell',24,'#f9e6c5','middle')
txt(X,Y-1.54*S,'1.8 m side probe height',16,'#bad6d9','middle')
txt(X,Y+.30*S,'Cutter_WL',17,'#e8efed','middle')
txt(67,1043,'SHP–01   HULL',17,'#5dc4bb',bold='bold')
txt(292,1043,'SHP–03   DECK',17,'#f7f7ce',bold='bold')
txt(516,1043,'SHP–02   CABIN',17,'#e6be83',bold='bold')
txt(1277,1043,'Capsule study only • Unity review pending',16,'#bad6d9','end')
svg.append('</svg>')
Path('previews/Section.svg').write_text('\n'.join(svg))

