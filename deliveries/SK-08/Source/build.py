"""SK-08 generator | Blender 4.3.2 | all authoring in X,Y(up),Z metres.
Run: blender -b -t 2 -noaudio --factory-startup --python Source/build.py -- WAL-03
A passed ID builds only that part. Without an ID all three are rebuilt in order.
"""
import bpy,bmesh,os,sys,math,random,json,collections
from pathlib import Path
from mathutils import Vector,Matrix
from math import sin,cos,pi,radians,sqrt
P=Path(__file__).resolve().parents[1]; I=Vector
def B(v):return I((v[0],-v[2],v[1]))
def Y(v):return (v[0],v[2],-v[1])
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.use_global_undo=False
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.scene.unit_settings.system="METRIC"
    bpy.context.scene.render.threads_mode='FIXED';bpy.context.scene.render.threads=2
    bpy.context.scene.render.use_persistent_data=False
    bpy.context.scene.world=bpy.data.worlds.new('Orchard')
catalogue={1:('Ivory ashlar',0,.31,1.5),3:('Lapis tile',0,.68,.5),4:('Brushed brass',1,.66,.4),5:('Oak',0,.28,2),8:('Bronze',1,.44,.5),9:('Glazing',0,.89,1.),11:('Teal lacquer',0,.55,1.)}
def material(m):
    name,met,smooth,tile=catalogue[m]
    tag='MAT-%02d'%m
    mat=bpy.data.materials.new(tag+' '+name)
    mat.use_backface_culling=True;mat.use_nodes=True;mat['catalogue']=tag;mat['tile_m']=tile
    ns=mat.node_tree.nodes;lk=mat.node_tree.links.new;p=ns.get('Principled BSDF')
    p.inputs['Metallic'].default_value=met;p.inputs['Roughness'].default_value=1-smooth
    if m==9:
        p.inputs['Base Color'].default_value=(.2747,.5647,.598,1)
        p.inputs['Alpha'].default_value=.30
        mat.use_backface_culling=False
        mat.surface_render_method='BLENDED'
        return mat
    if m==5:tag+='_Leaf'
    t=ns.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/'Maps'/(tag+'_BaseColor.png')),check_existing=True)
    t.location=(-820,330)
    c=ns.new('ShaderNodeVertexColor');c.layer_name='Patina';c.location=(-815,65)
    mul=ns.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1
    mul.location=(-485,310);lk(t.outputs['Color'],mul.inputs[1]);lk(c.outputs['Color'],mul.inputs[2]);lk(mul.outputs[0],p.inputs['Base Color'])
    n=ns.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(P/'Maps'/(tag+'_Normal.png')),check_existing=True)
    n.image.colorspace_settings.name='Non-Color';n.location=(-820,-205)
    nm=ns.new('ShaderNodeNormalMap');nm.location=(-445,-90);lk(n.outputs['Color'],nm.inputs['Color']);lk(nm.outputs['Normal'],p.inputs['Normal'])
    return mat
def empty(name,at,parent=None,**attrs):
    o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o)
    o.empty_display_type='PLAIN_AXES';o.empty_display_size=.055
    if parent:o.parent=parent
    o.location=B(at)
    for k,v in attrs.items():o[k]=v
    return o
class Kit:
    def __init__(self,k,l):
        self.k=k;self.l=l;self.parts=collections.defaultdict(list);self.mats={};self.rng=random.Random(426)
        self.root=empty(k,(0,0,0),asset_id=k,lod=l,unit='metre',axis='Y up, +Z face')
        self.cols=[];self.p=self.root;self.group='Dress';self.grain=(0,1,0)
    def col(self,n,ctr,size,kind='static',parent=None):
        p=parent or self.root
        o=empty(n,ctr,p,shape='box',role=kind,size_xyz=list(size))
        o.empty_display_type='CUBE';o.empty_display_size=.05
        self.cols.append(dict(name=n,parent=p.name,centre=ctr,size=size,role=kind))
    def element(self,vs,fs,b,m,c,g=None):
        if isinstance(c,(float,int)):c=(c,c,c)
        self.parts[(self.p,self.group,m)].append((vs,fs,b,c,g or self.grain))
    def prism(self,poly,a,b,bevel=.005,m=1,c=1,axis=2,grain=None):
        def xyz(u,v,h):return ((h,u,v),(u,h,v),(u,v,h))[axis]
        n=len(poly)
        vs=[xyz(x,y,h) for h in [a,b] for x,y in poly]
        fs=[list(range(n)),list(range(n,n*2))[::-1]]+[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]
        self.element(vs,fs,bevel,m,c,grain)
    def box(self,x0,x1,y0,y1,z0,z1,bevel=.006,m=1,c=1,grain=None):
        assert x1>x0 and y1>y0 and z1>z0,(x0,x1,y0,y1,z0,z1)
        self.prism([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,bevel,m,c,grain=grain)
    def disk(self,x,y,r,a,b,n=12,bevel=.002,m=4,c=1,axis=2):
        self.prism([(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n)) for i in range(n)],a,b,bevel,m,c,axis)
    def lathe(self,x,y,profile,n=16,m=4,c=1,axis=2):
        def xyz(u,v,h):return ((h,u,v),(u,h,v),(u,v,h))[axis]
        vs=[xyz(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),h) for h,r in profile for i in range(n)]
        fs=[list(range(n)),list(range(len(vs)-n,len(vs)))[::-1]]+[[q*n+i,q*n+(i+1)%n,(q+1)*n+(i+1)%n,(q+1)*n+i] for q in range(len(profile)-1) for i in range(n)]
        self.element(vs,fs,0,m,c)
    def build(self):
        for (parent,label,m),parts in self.parts.items():
            if m not in self.mats:self.mats[m]=material(m)
            mat=self.mats[m];bm=bmesh.new()
            g=bm.verts.layers.float_vector.new("grain")
            t=bm.verts.layers.float_vector.new("tint")
            s=bm.verts.layers.float_vector.new("seed")
            for pts,faces,b,col,grain in parts:
                old=set(bm.verts)
                verts=[bm.verts.new(B(pt)) for pt in pts]
                seed=self.rng.random(),self.rng.random(),self.rng.random()
                for v in verts:v[g]=B(grain);v[t]=col;v[s]=seed
                fs=[bm.faces.new([verts[i] for i in face]) for face in faces]
                bmesh.ops.recalc_face_normals(bm,faces=fs)
                if b:
                    edges=list({e for f in fs for e in f.edges})
                    bmesh.ops.bevel(bm,geom=edges,offset=b,segments=1,affect='EDGES',clamp_overlap=True)
                    # New vertices created by the bevel must share the same mapping as the block.
                    for v in bm.verts:
                        if v not in old:v[t]=col;v[g]=B(grain);v[s]=seed
            bm.normal_update()
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.normal_update()
            uv=bm.loops.layers.uv.new("UVMap")
            clr=bm.loops.layers.float_color.new("Patina")
            for f in bm.faces:
                n=f.normal.normalized()
                up=f.verts[0][g].normalized()
                if abs(up.dot(n))>.94:up=I((1,0,0)) if abs(n.x)<.94 else I((0,1,0))
                u=up.cross(n).normalized();v=n.cross(u).normalized()
                seed=f.verts[0][s];tile=catalogue[m][3]
                for loop in f.loops:
                    a=loop.vert.co;rgb=loop.vert[t].copy()
                    if m==5:
                        # The two faces of the leaf, edge cuts and long rails occupy separate bands.
                        if label=='Staves' and abs(n.y)>.99:
                            pair=(a.x+(2.0 if n.y<0 else 0),a.z+.025)
                        elif label=='Staves' and abs(n.z)>.99:
                            pair=(a.x,3.81+a.y)
                        elif abs(up.z)>.94:
                            pair=(1.72+seed.x*.2+a.dot(u),a.dot(v)+.025)
                            if label!='Staves':pair=(a.dot(u)+seed.x*.17,a.dot(v)+.025)
                        else:
                            pair=(a.dot(v)+.40,a.dot(u)+3.10-round(f.calc_center_median().dot(u)))
                        loop[uv].uv=(pair[0]/4,pair[1]/4)
                    else:loop[uv].uv=(a.dot(u)/tile+seed.x,a.dot(v)/tile+seed.y)
                    if m==1 and self.k!='FLR-01':
                        damp=max(0,1-a.z/.54)*(.65+.35*sin(a.x*18+seed.x))
                        rgb.x*=1-.32*damp;rgb.y*=1-.21*damp;rgb.z*=1-.42*damp
                    if m==5:
                        damp=max(0,1-a.z/.32)
                        rgb.x*=1-.22*damp;rgb.y*=1-.19*damp;rgb.z*=1-.15*damp
                    loop[clr]=(*rgb,1)
            for layer in [g,t,s]:bm.verts.layers.float_vector.remove(layer)
            mesh=bpy.data.meshes.new(label+'_%02d'%m);bm.to_mesh(mesh);bm.free()
            mesh.materials.append(mat);mesh.update()
            mesh.color_attributes.active_color_index=0
            mesh.color_attributes.render_color_index=0
            o=bpy.data.objects.new(label+'_%02d'%m,mesh);bpy.context.collection.objects.link(o);o.parent=parent
            o.modifiers.new("Export triangulation","TRIANGULATE");o["lod"]=self.l;o["part_id"]=self.k
    def export(self):
        self.build()
        name=self.k+'_LOD'+str(self.l)
        n=sum(len(m.polygons)*-2+len(m.loops) for m in bpy.data.meshes)
        print('GEO',name,n,flush=True)
        for d in ['Models','Source','Tests','Evidence']:(P/d).mkdir(exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(P/'Models'/(name+'.glb')),export_format='GLB',export_apply=True,export_yup=True,export_extras=True,export_tangents=True,export_vertex_color='ACTIVE',export_all_vertex_colors=True,export_cameras=False,export_lights=False)
        if not self.l:
            (P/'Tests'/(self.k+'_colliders.json')).write_text(json.dumps(self.cols,indent=2))
            bpy.ops.file.pack_all()
            bpy.ops.wm.save_as_mainfile(filepath=str(P/'Source'/(self.k+'.blend')),compress=True)

def wall(k):
    l=k.l;F=l==0;M=l<2
    box,pr=k.box,k.prism
    def ash(a,b,y,h,dep=.10,be=.009,c=1):box(a,b,y,h,-dep,dep,be if F else 0,1,c)
    k.group='Bedding'
    # Opening 1.5 m wide, sill .85, spring 2.05, crown 2.65.
    for x0,x1,y0,y1,id in [(0,.75,0,2.65,'Left'),(2.25,3,0,2.65,'Right'),(0,3,2.65,3.60,'Head'),(.75,2.25,0,.85,'Low')]:
        k.col('COL_'+id,[(x0+x1)/2,(y0+y1)/2,0],[x1-x0,y1-y0,.30])
        ash(x0,x1,y0,.841 if id=='Low' else min(3.5999,y1),.074,0,(.46,.39,.32))
    empty('SOCKET_Window',(1.5,.85,0),k.root,opening_xyz=[1.5,1.8,.30],spring_from_sill=1.2)
    empty('SOCKET_Join_R',(3,0,0),k.root)
    k.group='Courses'
    rows=[0,.30,.60,.85,1.15,1.45,1.75,2.05,2.35,2.65,2.95,3.25]
    for j,(low,high) in enumerate(zip(rows,rows[1:])):
        if not M and j not in [0,3,9]:continue
        if not M:high={0:.85,3:2.65,9:3.25}[j]
        edges=([0,.75,2.25,3] if j in range(3,9) else [0,.45,1.11,1.85,2.55,3] if j%2 else [0,.72,1.47,2.22,3])
        if not M and not (3<=j<=8):edges=[0,3]
        for a,b in zip(edges,edges[1:]):
            if 3<=j<=8 and a==.75:continue
            var=k.rng.uniform(.78,.99)
            ash(a+.002,b-.002,low+.001,high-.001,.095+(.002 if j%2 else 0),.010,(var,var*.94,var*.87))
    k.group='Spandrels'
    N=20  # Same crown profile under mixed LOD streaming.
    def A(i,o=0):
        t=pi*i/N
        return (1.5+(.75+o)*cos(t),2.05+(.6+o)*sin(t))
    for i in range(N):
        x,y=A(i);u,v=A(i+1)
        # Fill to crown without crossing the arch; triangular cap at its apex.
        poly=[(u,v),(x,y)]
        if i!=N//2:poly.append((x,2.65))
        if i+1!=N//2:poly.append((u,2.65))
        pr(poly,-.089,.089,0,1,.91)
    k.group='Voussoirs'
    for i in range(0,N,2):
        poly=[A(i),A(i+1),A(i+2),A(i+2,.176),A(i+1,.176),A(i,.176)]
        pr(poly,-.134,.134,.006 if F else 0,1,k.rng.uniform(.9,1))
    k.group='Reveal'
    # Mouldings stop at the aperture, no raised feature inside.
    for right in [0,1]:
        def span(a,b):return (3-b,3-a) if right else (a,b)
        if M:
            for j in range(1,9):ash(*span(.003,.167),max(.351,j*.30+.001),(j+1)*.30-.001,.122,.009,k.rng.uniform(.87,.99))
            for j in range(4):ash(*span(.544,.749),.851+.30*j,min(1.978,1.149+.30*j),.121,.009,k.rng.uniform(.91,1))
            ash(*span(.49,.749),1.98,2.05,.141,.007)
            ash(*span(.20,1.499),.001,.235,.113,.012,.96)
            ash(*span(.637,.814),.537,.724,.126,.01,.96)
        else:
            ash(*span(.003,.167),.3,2.703,.122)
            ash(*span(.544,.749),.851,2.05,.121)
        for wid,y0,y1,d in [(.218,.001,.292,.15),(.204,.292,.350,.14),(.19,2.70,2.816,.132),(.22,2.816,2.89,.145),(.17,2.89,3.42,.123)]:
            if M or wid in (.218,.22,.17):ash(*span(.003,wid),y0,y1,d,.007)
    ash(.476,2.524,.724,.850,.15,.009)
    k.group='Cap'
    ash(.001,2.999,3.245,3.306,.112,.004)
    ash(.001,2.999,3.306,3.439,.108,.005)
    if M:
        for j in range(12):
            x=.125+j*.25
            ash(x-.060,x+.060,3.348,3.448,.135,.005)
        for j in range(6):ash(j*.5+.001,j*.5+.499,3.440,3.600,.15,.010)
    else:ash(.001,2.999,3.440,3.600,.15)
    pr([(1.422,2.653),(1.578,2.653),(1.655,2.915),(1.345,2.915)],-.141,.141,.009 if F else 0,1,.97)
    for s in [-1,1]:
        pr([(1.5,2.675),(1.41,2.815),(1.5,2.896),(1.59,2.815)],s*.14,s*.146,0,3)
        if M:pr([(1.5,2.713),(1.464,2.814),(1.5,2.875),(1.536,2.814)],s*.144,s*.149,0,4)

def win(k):
    box,pr=k.box,k.prism
    l=k.l;F=l==0;M=l<2;n=20  # Match wall arch even when either side drops detail.
    k.group='Pane'
    def xy(i,r=.744,h=.594):return (r*cos(pi*i/n),1.2+h*sin(pi*i/n))
    pane=[(-.744,.015),(.744,.015)]+[xy(i) for i in range(n+1)]
    pr(pane,-.030,-.026,0,9)
    empty('SOCKET_Glazing',(0,0,-.030),k.root,datum='exterior at z=-.150',recess_m=.120)
    k.col('COL_Window_Stop',(0,.60,-.052),(1.48,1.20,.040),'glazing')
    k.group='Muntins'
    for side in [-1,1]:
        box(*sorted([side*.75,side*.704]),.000,1.201,-.093,-.032,.003 if F else 0,8)
        box(*sorted([side*.707,side*.693]),.013,1.196,-.069,-.029,.0015 if F else 0,4)
    box(-.706,.706,0,.047,-.090,-.03,.003 if F else 0,8)
    box(-.704,.704,1.164,1.207,-.092,-.03,.002 if F else 0,8)
    box(-.027,.027,.024,1.166,-.084,-.03,.002 if F else 0,8)
    box(-.009,.009,.027,1.174,-.085,-.079,0,4)
    def strip(a,b,r=.006,z=-.054,d=.019,m=4):
        A=I(a);D=I(b)-A;V=I((-D.y,D.x)).normalized()*r
        pr([A+V,A-V,A+D-V,A+D+V],z,z+d,0,m)
    for i in range(n):
        pr([xy(i,.75,.60),xy(i+1,.75,.60),xy(i+1,.70,.55),xy(i,.70,.55)],-.093,-.030,0,8)
        if M:pr([xy(i,.712,.562),xy(i+1,.712,.562),xy(i+1,.692,.542),xy(i,.692,.542)],-.095,-.084,0,4)
    for i in (range(1,6) if M else [1,3,5]):
        t=pi*i/6
        strip((0,1.186),(.697*cos(t),1.2+.55*sin(t)),.010,-.066,.035)
    k.disk(0,1.197,.082,-.083,-.059,20 if F else 8,0,4)
    k.disk(0,1.197,.062,-.085,-.081,16 if M else 6,0,3)
    if M:
        # Copper leading in the fixed pane follows a shallow lozenge lattice.
        for sg in [-1,1]:
            for slope in [-1.,1.]:
                for off in [-2,-1,0,1,2,3,4]:
                    y=off*.36+.045
                    a,b=sorted([(.042-y)/slope,(1.17-y)/slope])
                    a=max(a,.02);b=min(b,.702)
                    if b-a>.055:strip((sg*a,y+slope*a),(sg*b,y+slope*b),.008,-.049-(.002 if slope<0 else 0),.021,4)
    # Both hinged panels cover only the lights below spring.
    for side,name in [(-1,'L'),(1,'R')]:
        k.p=k.root;k.group='HingesFixed'
        d=-side;px=side*.714
        for y in (.216,.946):
            box(px-.032,px+.032,y-.066,y+.066,-.115,-.084,.003 if F else 0,8)
            for h in ((y-.047,y+.047) if M else ()):
                box(px-.012,px+.012,h-.011,h+.011,-.147,-.110,.002 if F else 0,8)
            k.lathe(px,-.144,[(y-.071,.008),(y-.065,.015),(y-.057,.015),(y-.056,.009),(y+.056,.009),(y+.057,.015),(y+.065,.015),(y+.071,.008)] if M else [(y-.069,.009),(y+.069,.009)],10 if F else 6,4,axis=1)
        k.p=empty('Pivot_'+name,(px,.0,-.144),k.root,opening_deg_y=d*142,axis='Y')
        k.group='Shutter_'+name
        k.col('COL_'+name,(d*.364,.584,.0015),(.686,1.132,.031),'moving',k.p)
        def line(a,b,y0,y1,z0,z1,be=0,m=11,col=1,grain=None):
            box(*sorted([d*a,d*b]),y0,y1,z0,z1,be,m,col,grain)
        # Through-tenon rail boards with a relieved, louvred field.
        for a,b in [(.020,.102),(.623,.707)]:
            line(a,b,.015,1.153,-.014,.017,.003 if F else 0)
        for y in (.056,.58,1.11):
            line(.10,.625,y-.041,y+.041,-.013,.016,.002 if F else 0,11,.97,(1,0,0))
        if M:
            for count in range(2):
                for i in range(5):
                    y=.14+.524*count+.089*i
                    pr([(y-.047,-.013),(y-.037,-.016),(y+.046,.005),(y+.045,.013),(y-.047,-.007)],min(.099*d,.627*d),max(.099*d,.627*d),.001 if F else 0,11,.85+.11*(i%2),axis=0,grain=(1,0,0))
        else:
            line(.1,.625,.092,.54,-.008,.009)
            line(.1,.625,.617,1.07,-.008,.009)
        for y in (.216,.946):
            k.disk(0,0,.016,y-.033,y+.033,12 if F else 6,0,4,axis=1)
            if not M:line(.0,.194,y-.012,y+.012,-.017,-.012,0,8)
            else:pr([(d*u,y+v) for u,v in [(.0,-.012),(.067,-.018),(.166,-.013),(.194,0),(.166,.013),(.067,.018),(.0,.012)]],-.017,-.012,.001 if F else 0,8)
            if M:
                k.disk(d*.070,y,.010,-.020,-.016,8 if F else 5,0,4)
        k.disk(d*.666,.562,.022,-.022,-.012,14 if M else 6,0,4)
        if M:
            for y in (.056,1.11):
                line(.093,.630,y-.005,y+.005,-.016,-.012,.001 if F else 0,4)
                for x in (.058,.666):k.disk(d*x,y,.012,-.019,-.012,8 if F else 5,0,4)
    k.p=k.root

def floor(k):
    # One datum. The engraved panels use a common backing; no raised bands or open bottom.
    F=k.l==0;M=k.l<2;box,pr=k.box,k.prism
    k.group='Bed'
    k.col('COL_Courtyard',(1.5,-.09,1.5),(3,.18,3))
    for n,x,z in [('X',3,0),('Z',0,3),('XZ',3,3)]:
        empty('SOCKET_'+n,(x,0,z),k.root)
    box(0,3,-.18,-.004,0,3,.0,1,(.56,.48,.38))
    k.group='Shore'
    def slab(x0,x1,z0,z1,m=1,c=1,edge=.0035):
        box(x0+.002,x1-.002,-.06,0,z0+.002,z1-.002,edge if F else 0,m,c,grain=(0,0,1))
    def rot(x,z,i):
        for _ in range(i):x,z=3-z,x
        return x,z
    # The concentric border terminates in lapis-and-brass corner fillets.
    for i in range(4):
        def face(poly,m=1,c=1,edge=.003):
            pr([rot(x,z,i) for x,z in poly],-.045,0,edge if F else 0,m,c,axis=1,grain=(0,0,1))
        def tile(x,y,w,h,m=1,c=1,edge=.003):
            face([(x+.002,y+.002),(x+w-.002,y+.002),(x+w-.002,y+h-.002),(x+.002,y+h-.002)],m,c,edge)
        for j in range(4 if M else 1):
            u=.59 if M else 2.36
            tile(.32+u*j,0,u,.32,1,.90+.045*(j%2))
        tile(0,0,.32,.32,1,.96)
        tile(.32,.32,2.324,.036,4 if M else 1,1,.001)
        if M:
            face([(.361,.361),(.728,.361),(.361,.728)],3,1)
            face([(.361,.735),(.735,.361),(.918,.361),(.918,.918),(.361,.918)],1,.96)
            tile(.92,.36,.58,.56,1,.94)
            tile(1.50,.36,.58,.56,1,.88)
        else:
            tile(.36,.36,1.72,.56,1,.93)
    k.group='OrchardKnot'
    # Central 1.16 m square; build around an inlaid octagonal rosette with no coplanar overlay.
    n=24 if M else 8
    def circle(i,r):
        a=2*pi*i/n;return (1.5+r*cos(a),1.5+r*sin(a))
    def sq(i):
        a=2*pi*i/n;r=.578/max(abs(cos(a)),abs(sin(a)))
        return circle(i,r)
    for i in range(n):
        bands=[(.427,.463,4),(.384,.426,3),(.357,.382,4)] if M else [(.357,.463,4)]
        pr([sq(i),sq(i+1),circle(i+1,.466),circle(i,.466)],-.038,0,.0008 if F else 0,1,.98 if i%2 else .93,axis=1,grain=(0,0,1))
        for a,b,m in bands:
            pr([circle(i,a),circle(i+1,a),circle(i+1,b),circle(i,b)],-.024,0,0,m,axis=1,grain=(0,0,1))
        r=.32 if i%3==1 and M else (.12 if M else .20)
        r2=.32 if (i+1)%3==1 and M else (.12 if M else .20)
        pr([circle(i,r),circle(i+1,r2),circle(i+1,.355),circle(i,.355)],-.025,0,0,3,axis=1)
        pr([(1.5,1.5),circle(i,r),circle(i+1,r2)],-.028,0,0,4,axis=1)

if __name__=="__main__":
    ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    levels=range(3)
    if "lod2" in ids:levels=[2];ids.remove("lod2")
    for part in ids or ['WAL-03','WIN-01','FLR-01']:
        for level in levels:
            clear();k=Kit(part,level)
            (win if part=='WIN-01' else floor if part=='FLR-01' else wall)(k)
            k.export()

