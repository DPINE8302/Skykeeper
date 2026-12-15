"""B5 bearing-path verification and measured section diagram directly from GLB triangles."""
import bpy, json, pathlib, sys, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
ROOT=pathlib.Path(__file__).resolve().parent.parent
bpy.ops.wm.read_factory_settings(use_empty=True)
def read(k):
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'models'/f'{k}.glb'))
    o=next(o for o in bpy.data.objects[k].children_recursive if o.type=='MESH')
    vertices=[o.matrix_world@v.co for v in o.data.vertices]
    faces=[tuple(p.vertices) for p in o.data.polygons]
    return vertices,faces,BVHTree.FromPolygons(vertices,faces,all_triangles=True)
a=read('QUA-01');p=read('QUA-02')
def ishit(s,x,y,z,dz,h):
    pt,_,_,_=s[2].ray_cast(V((x,y,z)),V((0,0,dz)),.24)
    assert pt is not None and abs(pt.z-h)<.0001,(pt,x,y,z,h)
stations=(-3.75,-1.5,1.5,3.75)
interfaces=[]
for xi in stations:
    for off in (-.75,.75):
        for x in (-.465,.465):
            # Drill through the centre of each stringer and the cap directly below.
            deck=3*round((xi+x)/3)
            for z in ([.5,1.385] if off>0 else [-.5,-1.385]):
                ishit(a,xi+x-deck,-z,.395,1,.40)
                ishit(p,x,off-z,.41,-1,.40)
                interfaces.append({'deck_centre':deck,'contactX':round(xi+x,4),'contactZ':z,'jointY':.40})
            for y in [-.465,.465]:
                # Start within cap / binder, immediately ahead of the bearing interface.
                ishit(p,x,y,.185,-1,.18)
                ishit(p,x,y,.175,1,.18)
                ishit(p,x,y,-.023,-1,-.028)
                ishit(p,x,y,-.033,1,-.028)
                ishit(p,x,y,-3.62,1,-3.6)
assert len(interfaces)==32
result={'stationX':stations,'clusterZ':[-.75,.75],'decks':3,'clusters':8,'cap_stringer_contacts':len(interfaces),'post_heads':32,'foot_world_m':360.4,'sample_bed_world_m':355.3,'open_bed_gap_m':5.1,'shore_rise_m':1.3,'contact_points':interfaces,'limit':'Contact geometry, not ground, capacity or player validation.'}
(ROOT/'qa'/'Bearing.json').write_text(json.dumps(result,indent=2)+'\n')
def cut(src,loc,at):
    # Intersect real faces, match the undirected segments and trace each closed section loop.
    pts,triangles,_=src
    links=defaultdict(list)
    for tri in triangles:
        seg=[]
        for i,j in zip(tri,(tri[1],tri[2],tri[0])):
            s,t=pts[i],pts[j]
            if (s.x<at-loc[0])==(t.x<at-loc[0]):continue
            h=(at-loc[0]-s.x)/(t.x-s.x)
            seg.append((round(loc[1]-s.y-(t.y-s.y)*h,5),round(s.z+(t.z-s.z)*h,5)))
        if len(seg)==2 and seg[0]!=seg[1]:
            s,t=seg;links[s].append(t);links[t].append(s)
    while links:
        start=next(iter(links));node=start;poly=[start]
        while links.get(node):
            nxt=links[node].pop()
            if not links[node]:del links[node]
            links[nxt].remove(node)
            if not links[nxt]:del links[nxt]
            node=nxt
            if node==start:break
            poly.append(node)
        if len(poly)>2 and node==start:yield poly
S=[]
def wr(s):S.append(s)
def label(x,y,text,size=20,tint='#192f36',bold=400):wr(f'<text x="{x}" y="{y}" fill="{tint}" font-family="DejaVu Sans" font-size="{size}" font-weight="{bold}">{text}</text>')
def line(x,y,X,Y,col='#cad0c8',w=1,dash='none'):wr(f'<path d="M{x} {y} L{X} {Y}" fill="none" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}"/>')
def marker(x,y,col):wr(f'<circle cx="{x}" cy="{y}" r="4.3" fill="{col}"/>')
def coord(z,y):return (460+z*182,352-y*182)
wr('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1160" viewBox="0 0 1600 1160"><rect width="1600" height="1160" fill="#f6f4ea"/>')
ink='#12343d';teal='#0d767c';rust='#a54927';cool='#506369'
label(68,62,'SKYKEEPER  ·  BELLWAKE   /   KAI   ·   SK–04   /   SECTION A',18,teal,600)
label(67,131,'Pier bearing study',51,ink,700);label(920,124,'B5    /    STANDARD KIT    ·    METRES',21,cool,600)
line(66,160,1532,160,ink,2)
wr('<rect x="66" y="352" width="775" height="684" fill="#dfeceb"/>')
for n in range(-7,2):
    y=coord(0,n*.5)[1];line(66,y,841,y,'#b1cecb',1,'4,7')
    label(80,y-7,f'{n*.5:+.2f}',15,cool)
for src,center in [(a,(3,0)),(p,(3.75,-.75)),(p,(3.75,.75))]:
    for poly in cut(src,center,3.2849):
        shade='#b67645' if src is a else '#996136'
        if max(z[1] for z in poly)<0:shade='#715844'
        if max(z[1] for z in poly)>.6:shade='#d79a55'
        points=' '.join('%.3f,%.3f'%coord(*pt) for pt in poly)
        wr(f'<polygon points="{points}" fill="{shade}" stroke="#43291f" stroke-width="1.7"/>')
line(66,352,841,352,teal,2)
label(74,329,'LAKE',15,teal,700)
for sign in (-1,1):
    for z,leg in [(.5,.285),(1.385,1.215)]:
        pts=[(z,.86),(z,.29),(leg,.29),(leg,-.96)]
        col='#f9da86'
        for aa,bb in zip(pts,pts[1:]):
            line(*coord(sign*aa[0],aa[1]),*coord(sign*bb[0],bb[1]),col,4)
        x,y=coord(leg*sign,-.96);wr(f'<path d="M{x-8} {y-11} L{x} {y+3} L{x+8} {y-11}" fill="none" stroke="{col}" stroke-width="4"/>')
for i,(caption,body,small) in enumerate([
    ('01   /   SURFACE', '364.70    •    cutter sill', 'Three bays. Two joints. Continuous collider.'),
    ('02   /   STRINGERS', '364.40    •    cap bearing','Four joists per deck; 32 sampled contacts.'),
    ('03   /   LOAD PATH','364.18    •    binders','Transfer at 363.972 to four posts per cluster.'),
    ('04   /   TOE','360.40    •    bottom of kit','Eight clusters; unscaled 4 m modules.')]):
    y=212+139*i; label(913,y,caption,18,teal,700);label(913,y+44,body,30,ink,700);label(913,y+80,small,20,cool);line(913,y+104,1530,y+104)
wr('<rect x="913" y="776" width="618" height="260" rx="5" fill="#f0dfcd"/>')
label(938,815,'CORE   /   SITE INTERFACE PENDING',17,rust,700)
label(938,864,'5.10 m above centre sample',30,rust,700)
for i,t in enumerate(['Bed at the B5 pin: 355.30 m. Survey the actual','support line or design a separate foundation.','Shore at 366 m also needs a 1.30 m transition.','No terrain edits or stretched piles assumed.']):label(938,908+i*31,t,20,ink)
label(66,1085,'Section through the reimported deck and supports at X = +3.2849 m. Gold lines indicate load direction.',19,ink,600)
label(66,1124,'Geometry check only. Elevations reference the Atlas; lake level = 364 m. Not a load rating, Unity playtest or ground survey.',18,cool)
wr('</svg>')
(ROOT/'renders'/'B5-bearing.svg').write_text('\n'.join(S))
print('CONTACTS',len(interfaces),'verified; unmated terrain remains open.')
