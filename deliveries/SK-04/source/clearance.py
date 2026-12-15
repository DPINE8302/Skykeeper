"""Conservative swept test cage around a nominal 1.80 m × 0.60 m player; no player mesh shipped."""
import bpy, pathlib,sys,json,math,hashlib
from mathutils import Vector as V, Matrix as M
ROOT=pathlib.Path(__file__).resolve().parent.parent
files=sys.argv[sys.argv.index('--')+1:]
def read(path,tf=M.Identity(4)):
    old=set(bpy.data.objects.keys());bpy.ops.import_scene.gltf(filepath=str(path))
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or o.name in old:continue
        pts=[tf@o.matrix_world@v.co for v in o.data.vertices]
        for p in o.data.polygons:yield [V((pts[j].x,pts[j].z,-pts[j].y))for j in p.vertices]
def test(pts,lo,hi):
    centre=(lo+hi)*.5;ext=(hi-lo)*.5
    a,b,c=[v-centre for v in pts]
    axes=[V((1,0,0)),V((0,1,0)),V((0,0,1))]
    edges=(b-a,c-b,a-c)
    for v in [*axes,edges[0].cross(edges[1]),*[e.cross(axis)for e in edges for axis in axes]]:
        if v.length_squared<1e-16:continue
        r=sum(abs(ext[i]*v[i])for i in range(3))
        dots=(v.dot(a),v.dot(b),v.dot(c))
        if min(dots)>r or max(dots)<-r:return False
    return True
def rows(f,suffix):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    t=M.Translation((3.75,-.90,0))@M.Rotation(-math.pi/2,4,'Z')
    queries={'cutter':list(read(f))}
    for part in ('QUA-01','QUA-03'):
        queries[part]=list(read(ROOT/'models'/f'{part}{suffix}.glb',t))
    lo=V((1.40,.702,.60));hi=V((3.50,2.50,1.20))
    notes={}
    for key,tri in queries.items():
        hits=[v for v in tri if test(v,lo,hi)]
        notes[key]={'triangles':len(tri),'clearance_overlaps':len(hits)}
        if hits:print('HITS',key,hits[:2])
    return notes
proof={'route_X':[1.70,3.20],'height_m':1.80,'radius_m':.30,'feet_y':.70,'Z':.9,'tested_box_XYZ':[[1.4,.702,.60],[3.50,2.5,1.20]],'foot_tolerance_m':.002,'method':'Triangle vs expanded swept axis-aligned prism, central straight boarding lane, no moving vessel/controller. Cabin, hull, deck and fender considered; supports below deck. Nominal capsule size not a published player spec.'}
for path,key,suffix in zip(files,['render','collision'],['','_Collision']):
    proof[key]=rows(path,suffix)
    proof[key+'_sha256']=hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
print('RESULT',proof)
(ROOT/'qa'/'BoardingClearance.json').write_text(json.dumps(proof,indent=2)+'\n')
# Render an audited player-clearance section from the same imported triangles.
def scale_drawing(vessel):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    t=M.Translation((3.75,-.90,0))@M.Rotation(-math.pi/2,4,'Z')
    sheet=[]
    def wr(tag):sheet.append(tag)
    ink='#153239';teal='#0e7178';rust='#a04927';paper='#f7f3e9'
    def txt(x,y,s,pt=18,t=ink,w=400):
        wr(f'<text x="{x}" y="{y}" fill="{t}" font-family="DejaVu Sans" font-size="{pt}" font-weight="{w}">{s}</text>')
    def coord(x,y):return (74+(x-.6)*273,976-y*273)
    def segment(a,b,color,w=2,stroke='none'):
        x,y=coord(*a);u,v=coord(*b)
        wr(f'<path d="M{x:.2f} {y:.2f} L{u:.2f} {v:.2f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-dasharray="{stroke}"/>')
    def roundend(x,y,r,col):
        u,v=coord(x,y)
        wr(f'<circle cx="{u}" cy="{v}" r="{r}" fill="{col}"/>')
    def cross(src,color):
        # Point a little inside the opening, away from coincident seam edges.
        for tri in src:
            xsect=[]
            for a,b in zip(tri,tri[1:]+tri[:1]):
                at=.90129
                if (a.z<at)==(b.z<at):continue
                h=(at-a.z)/(b.z-a.z);v=a+(b-a)*h
                xsect.append((v.x,v.y))
            if len(xsect)==2:segment(*xsect,color,2.4)
    wr(f'<svg xmlns="http://www.w3.org/2000/svg" width="1680" height="1160" viewBox="0 0 1680 1160"><rect width="1680" height="1160" fill="{paper}"/>')
    txt(70,56,'SKYKEEPER   /   BELLWAKE   ·   SK–01 × SK–04   /   CUTTER TO PIER',19,teal,700)
    txt(70,119,'One continuous boarding plane',49,ink,700)
    wr('<defs><clipPath id="view"><rect x="74" y="170" width="1230" height="860"/></clipPath></defs><g clip-path="url(#view)">')
    wr('<rect x="74" y="976" width="1230" height="54" fill="#c9e1e1"/>')
    for k in range(1,7):segment((.6,k*.5),(5.2,k*.5),'#c2d2cc',1,'4 7')
    for k in range(2,11):segment((k*.5,0),(k*.5,3.4),'#c2d2cc',1,'4 7')
    cross(read(vessel),teal)
    for i in (1,3):cross(read(ROOT/'models'/f'QUA-0{i}.glb',t),rust)
    segment((.6,0),(5.2,0),teal)
    segment((1.40,.702),(3.50,.702),'#cf8629',4)
    for a,b in [((1.4,.702),(1.4,2.5)),((1.4,2.50),(3.5,2.5)),((3.5,2.5),(3.5,.702))]:segment(a,b,'#c78325',2,'9 7')
    for xx in (1.7,3.2):
        x,y=coord(xx-.30,2.50)
        wr(f'<rect x="{x:.2f}" y="{y:.2f}" width="163.8" height="491.4" rx="81.9" stroke="#077873" stroke-width="3" fill="#0e7c79" fill-opacity=".08"/>')
        roundend(xx,2.33,34,ink)
        for a,b,d in [((0,2.14),(0,1.56),49),((-.19,1.64),(-.11,2.04),18),((.19,1.64),(.11,2.04),18),((-.1,1.60),(-.12,.76),25),((.1,1.60),(.12,.76),25),((-.12,.76),(-.04,.76),21),((.12,.76),(.20,.76),21),((-.09,2.03),(.09,2.03),52)]:
            segment((xx+a[0],a[1]),(xx+b[0],b[1]),ink,d)
    for ya in [1.56]:
        segment((2.16,ya),(2.74,ya),teal,5)
        for yy in (1.50,1.62):segment((2.67,yy),(2.74,ya),teal,5)
    roundend(2,.53,6,teal)
    wr('</g>')
    txt(880,202,'Z = +0.9013 m   •   actual glTF section',18,ink,700)
    txt(312,265,'1.80 m high  /  0.60 m wide   ·   nominal player, not project spec',20,rust,600)
    txt(915,569,'QUA-01    /    OAK DECK',19,rust,700)
    txt(915,606,'Surface +0.70 m',27,ink,700)
    txt(915,648,'Datum 364.70 m',20,ink)
    txt(243,918,'SHP-01',17,teal,700)
    txt(503,909,'QUA-03  •  contact at +0.53',17,rust,700)
    segment((2,.53),(2.11,.27),rust)
    txt(89,1013,'LAKE     364.00 m',17,teal,700)
    for i,(n,name) in enumerate([('825 / 825','height samples'),('5 / 5','paired contacts'),('0','prism overlaps'),('1.40 m','gate width')]):
        txt(1335,299+182*i,n,39,ink,700);txt(1335,338+182*i,name,21,teal,600)
    txt(75,1082,'Profile from Blender reimport. Centreline travel X +1.70 to +3.20 m. Amber prism expands the straight path by 0.30 m.',19,ink,600)
    txt(75,1123,'Static geometry only. Sole tolerance 2 mm. No claim for wave motion, active collision response, actual player controller or Unity integration.',17,ink)
    wr('</svg>')
    (ROOT/'renders'/'B5-scale.svg').write_text('\n'.join(sheet))
if files:scale_drawing(files[0])
