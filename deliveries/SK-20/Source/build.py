"""SK-20 generator | Blender 4.3.2 | all authoring in X,Y(up),Z metres.
Run: blender -b -t 2 -noaudio --factory-startup --python Source/build.py -- TRM-01
A passed ID builds only that part. Without an ID all two are rebuilt in order.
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

def plinth(k):
    f=k.l==0;mid=k.l<2;box=k.box;pr=k.prism
    k.group='Seat'
    # Left end at upper pavement datum. Inside shelf receives the actual 180 mm floor.
    k.col('COL_Footing',(1.5,-.24,0),(3,.12,.45))
    k.col('COL_Crown',(1.5,-.09,-.106),(3,.18,.212))
    empty('SOCKET_Join',(3,0,0),k.root)
    empty('SOCKET_Floor',(0,-.18,0),k.root)
    empty('SOCKET_Wall',(0,0,0),k.root)
    empty('SOCKET_Load',(1.5,-.30,0),k.root)
    # Masonry heart behind the carved face. A single continuous back seals repeating joints.
    pr([(-.30,-.164),(-.30,.189),(-.18,.189),(-.18,0),(0,0),(0,-.159),(-.09,-.159),(-.109,-.164)],0,3,0,2,(.57,.53,.5),0)
    k.group='GoldLimestone'
    for j in range(6 if mid else 3):
        w=.5 if mid else 1.;u=j*w+.001;v=(j+1)*w-.001
        tint=k.rng.uniform(.85,.99)
        def head(poly,c=1,edge=.004):
            pr(poly,u,v,edge if f else 0,2,c,0)
        head([(-.299,-.220),(-.299,.220),(-.287,.225),(-.22,.225),(-.183,.184),(-.183,-.161),(-.207,-.196),(-.221,-.225),(-.283,-.225)],tint)
        head([(-.226,-.193),(-.226,-.145),(-.067,-.145),(-.067,-.181),(-.088,-.193)],.91*tint)
        head([(-.079,-.205),(-.079,-.121),(-.003,-.121),(-.003,-.196),(-.018,-.212),(-.061,-.212)],tint)
        if mid:
            box(u+.001,v-.001,-.1,-.081,-.202,-.17,.003 if f else 0,2,.74)
            for s in (-1,1):
                t=u+.048 if s<0 else v-.048
                pr([(t-.012,-.128),(t,-.141),(t+.012,-.128),(t,-.115)],-.196,-.191,0,8,.81)
            # Narrow fossil vein accent and a few individually notched edges.
            for i in range(4 if f else 1):
                px=u+.087+i*.088+k.rng.uniform(-.022,.022)
                h=-.182+k.rng.uniform(-.006,.008);r=k.rng.uniform(.007,.023)
                pr([(px-r,h),(px+.002,h-.004),(px+r,h+.003),(px-r*.22,h+.005)],-.194,-.190,0,2,.57)
    k.group='ScionClasp'
    for x in (.50,1.50,2.50):
        a=-.149
        pr([(x-.083,a+.061),(x+.083,a+.061),(x+.071,a-.047),(x,a-.082),(x-.071,a-.047)],-.212,-.181,.003 if f else 0,2,.93)
        pr([(x-.058,a+.052),(x+.058,a+.052),(x+.058,a-.038),(x,a-.068),(x-.058,a-.038)],-.215,-.209,.001 if f else 0,4)
        pr([(x-.043,a+.042),(x+.043,a+.042),(x+.043,a-.030),(x,a-.054),(x-.043,a-.030)],-.217,-.214,0,3)
        pr([(x,a+.035),(x+.023,a),(x,a-.039),(x-.023,a)],-.222,-.215,0,4)
        if mid:
            for s in [-1,1]:
                k.disk(x+.060*s,a+.048,.008,-.218,-.209,8,0,4)
def truss(k):
    f=k.l==0;mid=k.l<2;pr=k.prism;box=k.box
    # Y=0 is the wall head; the lower .65 m is visible below the spring.
    H=lambda x:(x-.112)*1.35/2.888
    empty('SOCKET_Opposite',(6.,0,0),k.root)
    empty('SOCKET_Crest',(3.,1.35,0),k.root)
    empty('SOCKET_Tie',(3.,-.314,0),k.root)
    def hull(name,xy,w):
        pts=[(x,y,z) for x,y in xy for z in [-w,w]]
        empty(name,(0,0,0),k.root,shape='convex',role='static',xyz=[v for p in pts for v in p])
        k.cols.append(dict(name=name,parent=k.root.name,shape='convex',vertices_xyz=pts,role='static'))
    k.group='Tie'
    box(.161,5.839,-.314,-.075,-.104,.104,.012 if f else 0,5,1,(1,0,0))
    k.col('COL_Tie',(3,-.1945,0),(5.678,.239,.208))
    k.col('COL_Post',(3,.35,0),(.274,2,.245))
    def peg(x,y,r,v):
        k.lathe(x,y,[(-.15,r*.61),(-.144,r),(-.131,r),(-.123,r*.68),(.123,r*.68),(.131,r),(.144,r),(.15,r*.61)] if f else [(-.15,r),(.15,r)],v,4)
    for side in (-1,1):
        def X(x):return x if side<0 else 6-x
        def span(a,b):return tuple(sorted([X(a),X(b)]))
        def piece(poly,d,bevel=0,m=5,c=1,grain=(1,.46745,0)):
            pr([(X(a),b) for a,b in poly],-d,d,bevel if f else 0,m,c,grain=(-side*grain[0],grain[1],grain[2]))
        def plate(poly,A=.104,B=.127,m=8):
            for z in [-1,1]:pr([(X(a),b) for a,b in poly],*sorted([z*A,z*B]),.003 if f and B-A>.008 else 0,m)
        k.group='Shoulder'
        # 12 mm plates seat on the unchanged 3.60 m cap. Raise upper assembly to 3.612 m in this pilot.
        box(*span(0,.34),-.012,0,-.126,.126,.001 if f else 0,8,.9)
        box(*span(.156,.221),-.315,-.004,-.123,.123,.005 if f else 0,8)
        box(*span(.198,.548),-.339,-.303,-.119,.119,.005 if f else 0,8)
        poly=[(.156,-.10),(.156,H(.156)),(3,1.35),(3,1.123),(.334,-.124)]
        k.group='Principal'
        piece(poly,.099,0,5,.94)
        hull('COL_Rafter_'+('L' if side<0 else 'R'),[(X(a),b) for a,b in poly],.10)
        k.group='Brace'
        # The lower strut rises from the central foot to the outer principal.
        br=[(1.353,.390),(1.585,.492),(2.984,-.096),(2.73,-.174)]
        piece(br,.072,.007,5,.90,(1,-.425,0))
        hull('COL_Brace_'+('L' if side<0 else 'R'),[(X(a),b) for a,b in br],.074)
        if mid:
            # Laminated arch knee cut from a quarter ellipse with a parallel inner edge.
            N=14 if f else 7
            def path(i,t):
                a=i*pi/(2*N)
                return (.403+.846*sin(a),-.092+(.51-t)*(1-cos(a))-t)
            arr=[path(i,0) for i in range(N+1)]+[path(i,.066) for i in range(N,-1,-1)]
            piece(arr,.062,.003,5,.93,(1,.24,0))
        k.group='Ironwork'
        plate([(.152,-.261),(.316,-.281),(.723,-.197),(.625,-.111),(.533,.107),(.28,.052),(.152,-.014)],.095,.127,8)
        peg(X(.256),-.176,.036,12 if f else 8 if mid else 5)
        if mid:
            peg(X(.478),-.146,.03,10);peg(X(.393),.003,.026,10)
            for u in [1.343,2.582]:
                v=H(u)
                plate([(u-.041,v-.254),(u+.042,v-.217),(u+.042,v+.017),(u-.041,v-.024)],.095,.117)
                peg(X(u),v-.118,.027,10)
                if f:
                    for sg in [-1,1]:
                        t=u+.029*sg;w=H(t)
                        plate([(t-.004,w-.226),(t+.004,w-.222),(t+.004,w-.007),(t-.004,w-.011)],.116,.12,4)
        else:peg(X(1.42),.44,.03,5)
    k.group='KingPost'
    poly=[(2.907,-.592),(2.885,-.416),(2.885,1.206),(3,1.315),(3.115,1.206),(3.115,-.416),(3.093,-.592)]
    pr(poly,-.113,.113,.009 if f else 0,5,.9)
    if mid:
        box(2.857,3.143,-.481,-.389,-.124,.124,.005 if f else 0,8)
        box(2.85,3.15,-.445,-.418,-.128,.128,.003 if f else 0,4)
        box(2.874,3.126,.896,.943,-.118,.118,.003 if f else 0,8)
    k.lathe(3,0,[(-.65,.018),(-.643,.073),(-.606,.107),(-.565,.111)] if mid else [(-.65,.050),(-.565,.104)],14 if f else 8,4,.95,axis=1)
    k.group='Hanger'
    for z in [-1,1]:
        pr([(2.72,-.109),(2.869,.041),(3.131,.041),(3.28,-.109),(3.175,-.269),(2.825,-.269)],*sorted([z*.095,z*.124]),.003 if f else 0,8)
        pr([(2.79,1.013),(2.839,1.226),(3,1.315),(3.161,1.226),(3.21,1.013)],*sorted([z*.093,z*.125]),.003 if f else 0,8)
        for y,r in [(-.119,.129),(1.145,.091)]:
            for W,d,m in [(r,.130,4),(.76*r,.136,3),(.38*r,.143,4)]:
                pr([(3-W,y),(3,y+W),(3+W,y),(3,y-W)],*sorted([z*(d-.008),z*d]),.001 if f else 0,m)
    if mid:
        for x in (2.828,3.172):peg(x,-.141,.026,10)
        for x in (2.895,3.105):peg(x,1.113,.024,10)
        for u in (.88,2.1,3.90,5.12):
            box(u-.031,u+.031,-.327,-.065,-.111,.111,.004 if f else 0,8)
            if f:peg(u,-.194,.016,8)

if __name__=="__main__":
    ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    parts={'TRM-01':plinth,'TRS-01':truss}
    for part in ids or list(parts):
        for l in range(3):
            clear();k=Kit(part,l);parts[part](k);k.export()
