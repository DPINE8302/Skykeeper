"""SK-02 generator | Blender 4.3.2 | all authoring in X,Y(up),Z metres.
Run: blender -b -t 2 -noaudio --factory-startup --python Source/build.py -- WAL-02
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
catalogue={1:('Ivory ashlar',0,.31,1.5),3:('Lapis tile',0,.68,.5),4:('Brushed brass',1,.66,.4),5:('Oak',0,.28,2),8:('Bronze',1,.44,.5)}
def material(m):
    name,met,smooth,tile=catalogue[m]
    tag='MAT-%02d'%m
    mat=bpy.data.materials.new(tag+' '+name)
    mat.use_backface_culling=True;mat.use_nodes=True;mat['catalogue']=tag;mat['tile_m']=tile
    ns=mat.node_tree.nodes;lk=mat.node_tree.links.new;p=ns.get('Principled BSDF')
    p.inputs['Metallic'].default_value=met;p.inputs['Roughness'].default_value=1-smooth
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
                    if m==1:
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
    l=k.l;F=l==0;M=l<2;door=k.k=='WAL-02'
    box,pr=k.box,k.prism
    def ash(a,b,y,h,dep=.10,be=.009,c=1):box(a,b,y,h,-dep,dep,be if F else 0,1,c)
    k.group='Bedding'
    if door:
        for x0,x1,y0,y1,id in [(0,.75,0,2.4,'Left'),(2.25,3,0,2.4,'Right'),(0,3,2.4,3.6,'Head')]:
            k.col('COL_'+id,[(x0+x1)/2,(y0+y1)/2,0],[x1-x0,y1-y0,.30])
            ash(x0,x1,y0,min(3.5999,y1),.075,0,(.42,.34,.27))
        empty('SOCKET_Threshold',(1.5,0,0),k.root,clear_xyz=[1.5,2.4,.3])
        empty('SOCKET_Hinge',(.667,0,.248),k.root,open_degrees=100)
    else:
        k.col('COL_Solid',[1.5,1.8,0],[3,3.6,.3])
        ash(0,3,0,3.5999,.075,0,(.42,.34,.27))
    empty('SOCKET_Join_R',(3,0,0),k.root)
    k.group='RunningBond'
    if M:
        for i in range(11):
            y=i*.30
            cuts=[0,.48,1.15,1.96,2.6,3] if i%2==0 else [0,.770,1.55,2.256,3]
            if door:
                if i<8:cuts=[0,.33,.75,2.25,2.67,3] if i%2 else [0,.75,2.25,3]
                elif i==8:cuts=[0,.52,1.50,2.48,3]
            for a,b in zip(cuts,cuts[1:]):
                if door and i<8 and a>=.75 and a<2.25:continue
                var=k.rng.uniform(.76,1)
                colour=(var,var*k.rng.uniform(.95,1),var*k.rng.uniform(.81,1))
                ash(a+.002,b-.002,y+.002,y+.298,k.rng.uniform(.092,.099),k.rng.uniform(.006,.013),colour)
    else:
        if door:
            for a,b in [(0,.75),(2.25,3)]:ash(a+.003,b-.003,.002,2.399)
            ash(.002,2.998,2.401,3.415)
        else:ash(.002,2.998,.002,3.415)
    # Half piers join across the two module boundaries; both sides of the wall are finished.
    k.group='Piers'
    for right in [0,1]:
        def span(a,b):return (3-b,3-a) if right else (a,b)
        for j in range(1,9):
            if M:ash(*span(.003,.167),max(.351,j*.30+.001),(j+1)*.30-.001,.122,.009,k.rng.uniform(.87,.99))
        if not M:ash(*span(.003,.167),.3,2.7,.122)
        for wid,y0,y1,d in [(.218,.001,.292,.15),(.204,.292,.350,.14),(.19,2.70,2.816,.132),(.22,2.816,2.89,.145),(.17,2.89,3.42,.123)]:
            if M or wid in (.218,.22,.17):ash(*span(.003,wid),y0,y1,d,.007)
        if door:
            if M:
                for j in range(1,8):
                    ash(*span(.514,.749),max(.366,j*.3+.001),min(2.249,j*.3+.299),.122,.010,k.rng.uniform(.89,1.0))
            else:ash(*span(.514,.749),.366,2.249,.122)
            for a,b,h,d in [(.0005,.298,.288,.148),(.298,.365,.26,.133),(2.25,2.310,.265,.135),(2.31,2.4,.305,.147)]:
                ash(*span(.75-h,.749),a,b,d,.007)
        if M:ash(*span(.2,.51 if door else 1.50),.001,.235,.113,.012,.96)
    k.group='Cap'
    ash(.001,2.999,3.245,3.306,.112,.004)
    ash(.001,2.999,3.306,3.439,.108,.005)
    if M:
        for j in range(12):
            x=.125+j*.25
            ash(x-.060,x+.060,3.348,3.448,.135,.005)
        for j in range(6):ash(j*.5+.001,j*.5+.499,3.440,3.600,.15,.010)
    else:ash(.001,2.999,3.440,3.600,.15)
    if not door:return
    # Relieving arch over the rectangular aperture. Orchard fanwork excludes the reserved civic split sun.
    k.group='Lunette'
    x=1.5;h=2.4
    def arc(t,r=0):return x+(.75+r)*cos(t),h+(.57+r)*sin(t)
    N=13 if M else 9
    pr([(pt[0],max(h+.001,pt[1])) for pt in (arc(i*pi/(N*2),.015) for i in range(2*N+1))],-.108,.108,0,3,.95)
    for i in range(N):
        a=i*pi/N+.002;b=(i+1)*pi/N-.002
        if i==N//2:continue
        r=.19 if M else .18
        poly=[arc(a),arc(a,r),arc(b,r),arc(b)]
        pr(poly,-.131,.131,.007 if F else 0,1,k.rng.uniform(.9,1.0))
    # Broad, proud spring blocks and faceted central keystone.
    pr([(1.407,2.918),(1.593,2.918),(1.659,3.206),(1.341,3.206)], -.141,.141,.009 if M else 0,1,.99)
    if M:
        for sgn in [-1,1]:
            def trim(poly,dep=.118,col=1,m=4,bevel=0):
                pr([(p[0],max(h+.002,p[1])) for p in poly],sgn*.107,sgn*dep,bevel,m,col)
            for i in range(1,8):
                a=i*pi/8;u=.010*sin(a);v=.010*cos(a)
                p=arc(a,-.017)
                trim([(1.5-u,h+v), (p[0]-u,p[1]+v), (p[0]+u,p[1]-v),(1.5+u,h-v)])
            for i in range(8):
                a=i*pi/8;b=(i+1)*pi/8;mid=(a+b)/2
                p0=arc(a,-.263);p1=arc(b,-.263);p2=arc(mid,-.106)
                for p in (p0,p1):
                    A=I(p);D=I(p2)-A;V=I((-D.y,D.x)).normalized()*.006
                    trim([A+V,A-V,A+D-V,A+D+V],.115,.86)
            for s in [-1,1]:
                def xy(a,b):return (x+s*a,h+b)
                trim([xy(.007,.069),xy(.092,.075),xy(.165,.154),xy(.162,.193),xy(.066,.178)],.127,1,4,.001 if F else 0)
            trim([(x,2.47),(x+.052,2.605),(x,2.69),(x-.052,2.605)],.132)
            trim([(x-.749,h+.001),(x+.749,h+.001),(x+.749,h+.033),(x-.749,h+.033)],.125,.91,4)
    if not M:
        for sign in [-1,1]:
            for i in (1,2,3):
                ax=pi*i/4
                px,py=arc(ax,-.01)
                pr([(x-.021,h+.01),(px-.013,py),(px+.013,py),(x+.021,h+.01)],sign*.106,sign*.116,0,4)
    # A relieved keystone lozenge kept wholly within the 30 cm depth.
    for s in [-1,1]:
        if True:
            pr([(x,2.941),(x-.095,3.056),(x,3.176),(x+.095,3.056)],s*.139,s*.146,0,3)
            pr([(x,2.971),(x-.044,3.059),(x,3.145),(x+.044,3.059)],s*.145,s*.149,0,4)

def door(k):
    l=k.l;F=l==0;M=l<2
    box,pr,kd=k.box,k.prism,k.disk
    x0,x1=.089,1.577
    y0,y1=.012,2.388
    leaf=empty('Hinge_Y',(0,0,0),k.root,action='open after unlatching',angle_deg_y=[0,-100],gltf_axis='+Y')
    latch=empty('Latch_X',(1.36,1.113,.004),leaf,action='retract before opening',slide_x=-.133)
    ring=empty('Pull_Ring',(1.36,1.14,-.075),leaf,action='door pull at rest when swinging',angle_deg_x=[0,20])
    k.col('COL_Leaf',(.833,1.2,-.036),(1.488,2.376,.118),'moving',leaf)
    k.col('COL_Pintle',(-.006,1.2,-.039),(.125,1.96,.129),'static')
    k.col('COL_Keeper',(1.633,1.113,-.035),(.073,.115,.117),'static')
    k.col('TRG_Use',(1.374,1.1,-.04),(.54,.75,.69),'trigger',leaf)
    def stud(x,y,z,sg=1,r=.014,mat=4):
        k.lathe(x,y,[(z-sg*.003,r),(z+sg*.003,r*.93),(z+sg*.007,r*.57)],8 if F else 5,mat)
    def leaflet(x,y,w,h,s,z,b,m):
        poly=[(x,y),(x+s*.25*w,y+.5*h),(x+s*w,y+h),(x+s*.85*w,y+.48*h),(x+s*.5*w,y+.14*h)]
        pr(poly,z,b,0,m)
    def torus(x,y,z,a,b,r,n,N,m):
        vs=[];fs=[]
        for i in range(n):
            t=pi*2*i/n
            for j in range(N):
                u=pi*2*j/N
                vs.append((x+(a+r*cos(u))*cos(t),y+(b+r*cos(u))*sin(t),z+r*sin(u)))
                w=i*N+j;h=((i+1)%n)*N+j
                fs.append([w,h,((i+1)%n)*N+(j+1)%N,i*N+(j+1)%N])
        k.element(vs,fs,0,m,1)
    # Room face hinge pins stand proud of the jamb. Axis coincides with root.
    k.group='Stops'
    for x in [.059,1.605]:
        box(x-.022,x+.022,.003,2.402,-.136,-.073,.003 if M else 0,5,.67)
    box(.039,1.627,2.402,2.456,-.137,-.073,.003 if M else 0,5,.7,(1,0,0))
    k.group='Pintles'
    for y in (.419,1.979):
        k.p=k.root
        pr([(-.057,y-.108),(.001,y-.145),(.054,y-.099),(.054,y+.099),(.001,y+.145),(-.057,y+.108)],-.127,-.088,.004 if F else 0,8)
        for s in [-1,1]:
            t=y+s*.073
            box(-.026,.026,t-.021,t+.021,-.092,.002,.003 if F else 0,8)
            kd(0,0,.025,t-.021,t+.021,12 if M else 6,0,4,axis=1)
        k.lathe(0,0,[(y-.109,.015),(y-.106,.024),(y-.093,.024),(y-.092,.012),
                        (y+.092,.012),(y+.093,.024),(y+.106,.024),(y+.109,.015)] if M else [(y-.106,.018),(y+.106,.018)],12 if F else 7,4,axis=1)
        k.p=leaf
        kd(0,0,.023,y-.05,y+.05,16 if F else 8,.002 if F else 0,8,axis=1)
        box(.008,.17,y-.032,y+.032,-.0105,.007,.003 if F else 0,8)
        if M:
            k.p=k.root
            for s in [-1,1]:stud(0,y+s*.116,-.088,+1,.009)
    # Fixed keeper has a channel through which the bolt translates.
    k.group='Keep'
    k.p=k.root
    box(1.595,1.685,1.052,1.174,-.118,-.081,.004 if F else 0,8)
    for y in [1.081,1.145]:box(1.600,1.672,y-.014,y+.014,-.089,.020,.003 if F else 0,8)
    box(1.600,1.672,1.071,1.155,.016,.024,.002 if F else 0,4)
    k.p=leaf;k.group='Staves'
    # Staggered tight staves over a small half-lap; no light leaks.
    box(x0+.005,x1-.005,y0+.007,y1-.007,-.044,-.031,0,5,.40)
    for j in range(8):
        a=x0+.186*j
        d=k.rng.uniform(-.001,.001)
        colour=k.rng.uniform(.76,1.)
        box(a+.0007,a+.1853,y0,y1,-.065+d,-.012+d,.0048 if M else 0,5,(colour,colour*k.rng.uniform(.88,1),colour*.93))
    k.group='Ledgers'
    for y in [.132,2.268]:
        box(x0+.004,x1-.004,y-.09,y+.09,-.079,-.062,.004 if M else 0,5,.86,(1,0,0))
        box(x0+.004,x1-.004,y-.09,y+.09,-.015,.006,.004 if M else 0,5,.88,(1,0,0))
        if M:
            for s in [-1,1]:
                yb=y+s*.067
                box(x0+.01,x1-.01,yb-.006,yb+.006,-.081,-.078,.0008 if F else 0,4)
            for a in [.16,.833,1.508]:
                stud(a,y,-.079,-1,.013,4);stud(a,y,.006,1,.012,4)
    # Back brace goes from low hinge to high latch side in compression.
    a,b=I((.172,.475)),I((1.492,1.92))
    D=b-a;V=I((-D.y,D.x)).normalized()*.056
    pr([a+V,a-V,b-V,b+V],-.015,.0035,.003 if M else 0,5,.73,grain=(D.x,D.y,0))
    for y in [.419,1.979]:
        box(.092,1.574,y-.074,y+.074,-.014,.002,.004 if M else 0,5,.84,(1,0,0))
        # Forged straps, echoed with a relieved brass spine on the outer face.
        k.group='Straps'
        for sg in [-1,1]:
            z0,z1=(-.062,-.074) if sg<0 else (.000,.009)
            outline=[(.024,y-.044),(.233,y-.044),(.268,y-.031),(.602,y-.025),(.643,y-.045),(.725,y),(.643,y+.045),(.602,y+.025),(.268,y+.031),(.233,y+.044),(.024,y+.044)]
            if sg<0:outline=[(max(.094,x),yy) for x,yy in outline]
            pr(outline,z0,z1,.0024 if F else 0,8)
            if M:
                pr([(.129,y-.016),(.583,y-.010),(.642,y),(.583,y+.010),(.129,y+.016)],z1-sg*.001,z1+sg*.002,0,4)
                for a in (.166,.36,.545):stud(a,y,z1,sg,.013)
                pr([(.61,y),(.643,y+.021),(.676,y),(.643,y-.021)],z1,z1+sg*.003,0,4)
                for x in (1.09,1.49):stud(x,y,.002,1,.012,8)
            if F:
                for s in [-1,1]:
                    leaflet(.363,y+s*.02,.102,s*.078,1,z1-sg*.004,z1,4)
                    leaflet(.363,y+s*.02,.087,s*.061,-1,z1-sg*.004,z1,4)
    k.group='KickPlates'
    if M:
        for a,s in [(.10,1),(1.566,-1)]:
            for h,d in [(.026,1),(2.374,-1)]:
                poly=[(a+s*u,h+d*v) for u,v in [(0,0),(.153,0),(.153,.035),(.08,.056),(.046,.11),(.046,.171),(0,.171)]]
                pr(poly,-.078,-.084,.0015 if F else 0,8)
                stud(a+s*.022,h+d*.029,-.084,-1,.009)
    k.group='Scion'
    # Orchard nursery sign: hand-inlaid sapling, not the civic solar seal.
    if M:
        x=.833;y=1.51
        for s,m,z,sc in [(1,8,-.069,1.),(1,4,-.072,.96),(1,3,-.075,.88)]:
            outline=[(x+u*sc,y+v*sc) for u,v in [(0,.259),(.087,.208),(.174,.066),(.174,-.081),(.123,-.144),(0,-.243),(-.123,-.144),(-.174,-.081),(-.174,.066),(-.087,.208)]]
            pr(outline,z+.006,z,.001 if F else 0,m)
        pr([(x-.008,y-.161),(x-.004,y+.122),(x+.004,y+.122),(x+.008,y-.161)],-.074,-.079,0,4)
        for s in [-1,1]:
            leaflet(x,y-.086,.10,.102,s,-.073,-.079,4)
            leaflet(x,y+.002,.074,.109,s,-.073,-.079,4)
        pr([(x,y+.087),(x-.021,y+.139),(x,y+.17),(x+.021,y+.139)],-.074,-.079,0,4)
    else:pr([(.833,1.767),(1.002,1.51),(.833,1.282),(.664,1.51)],-.060,-.073,0,3)
    # Two guides bridge above the separately movable rectangular bolt.
    k.group='Guides'
    for x in (1.112,1.510):
        for y in (1.085,1.141):box(x-.023,x+.023,y-.010,y+.010,.0-.016,.024,.002 if F else 0,8)
        box(x-.023,x+.023,1.083,1.143,.016,.024,.001 if F else 0,4)
    k.p=latch;k.group='SlidingBolt'
    box(-.325,.315,-.012,.012,-.011,.011,.002 if M else 0,8)
    kd(0,0,.020,.010,.017,14 if F else 7,.001 if F else 0,4)
    if M:box(-.049,.049,-.010,.010,.013,.020,.002 if F else 0,4)
    k.p=leaf;k.group='Escutcheon'
    outline=[(1.36+u,1.14+v) for u,v in [(0,.111),(.068,.037),(.058,-.093),(0,-.138),(-.058,-.093),(-.068,.037)]]
    pr(outline,-.062,-.071,.002 if F else 0,8)
    kd(1.36,1.14,.047,-.070,-.076,16 if F else 8,.001 if F else 0,4)
    kd(1.36,1.14,.024,-.075,-.09,12 if F else 8,.001 if F else 0,8)
    k.p=ring;k.group='Pull'
    torus(0,-.069,-.009,.06,.073,.009,28 if F else (16 if M else 10),10 if F else 6,4)

if __name__=="__main__":
    ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for part in ids or ['WAL-02','DOR-01','WAL-01']:
        for level in range(3):
            clear();k=Kit(part,level)
            (door if part=='DOR-01' else wall)(k)
            k.export()
