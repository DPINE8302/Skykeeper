"""SK-38 generator | Blender 4.3.2 | all authoring in X,Y(up),Z metres.
Run: blender -b -t 2 -noaudio --factory-startup --python Source/build.py -- DOR-02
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
catalogue={1:('Ivory ashlar',0,.31,1.5),2:('Gold limestone',0,.21,2),3:('Lapis tile',0,.68,.5),4:('Brushed brass',1,.66,.4),5:('Oak',0,.28,2),7:('Pine',0,.26,1.5),8:('Bronze',1,.44,.5),105:('Oak end cut',0,.28,.5)}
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
                    if m==7 and abs(f.verts[0][g].normalized().dot(n))>.92:
                        rgb=I((rgb.x*.68,rgb.y*.80,rgb.z*.96))
                    loop[uv].uv=(a.dot(u)/tile+seed.x,a.dot(v)/tile+seed.y)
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

# Signed helpers maintain coherent normals by rebuilding each closed solid.
def ring(k,x,y,z,r,t,m,sy=1.,axis=2):
    a,b=[(20,7),(12,5),(8,4)][k.l]
    vs=[];fs=[]
    for i in range(a):
        p=2*pi*i/a
        for j in range(b):
            q=2*pi*j/b;u=(r+t*cos(q))*cos(p);v=(r+t*cos(q))*sin(p)*sy;w=t*sin(q)
            vs.append((x+u,y+v,z+w) if axis==2 else (x+w,y+v,z+u))
            p0=i*b+j;p1=(i+1)%a*b+j;p2=(i+1)%a*b+(j+1)%b;p3=i*b+(j+1)%b;fs.append([p0,p1,p2,p3])
    k.element(vs,fs,0,m,1)
def sleeve(k,y0,y1,ri,ro):
    n=[18,12,6][k.l]
    vs=[(r*cos(2*pi*i/n),y,r*sin(2*pi*i/n)) for y,r in [(y0,ri),(y1,ri),(y1,ro),(y0,ro)] for i in range(n)]
    fs=[[j*n+i,j*n+(i+1)%n,((j+1)%4)*n+(i+1)%n,((j+1)%4)*n+i] for j in range(4) for i in range(n)]
    k.element(vs,fs,0,4,1)
def guide(k,xa,xb,y):
    k.group='BoltEye'
    for sign in [-1,1]:
        v=y+sign*.020
        k.box(xa,xb,v-.006,v+.006,-.005,.024,0,8)
    k.box(xa,xb,y-.022,y+.022,.021,.027,.001 if k.l==0 else 0,4)
def shoe(k,x,y,z,r,m=4,sg=-1):
    f=k.l==0;segments=[12,8,5][k.l]
    k.lathe(x,y,[(z,r),(z+sg*.007,r*.88),(z+sg*.011,r*.38)] if f else [(z,r),(z+sg*.009,r*.58)],segments,m)
def latch(k,twin):
    # X-only bolt; the timber and ceramic leaves use different keepers and throw.
    y=.874 if twin else .93
    parent=k.p
    x0,x1,throw,knob=(.578,.960,-.138,.612) if twin else (-.016,.342,.111,.246)
    bar=empty('Latch_X',(0,0,0),parent,slide_x=throw,release_before_use=True)
    k.p=bar;k.group='SlidingBolt'
    k.box(x0,x1,y-.010,y+.010,.009,.018,.0018 if k.l==0 else 0,8)
    k.box(knob-.012,knob+.012,y-.055,y+.026,.015,.026,.002 if k.l==0 else 0,4)
    if k.l<2:k.disk(knob,y-.042,.016,.023,.028,10,0,4)
    k.col('COL_Bolt',((x0+x1)*.5,y,.0135),(x1-x0,.020,.009),'moving',bar)
    empty('SOCKET_Clasp',(knob,y-.02,.028),bar)
    k.p=parent;guide(k,.742 if twin else .135,.775 if twin else .166,y)
def datum(k):
    empty('SOCKET_Threshold',(.833,0,-.248),k.root,clear_m=[1.50,2.40])
    empty('SOCKET_Jamb',(0,0,0),k.root,align_to='WAL-02/SOCKET_Hinge')
    k.root['reference']='WAL-02/SOCKET_Hinge'

def blue(k):
    f=k.l==0;mid=k.l<2;box=k.box;pr=k.prism
    datum(k)
    for s,label in [(1,'L'),(-1,'R')]:
        o=0. if s==1 else 1.666
        k.p=k.root;k.group='Pintles'+label
        for h in [.36,2.04]:
            for side in [-1,1]:
                y=h+.086*side
                box(o-.044,o+.044,y-.023,y+.023,-.101,.012,.004 if f else 0,8)
                if mid:k.lathe(o,0,[(y-.026,.024),(y,.029),(y+.026,.025)],12,4,1,1)
            k.lathe(o,0,[(h-.101,.011),(h+.101,.011)],[16,10,6][k.l],8,1,1)
        k.col('COL_Pivot_'+label,(o,1.2,-.045),(.090,1.90,.118))
        pivot=empty('Hinge_'+label+'_Y',(o,0,0),k.root,angle_deg_y=[0,-100*s],opens_into='+Z')
        k.p=pivot
        def tile(a,b,y,z,c,d,bev=0,mat=3,tint=1):
            box(*sorted([a*s,b*s]),y,z,c,d,bev,mat,tint)
        def plate(poly,z0,z1,m=4,t=1,b=0):
            pr([(s*x,y) for x,y in poly],z0,z1,b,m,t)
        k.col('COL_Leaf_'+label,(s*.457,1.20,-.032),(.740,2.38,.120),'moving',pivot)
        k.col('TRG_Use_'+label,(s*.666,1.1,-.032),(.39,.65,.59),'trigger',pivot)
        k.group='Rebate'+label
        tile(.089,.826,.012,2.388,-.035,-.009,.003 if mid else 0,3,.53)
        k.group='Cobalt'+label
        a,b=.089,.826
        for sign in ([-1,1] if mid else [-1]):
            z0,z1=(-.043,-.032) if sign==-1 else (-.012,-.001)
            n=5 if f else 4 if mid else 2
            for i in range(n):
                x=a+(b-a)*i/n;w=(b-a)/n
                cuts=[.013,.232,.612,1.538,1.822,2.177,2.387] if f else [.013,2.387]
                for j,(p,q) in enumerate(zip(cuts,cuts[1:])):
                    shade=(.77,.91,1.,.78,.89,.72)[j] if f else k.rng.uniform(.82,1.)
                    tile(x+.001,x+w-.001,p+.001,q-.001,z0,z1,.002 if f else 0,3,(shade*.85,shade*k.rng.uniform(.84,1.),shade))
            if mid:
                for x in [.091,.811]:tile(x,x+.013,.03,2.37,z0-.002,z1+.002,0,8,.87)
                for h in [.069,.233,1.824,2.175,2.328]:
                    tile(.096,.82,h-.004,h+.004,z0-.002,z1+.002,0,4)
        k.group='SunArc'+label
        # Narrow broken band echoes the harbour's rising tide. No repeated sun badge.
        if mid:
            for inner,outer in [(.510,.526),(.646,.652)]:
                for i in range(9):
                    def arc(u,r):return .833-r*cos(u),1.539+r*sin(u)
                    p=i*.171+.003;q=(i+1)*.171-.003
                    plate([arc(p,inner),arc(q,inner),arc(q,outer),arc(p,outer)],-.050,-.042)
            for i in range(9):
                a=.086+i*.171
                def point(t,r):return .833-r*cos(t),1.539+r*sin(t)
                plate([point(a,.549),point(a+.034,.588),point(a,.627),point(a-.034,.588)],-.053,-.041)
            for h in [.493]:
                for i in range(4):
                    x=.119+.17*i
                    plate([(x,h),(x+.076,h+.049),(x+.152,h),(x+.076,h+.029)],-.050,-.042)
        k.group='Tie'+label
        for h in [.36,2.04]:
            sleeve(k,h-.060,h+.060,.013,.024)
            tile(.020,.20,h-.034,h+.034,-.009,.003,.002 if f else 0,4)
            plate([(.101,h-.041),(.36,h-.041),(.409,h),(.36,h+.041),(.101,h+.041)],-.056,-.042,4,1,.002 if f else 0)
            if mid:
                for x in [.145,.252,.354]:shoe(k,s*x,h,-.056,.014,8)
                if f:
                    for x in [.178,.309]:shoe(k,s*x,h,.001,.013,4,1)
        k.group='Rings'+label
        x=s*.662;y=1.184
        # External pull hangs on a half-shell boss; internal pull is kept clear of the crossbolt.
        for face in [-1,1]:
            z=-.081 if face==-1 else .018
            if face==-1:a,b=-.083,-.042
            else:a,b=-.003,.019
            k.disk(x,y,.025,a,b,[14,10,6][k.l],0,8)
            if mid:
                z0,z1=(-.052,-.041) if face==-1 else (-.003,.006)
                plate([(.605,y),(.662,y+.080),(.719,y),(.662,y-.080)],z0,z1,4,1,.003 if f else 0)
                k.disk(x,y,.034,z0-.001,z1+.001,12,.002 if f else 0,4)
            ring(k,x,y-.065,z,.062,.010,4,1.11)
            empty('SOCKET_Pull_'+label+('_Out' if face==-1 else '_In'),(x,y-.133,z),pivot)
        if s==1:latch(k,True)
        else:guide(k,-.775,-.742,.874)

def pine(k):
    f=k.l==0;mid=k.l<2;box=k.box;pr=k.prism
    datum(k)
    # Track and keeper mounted on wall; lower lip remains entirely clear.
    k.group='Track';rail=(.021,3.185)
    box(*rail,2.407,2.445,-.027,.011,.003 if f else 0,8)
    if mid:
        box(*rail,2.433,2.445,-.029,.013,0,4)
        box(*rail,2.583,2.596,-.028,.011,.003 if f else 0,8)
    for i,x in enumerate([.063,.768,1.566,2.341,3.142] if mid else [.063,1.566,3.142]):
        box(x-.031,x+.031,2.415,2.604,-.107,-.054,.004 if f else 0,8,.88)
        for y in [2.418,2.592] if mid else [2.418]:
            box(x-.022,x+.022,y-.010,y+.010,-.068,-.016,.003 if f else 0,8)
        if f:shoe(k,x,2.599,-.054,.012,4,1)
    for x in [.046,3.159]:box(x-.021,x+.021,2.415,2.585,-.034,.016,.004 if f else 0,4)
    k.col('COL_Track',(1.603,2.505,-.045),(3.164,.20,.133))
    k.group='Keeper'
    box(-.029,.051,.848,1.010,-.106,.005,.005 if f else 0,8)
    guide(k,.004,.038,.930)
    k.col('COL_Stop',(.011,.929,-.039),(.08,.165,.136))
    carr=empty('Slide_X',(0,0,0),k.root,slide_x=1.532,travel='positive X, do not rotate')
    k.p=carr
    k.col('COL_Leaf',(.833,1.20,-.032),(1.492,2.38,.12),'moving',carr)
    k.col('TRG_Use',(.182,1.10,-.031),(.46,.66,.60),'trigger',carr)
    k.col('COL_Hanger',(.833,2.5,-.003),(1.33,.212,.071),'moving',carr)
    k.group='Staves'
    box(.091,1.575,.014,2.386,-.031,-.015,0,7,.63)
    # Vent scores in the split lower blocks; no pass-through or lip.
    n=9 if mid else 5
    for i in range(n):
        a=.088+i*1.49/n;b=a+1.49/n
        box(a+.001,b-.001,.012,2.388,-.043,-.002,.003 if mid else 0,7,k.rng.uniform(.74,1))
        if f:
            for q in [-1,1]:
                x=(a+b)/2+q*.037
                h=k.rng.uniform(.35,1.52)
                pr([(x-.0014,h),(x+.0014,h+.022),(x,h+.078)],-.044,-.042,0,7,.51)
    k.group='Trussed'
    # Two real opposing diagonals, grain follows the brace axes.
    for face in ([-1,1] if mid else [-1]):
        z0,z1=(-.064,-.042) if face==-1 else (-.003,.006)
        for h in [.184,1.003,2.195]:
            box(.09,1.576,h-.062,h+.062,z0,z1,.0027 if f else 0,7,.82,(1,0,0))
            if mid:
                for x in [.133,.489,.831,1.184,1.532]:
                    shoe(k,x,h,z0 if face==-1 else z1,.015,8,face)
        for a,b,x,u in [(.246,.941,.139,1.527),(1.065,2.133,1.527,.139)]:
            w=.053;z=z0 if face==-1 else z1
            pr([(x-w,a),(x+w,a),(u+w,b),(u-w,b)],z0,z1,.0027 if f else 0,7,.91,2,(u-x,b-a,0))
            if f:
                for frac in [.083,.920]:shoe(k,x+frac*(u-x),a+frac*(b-a),z,.016,8,face)
    k.group='Sacks'
    # Grain tally: three emergent seed stalks, facing the working yard.
    if mid:
        for i in range(3):
            x=.618+i*.165;h=1.296-.047*abs(i-1)
            box(x-.005,x+.005,h-.108,h+.063,-.049,-.042,0,8)
            for sign in [-1,1]:
                for j in range(3):
                    y=h-.044+.046*j
                    pr([(x,y),(x+.016*sign,y+.042),(x+.048*sign,y+.06),(x+.036*sign,y+.021)],-.053,-.042,.002 if f else 0,4)
    k.group='Grip'
    # Tall pull on each face of trailing stile, regardless of camera distance.
    for face in [-1,1]:
        x=.215
        z0,z1,zc=(-.083,-.043,-.082) if face==-1 else (-.003,.020,.019)
        for h in [1.124,1.367]:
            k.disk(x,h,.031,z0,z1,12 if f else 8 if mid else 5,.003 if f else 0,8)
        k.lathe(x,zc,[(1.112,.009),(1.153,.009),(1.165,.007),(1.327,.007),(1.345,.009),(1.379,.009)] if f else [(1.114,.009),(1.376,.009)],12 if f else 8 if mid else 5,4,1,1)
        empty('SOCKET_Pull_'+('Out' if face==-1 else 'In'),(x,1.245,zc),carr)
    for x,label in [(.240,'A'),(1.426,'B')]:
        k.group='Hanger'
        box(x-.035,x+.035,2.142,2.512,.019,.030,.003 if f else 0,8)
        box(x-.027,x+.027,2.149,2.369,-.008,.023,.003 if f else 0,8)
        if mid:
            for h in [2.191,2.313]:shoe(k,x,h,.027,.017,4,1)
        radius=.0625
        wheel=empty('Wheel_'+label+'_Z',(x,2.5075,-.008),carr,radius=radius,angle_deg_z=-math.degrees(1.532/radius))
        k.p=wheel;k.group='Tread'+label
        k.lathe(0,0,[(-.014,.059),(-.011,radius),(.011,radius),(.014,.059)] if mid else [(-.014,radius),(.014,radius)],[24,16,10][k.l],4)
        k.disk(0,0,.017,-.020,.04,14 if f else 8,0,8)
        if mid:
            for i in range(5):
                a=2*pi*i/5
                k.disk(.040*cos(a),.040*sin(a),.009,-.015,.015,8,0,8)
        k.p=carr
    latch(k,False)

if __name__=="__main__":
    ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    parts={'DOR-02':blue,'DOR-03':pine}
    for part in ids or list(parts):
        for l in range(3):
            clear();k=Kit(part,l);parts[part](k);k.export()
