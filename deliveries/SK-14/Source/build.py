"""SK-14 generator | Blender 4.3.2 | all authoring in X,Y(up),Z metres.
Run: blender -b -t 2 -noaudio --factory-startup --python Source/build.py -- ROF-01
A passed ID builds only that part. Without an ID all four are rebuilt in order.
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
catalogue={1:('Ivory ashlar',0,.31,1.5),3:('Lapis tile',0,.68,.5),4:('Brushed brass',1,.66,.4),6:('Terracotta',0,.29,1),32:('Plaster',0,.20,2)}
def material(m):
    name,met,smooth,tile=catalogue[m]
    tag='MAT-%02d'%m
    mat=bpy.data.materials.new(tag+' '+name)
    mat.use_backface_culling=True;mat.use_nodes=True;mat['catalogue']=tag;mat['tile_m']=tile
    ns=mat.node_tree.nodes;lk=mat.node_tree.links.new;p=ns.get('Principled BSDF')
    p.inputs['Metallic'].default_value=met;p.inputs['Roughness'].default_value=1-smooth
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
        self.root=empty(k,(0,0,0),asset_id=k,lod=l,unit='metre',axis='Y up; bearing in metres')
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
                    loop[uv].uv=(a.dot(u)/tile+seed.x,a.dot(v)/tile+seed.y)
                    if m==32:
                        damp=max(0,1-a.z/.54)*(.65+.35*sin(a.x*18+seed.x))
                        rgb.x*=1-.32*damp;rgb.y*=1-.21*damp;rgb.z*=1-.42*damp
                    loop[clr]=tuple(max(.04,min(1.,v)) for v in rgb)+(1.,)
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

# A 3.00 m run with a 1.50 m overall envelope including the 150 mm crest.
S=.45
def hull(k,n,pts):
    o=empty(n,(0,0,0),k.root,shape="convex",role="static",xyz=[v for p in pts for v in p])
    k.cols.append(dict(name=n,parent=k.root.name,shape="convex",vertices_xyz=pts,role='static'))
def field(k):
    l=k.l;F=l==0;M=l<2;pr=k.prism;box=k.box
    k.group="KilnBed"
    # Entire closed field including the eave seat. Two return lips meet at the ridge.
    pr([(0,0),(0,.112),(1.35,3),(.055+S*3,3),(.055,0)],0,3,0,6,(.56,.52,.49),0,grain=(0,S,1))
    # Above profile: first pair is y,z. Explicit .112 m flat heel.
    pr([(1.405,3),(1.403,2.926),(1.459,2.950),(1.500,3)],0,3,0,6,.68,0)
    # Bond the upstand to the profile beneath without a rain slot.
    pr([(1.355,2.917),(1.386,2.917),(1.457,2.96),(1.477,3),(1.391,3)],0,3,0,6,.82,0)
    empty('SOCKET_Ridge',(0,1.315,3),k.root,run=3.,rise=1.35,pitch=math.degrees(math.atan(S)))
    empty('SOCKET_Side',(3,0,0),k.root)
    hull(k,'COL_Pitch',[(x,y,z) for x in [0,3] for y,z in [(0,0),(0,.112),(1.35,3),(1.5,3),(.15,0)]])
    k.group='Pantiles';count=10
    # Each barrel is lofted separately. The concealed backs taper under the following course.
    def shell(x,w,a,b,row):
        n=(7 if F else 5 if M else 4)
        t0=max(x,0);t1=min(x+w,3)
        if t1-t0<.01:return
        if t1-t0<w-.001:n=max(3,n//2)
        def band(z,drop,shrink):
            pts=[]
            for i in range(n+1):
                u=t0+.001+shrink+(t1-t0-.002-2*shrink)*i/n
                f=(u-x)/w*2-1
                h=.071+sqrt(max(0,1-f*f))*.076-drop
                pts.append((u,h+S*z,z))
            return pts+[(u,v-.020,d) for u,v,d in pts[::-1]]
        if F:sections=[band(a,.004,.003),band(a+.012,0,0),band(a+.056,.005,0),band(b,.026 if row<6 else .019,0)]
        elif M:sections=[band(a,.0,0),band(b,.021,0)]
        else:sections=[band(a,0,0),band(b,.018,0)]
        vs=[v for sl in sections for v in sl];q=len(sections[0])
        fs=[list(range(q)),list(range(len(vs)-q,len(vs)))[::-1]]
        fs+=[[j*q+i,j*q+(i+1)%q,(j+1)*q+(i+1)%q,(j+1)*q+i] for j in range(len(sections)-1) for i in range(q)]
        tint=k.rng.uniform(.70,.99)
        k.element(vs,fs,0,6,(tint,tint*k.rng.uniform(.86,1.01),tint*.97),(0,S,1))
    for j in range(7 if M else 1):
        for i in range(-1 if j%2 else 0,10):
            shell((i+.5*(j%2))*.3,.30,j*.40,min(2.804,(j+1)*.4+.027) if M else 2.804,j)
    if M:
        # Scalloped noses have a recessed slip band. Shadowed returns close the offset-course slots.
        for j in range(1,7):
            z=.40*j
            pr([(.039+S*z,z+.001),(.076+S*z,z+.001),(.109+S*z,z+.073),(.064+S*z,z+.073)],.004,2.996,0,6,(.51,.39,.32),0)
    # Slightly darker clay ferrules mark each exposed nose; the edge remains within 3 m.
    if F:
        k.group='ToeFolds'
        for i in range(10):
            x=.15+i*.3
            for a in [-1,1]:
                pr([(x+a*.135,.082),(x+a*.137,.073),(x+a*.109,.080),(x+a*.083,.098)],.0005,.031,.001,6,.71)
    if l==2:
        for j in range(1,7):
            z=j*.4
            pr([(S*z+.046,z),(S*z+.115,z),(S*z+.113,z+.022),(S*z+.045,z+.022)],.004,2.996,0,6,.72,0)
def ridge(k):
    l=k.l;F=l==0;M=l<2;pr=k.prism
    k.group='Bed'
    for s in (-1,1):
        pr([(0,.20*s),(.060,.20*s),(.071,.17*s),(.007,.17*s)],0,3,0,6,.77,0)
    k.col('COL_Ridge',(1.5,.125,0),(3,.25,.40))
    empty("SOCKET_Next",(3,0,0),k.root)
    n=18 if F else 10 if M else 6
    def arc(r,h,N=n):
        return [(.048+h*sin(pi*i/N),r*cos(pi*i/N)) for i in range(N+1)]
    # Continuous inward bell skin above the projecting seam, then six overlapping hoods.
    pr(arc(.190,.176)+arc(.167,.157)[::-1],0,3,0,6,.65,0)
    k.group='Rolls'
    for j in range(6):
        a=j*.5
        pr(arc(.195,.187)+arc(.185,.166)[::-1],a+.002,a+.498,.0025 if F else 0,6,k.rng.uniform(.73,.99),0)
        pr(arc(.20,.202264 if F else .202)+arc(.190,.174)[::-1],a,a+.049,.003 if F else 0,6,.93,0)
        if M:
            pr(arc(.20,.198)+arc(.189,.174)[::-1],a+.048,a+.063,0,6,.68,0)
    # Solid round terminal bells close end-on views. No extra ridge length at an X repeat.
    k.group='Crests'
    for side in [0,1]:
        def span(a,b):return (3-b,3-a) if side else (a,b)
        pr(arc(.185,.179)+[(.02,-.18),(.02,.18)],*span(.006,.020),0,6,.87,0)
        if M and side==1:
            k.disk(.123,0,.074,*span(.003,.010),18,0,4,axis=0)
            k.disk(.123,0,.058,*span(.001,.005),16,0,3,axis=0)
            pr([(.079,0),(.123,.026),(.167,0),(.123,-.026)],*span(0,.003),0,4,1,0)
            for s in [-1,1]:
                k.disk(.083,.111*s,.014,*span(.002,.008),10,0,4,axis=0)
def gable(k):
    l=k.l;F=l==0;M=l<2;pr=k.prism;box=k.box
    k.group='Lime'
    pr([(0,0),(3,0),(3,1.375),(0,.025)],-.1249,.1249,0,32,1)
    # The central chase receives the verge. An exposed stone fillet at each side closes the tile edge.
    for s in [-1,1]:
        a,b=sorted([.1249*s,.146*s])
        pr([(0,0),(3,1.35),(3,1.50),(0,.15)],a,b,0,32,.97)
    hull(k,'COL_Gable',[(x,y,z) for x,y in [(0,0),(3,0),(3,1.5),(0,.15)] for z in [-.15,.15]])
    empty('SOCKET_Verge',(.126,.025+.126*S,0),k.root,angle_deg_Z=math.degrees(math.atan(S)))
    empty('SOCKET_Apex',(3,1.50,0),k.root)
    k.group='Coping'
    for u,v in [(0,.126),(2.86175,3)]:
        pr([(u,.016+u*S),(v,.016+v*S),(v,.149+v*S),(u,.149+u*S)],-.126,.126,0,6 if u>1 else 1,.91)
    # Faces are stepped back from y = .15 + .45x. Seat the ornamental skin within the total depth.
    k.group='Dress'
    for s in [-1,1]:
        def span(a,b):return tuple(sorted([a*s,b*s]))
        for j in range(6 if M else 2):
            w=3/(6 if M else 2);u=j*w+.003;v=(j+1)*w-.003
            pr([(u,.005+S*u),(v,.005+S*v),(v,.135+S*v),(u,.135+S*u)],*span(.130,.15),.002 if F else 0,1,k.rng.uniform(.84,.996))
        if M:
            for j in range(5):
                x=.50+.5*j
                box(x+.003,x+.497,.002,.115,*span(.122,.15),.003 if F else 0,1,k.rng.uniform(.87,.97))
            pr([(.48,.161),(2.944,.161),(2.944,1.244)],*span(.119,.127),0,32,1)
            # A scion medallion set into the lime-plaster triangle.
            for j in range(5):
                x=1.88+.192*j
                u=x-.084;v=x+.084
                pr([(u,.45*u-.073),(v,.45*v-.073),(v,.45*v-.055),(u,.45*u-.055)],*span(.124,.148),0,3)
        x=2.25;y=.54
        k.group='Scion'
        k.disk(x,y,.321,*span(.121,.137),32 if F else 16 if M else 10,0,1)
        k.disk(x,y,.268,*span(.134,.141),32 if F else 16 if M else 10,0,4)
        k.disk(x,y,.241,*span(.139,.145),32 if F else 16 if M else 10,0,3)
        if M:
            def sprout(points):
                pr([(x+a,y+b) for a,b in points],*span(.144,.150),0,4)
            sprout([(-.008,-.18),(.008,-.18),(.009,.117),(-.009,.117)])
            sprout([(0,.084),(.052,.14),(0,.204),(-.052,.14)])
            for d in [-1,1]:
                for j in range(2):
                    h=.09*j-.099
                    sprout([(0,h),(.084*d,h+.012),(.159*d,h+.091),(.071*d,h+.079)])
            if F:
                for j in range(8):
                    a=pi*j/4;k.disk(x+.288*cos(a),y+.288*sin(a),.011,*span(.134,.146),8,0,4)
        else:pr([(x-.16,y),(x,y-.184),(x+.16,y),(x,y+.184)],*span(.142,.150),0,4)
        if M:
            # Twin end faces meet along X=3. Their halves create one set-in plumb key.
            pr([(2.834,1.042),(2.998,.911),(2.998,1.302),(2.834,1.180)],*span(.123,.139),0,1)
            pr([(2.862,1.084),(2.999,.963),(2.999,1.254),(2.862,1.142)],*span(.137,.144),0,4)
            pr([(2.886,1.112),(2.998,.994),(2.998,1.222)],*span(.143,.149),0,3)
            pr([(2.949,1.112),(2.999,1.043),(2.999,1.168)],*span(.147,.15),0,4)
        k.group='Dress'
def verge(k):
    l=k.l;F=l==0;M=l<2;pr=k.prism
    k.group='Crown'
    k.col("COL_Verge",(1.5,.125,0),(3,.25,.25))
    empty("SOCKET_Upper",(3,0,0),k.root)
    def curve(w,h,n):
        return [(.084+h*sin(pi*i/n),w*cos(pi*i/n)) for i in range(n+1)]
    n=12 if F else 8 if M else 4
    # Plain continuous bed under the scalloped verge. Local X points upslope.
    pr([(.0,-.121),(.0,.121),(.083,.121),(.124,.085),(.155,0),(.124,-.085),(.083,-.121)],.009 if M else 0,3,0,6,.74,0)
    pr(curve(.112,.124,n)+[(.035,-.112),(.035,.112)],.009 if M else 0,3,0,6,.83,0)
    k.group='Vitrified'
    for j in range(8):
        a=j*.375
        pr(curve(.122,.149,n)+curve(.105,.113,n)[::-1],a+.002,a+.374,.003 if F else 0,6,k.rng.uniform(.68,.99),0)
        pr(curve(.125,.166518 if F else .166,n)+curve(.113,.125,n)[::-1],a,a+.045,.003 if F else 0,6,.96,0)
        if M:
            pr(curve(.125,.158,n)+curve(.111,.128,n)[::-1],a+.045,a+.056,0,6,.64,0)
            for sg in [-1,1]:
                u,v=sorted([sg*.10,sg*.124])
                pr([(.045,u),(.045,v),(.085,v),(.085,u)],a+.001,a+.370,.003 if F else 0,6,.89,0)
    if M:
        k.group='Finial'
        for a,b in [(.005,.010)]:
            d=-1 if a<1 else 1
            k.disk(.099,0.,.079,a,b,20,0,4,axis=0)
            k.disk(.099,0.,.061,a+d*.003,b+d*.003,18,0,3,axis=0)
            pr([(.049,0),(.097,-.029),(.149,0),(.097,.029)],a+d*.005,b+d*.005,0,4,1,0)

if __name__=="__main__":
    ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    parts={'ROF-01':field,'ROF-02':ridge,'ROF-06':gable,'ROF-07':verge}
    for part in ids or list(parts):
        for l in range(3):
            clear();k=Kit(part,l);parts[part](k);k.export()
