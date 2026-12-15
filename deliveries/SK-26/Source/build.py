"""SK-26 generator | Blender 4.3.2 | all authoring in X,Y(up),Z metres.
Run: blender -b -t 2 -noaudio --factory-startup --python Source/build.py -- TRM-02
A passed ID builds only that part. Without an ID both are rebuilt in order.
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
catalogue={2:('Gold limestone',0,.21,2),3:('Lapis tile',0,.68,.5),4:('Brushed brass',1,.66,.4),5:('Oak',0,.28,2),8:('Bronze',1,.44,.5),105:('Oak end cut',0,.28,.5)}
def material(m):
    name,met,smooth,tile=catalogue[m]
    tag='MAT-%02d'%m
    if m==105:tag='MAT-05_End'
    mat=bpy.data.materials.new(tag+' '+name)
    mat.use_backface_culling=True;mat.use_nodes=True;mat['catalogue']=tag.split('_')[0];mat['tile_m']=tile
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
            if m==5 and 105 not in self.mats:self.mats[105]=material(105)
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
                end=m==5 and abs(up.dot(n))>.92
                if end:f.material_index=1
                if abs(up.dot(n))>.94:up=I((1,0,0)) if abs(n.x)<.94 else I((0,1,0))
                u=up.cross(n).normalized();v=n.cross(u).normalized()
                seed=f.verts[0][s];tile=catalogue[105 if end else m][3]
                for loop in f.loops:
                    a=loop.vert.co;rgb=loop.vert[t].copy()
                    loop[uv].uv=(a.dot(u)/tile+seed.x,a.dot(v)/tile+seed.y)
                    if m==2:
                        damp=max(0,-a.z/.30)*(.65+.35*sin(a.x*18+seed.x))
                        rgb.x*=1-.32*damp;rgb.y*=1-.21*damp;rgb.z*=1-.42*damp
                    loop[clr]=tuple(max(.04,min(1.,v)) for v in rgb)+(1.,)
            for layer in [g,t,s]:bm.verts.layers.float_vector.remove(layer)
            mesh=bpy.data.meshes.new(label+'_%02d'%m);bm.to_mesh(mesh);bm.free()
            mesh.materials.append(mat)
            if m==5:mesh.materials.append(self.mats[105])
            mesh.update()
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

S=1.35/2.888
A=math.atan(S);C=cos(A);D=sin(A)
R=sqrt(2.888**2+1.35**2)
# End cut 0.5 mm from centre plane on each side. True overall timber dimension remains 3.60 m.
HI=R-.0005/C;LO=HI-3.60
def rafter(k):
    f=k.l==0;mid=k.l<2;pr=k.prism;box=k.box
    # Root meets catalogue dimensions. The actual stock frame has grain along local +X.
    k.p=empty("Grain_X",(0,0,0),k.root,material='MAT-05',axis='long stock +X mapped to root +Z')
    k.p.rotation_euler.z=-pi/2;k.grain=(1,0,0)
    def local(z,y):return ((z-.112)*C+y*D, y*C-(z-.112)*D)
    # Contact foot Y=3.612 m on the inset pads. Rear notch stops just past the wall.
    seat=-.223
    foot=(LO,(seat-LO*D)/C)
    rear=local(.157,seat)
    end=((.157-.112-.28*D)/C,-.28)
    # Bottom rises at crest for vertical 1 mm total joint. Long grain is not deformed.
    poly=[(LO,0),(HI,0),(HI-S*.28,-.28),end,rear,foot]
    k.group='Birdsmouth'
    pr(poly,-.088,.088,0,5,.97,2,grain=(1,0,0))
    for name,at in [('SOCKET_Seat',(*local(0,seat),0)),('SOCKET_Heel',(*rear,0)),('SOCKET_Crown',(HI,0,0)),('SOCKET_Tail',(LO,0,0))]:
        empty(name,at,k.p)
    # Two convex static proxies in catalogue-root space. No diagonal overfill at birdsmouth.
    def hull(n,xy):
        pts=[(x,h,v) for v,h in xy for x in (-.088,.088)]
        empty(n,(0,0,0),k.root,shape='convex',role='static',xyz=[r for q in pts for r in q])
        k.cols.append(dict(name=n,parent=k.root.name,shape='convex',vertices_xyz=pts,role='static'))
    seam=((.157-.112)/C,0)
    hull("COL_Seat",[(LO,0),seam,rear,foot])
    hull("COL_Stock",[seam,(HI,0),(HI-S*.28,-.28),end])
    # Wrought side straps chase down from each shoulder. The upper bearing stays entirely flush.
    def plates(poly,g,h,m=8,be=.001,tint=1):
        for s in [-1,1]:pr(poly,*sorted((s*g,s*h)),be if f else 0,m,tint)
    def peg(v,h,r):
        n=12 if f else 8 if mid else 5
        for s in (-1,1):
            k.disk(v,h,r,*sorted([s*.093,s*.100]),n,.001 if f else 0,4)
            if f:k.disk(v,h,r*1.41,*sorted([s*.088,s*.095]),n,.001,8,.92)
    k.group='HeelStrap'
    plates([(-.282,-.019),(.174,-.019),(.206,-.058),(.165,-.144),(.041,-.195),(-.136,-.119),(-.246,-.089)],.086,.094)
    peg(-.201,-.057,.018);peg(.117,-.083,.022)
    if mid:
        plates([(-.117,-.078),(-.033,-.033),(.054,-.078),(-.033,-.130)],.093,.096,4)
        plates([(-.089,-.078),(-.033,-.048),(.027,-.078),(-.033,-.111)],.095,.098,3)
        plates([(-.050,-.078),(-.033,-.059),(-.016,-.078),(-.033,-.099)],.097,.099,4,0)
    k.group='CrownIron'
    plates([(HI-.411,-.108),(HI-.357,-.043),(HI-.057,-.043),(HI-.138,-.217),(HI-.326,-.217)],.086,.094)
    peg(HI-.32,-.114,.024);peg(HI-.179,-.124,.018)
    k.group='Bindings'
    for v in [.61,2.362]:
        plates([(v-.042,-.013),(v+.042,-.013),(v+.042,-.246),(v,-.268),(v-.042,-.246)],.086,.094,8,.002)
        peg(v,-.072,.019)
        if mid:peg(v,-.205,.016)
        if f:
            for x in [v-.032,v+.032]:
                plates([(x-.003,-.02),(x+.003,-.02),(x+.003,-.243),(x-.003,-.243)],.093,.096,4,0)
    if mid:
        # Elongated moulded lower chamfers and slender knife-chased shoulder stops.
        k.group='StoppedOvolo'
        for v,w in [(.227,.551),(.674,2.302),(2.422,2.735)]:
            plates([(v,-.204),(v+.072,-.221),(w-.058,-.221),(w,-.202),(w-.032,-.249),(v+.047,-.249)],.087,.094,5,.001,.72)
            if f:
                plates([(v+.046,-.224),(v+.072,-.229),(w-.073,-.229),(w-.046,-.224),(w-.077,-.241),(v+.082,-.241)],.093,.096,5,.001,1)
                for t in [-1,1]:
                    c=v+.061 if t<0 else w-.061
                    plates([(c-.018,-.171),(c,-.147),(c+.018,-.171),(c,-.192)],.087,.091,8,0)
        k.group='CarpentersMark'
        if f:
            for v in (1.375,1.486,1.597):
                plates([(v-.036,-.095),(v-.024,-.082),(v+.033,-.139),(v+.018,-.148)],.087,.090,5,0,.61)
                plates([(v-.025,-.141),(v-.012,-.147),(v+.035,-.105),(v+.023,-.091)],.087,.091,5,0,.64)

def cornice(k):
    f=k.l==0;mid=k.l<2;pr=k.prism;box=k.box
    # Across X; Y=0 is the top of the wall, Z=0 is its centre.
    for tag,at in [('Join',(3,0,0)),('Seat_L',(.75,.012,0)),('Seat_R',(2.25,.012,0)),('Shoe',(1.5,.223,0)),('Field',(0,.235,0))]:
        empty('SOCKET_'+tag,at,k.root)
    k.group='Bed'
    box(0,3,0,.012,-.267,.15,0,2,.83)
    k.col('COL_Bed',(1.5,.006,-.0585),(3,.012,.417))
    # Four uncut top lands, two birdsmouth channels and the king-post shoe.
    lands=[(0,.647,.235),(.853,1.371,.235),(1.371,1.629,.223),(1.629,2.147,.235),(2.353,3,.235)]
    for i,(u,v,cap) in enumerate(lands):
        k.group='Abutment'
        # Continuous limestone shadow bed: upper arris, stepped drip, deep inset, lower return.
        profile=[(.012,.15),(cap,.15),(cap,-.284),(cap-.012,-.2995),(cap-.046,-.2995),(cap-.064,-.274),(cap-.064,-.251),(.05,-.251),(.04,-.268),(.012,-.268)]
        pr(profile,u,v,0,2,k.rng.uniform(.82,1),0)
        k.col('COL_Land_%d'%i,((u+v)/2,(cap+.012)*.5,-.05),(v-u,cap-.012,.40))
        if mid:
            pr([(.141,-.263),(.141,-.249),(.162,-.249),(.162,-.272),(.153,-.272)],u+.001,v-.001,.001 if f else 0,2,1,0)
            pr([(.058,-.258),(.058,-.249),(.136,-.249),(.136,-.259)],u+.002,v-.002,0,3,.87,0)
        else:
            box(u+.002,v-.002,.056,.14,-.255,-.249,0,3,.9)
    k.group='Cavetto'
    # Underhung apron stays 5 mm outside the wall. Negative Y is visible, not buried.
    pr([(-.065,-.191),(-.065,-.155),(.002,-.155),(.002,-.25),(-.016,-.234),(-.032,-.214),(-.046,-.206)],0,3,0,2,.77,0)
    if mid:
        box(0,3,-.016,.009,-.270,-.237,0,2,.92)
        box(0,3,-.044,-.028,-.232,-.207,0,2,1.)
    k.group='Dentils'
    # Balanced pitches either side of the two keyways. Blue is visible in shade, never a painted join.
    xs=[.125,.334,.543,.964,1.177,1.50,1.823,2.036,2.457,2.666,2.875] if mid else [.165,.482,1.053,1.5,1.947,2.518,2.835]
    for j,x in enumerate(xs):
        w=.060 if mid else .076
        if x==1.50:w=.105
        pr([(.042,-.252),(.042,-.278),(.066,-.294),(.137,-.294),(.151,-.281),(.149,-.248)],x-w,x+w,.004 if f else 0,2,k.rng.uniform(.86,1.),0)
        if x==1.50 or mid and j%2==0:
            u=.084 if x==1.50 else .036
            for w,y,z,m in [(u,.049,-.296,4),(.81*u,.040,-.298,3),(.36*u,.024,-.300,4)]:
                pr([(x-w,.095),(x,.095+y),(x+w,.095),(x,.095-y)],z,z+.003,0,m)
        elif f:
            for d in (-.021,.021):
                pr([(x+d-.006,.067),(x+d+.006,.067),(x+d+.006,.126),(x+d-.006,.126)],-.295,-.293,0,2,.67)
    if f:
        k.group='QuarryLines'
        for u,v,cap in lands:
            for j in range(max(1,int((v-u)*14))):
                x=k.rng.uniform(u+.049,v-.049);w=k.rng.uniform(.009,.032);y=cap-k.rng.uniform(.024,.038)
                pr([(x-w,y),(x+.006,y-.003),(x+w,y+.001),(x,y+.004)],-.3000,-.299,0,2,.64)

    # Removable blind stones seal the empty pockets on a gable return. Disable this
    # entire child, including colliders, when rafter pairs and the truss are fitted.
    k.p=empty('OPT_BlindSlots',(0,0,0),k.root,enabled_on='gable return',disable_on='rafter and truss eave')
    k.group='BlindInfill'
    for j,x in enumerate((.75,2.25)):
        u=x-.10225;v=x+.10225
        pr([(.012,.15),(.235,.15),(.235,-.284),(.223,-.2995),(.189,-.2995),(.171,-.274),(.171,-.251),(.05,-.251),(.04,-.268),(.012,-.268)],u,v,0,2,.95,0)
        k.col('COL_Blind_%d'%j,(x,.1235,-.05),(.2045,.223,.40),parent=k.p)
        box(u+.001,v-.001,.052,.142,-.259,-.249,0,3,.86)
        if mid:
            pr([(.141,-.263),(.141,-.249),(.162,-.249),(.162,-.272),(.153,-.272)],u+.001,v-.001,.001 if f else 0,2,1,0)
        for span,r,z,m in [(.071,.043,-.264,4),(.059,.034,-.267,3),(.026,.022,-.270,4)]:
            pr([(x-span,.095),(x,.095+r),(x+span,.095),(x,.095-r)],z,z+.006,0,m)
    k.group='BlindCap'
    pr([(.223,.15),(.235,.15),(.235,-.284),(.223,-.296)],1.37175,1.62825,0,2,.95,0)
    k.col('COL_Blind_Shoe',(1.50,.229,-.05),(.2565,.012,.40),parent=k.p)
    k.p=k.root

if __name__=="__main__":
    ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    parts={'TRM-02':cornice,'TRS-02':rafter}
    for part in ids or list(parts):
        for l in range(3):
            clear();k=Kit(part,l);parts[part](k);k.export()
