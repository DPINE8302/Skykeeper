"""SK-32 generator | Blender 4.3.2 | all authoring in X,Y(up),Z metres.
Run: blender -b -t 2 -noaudio --factory-startup --python Source/build.py -- STR-01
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
catalogue={1:('Ivory ashlar',0,.31,1.5),2:('Gold limestone',0,.21,2),3:('Lapis tile',0,.68,.5),4:('Brushed brass',1,.66,.4),5:('Oak',0,.28,2),8:('Bronze',1,.44,.5),105:('Oak end cut',0,.28,.5)}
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

def shield(k,x,y,z,r,face=-1):
    def prism(poly,a,b,m):k.prism(poly,*sorted((z+face*a,z+face*b)),0,m)
    for c,a,b,m in ((1,0,.004,4),(.76,.003,.006,3),(.34,.005,.008,4)):
        w=r*c
        prism([(x-w,y),(x,y+w),(x+w,y),(x,y-w)],a,b,m)

def flight(k):
    f=k.l==0;mid=k.l<2;pr=k.prism;box=k.box
    k.group='Vault'
    empty('SOCKET_First',(1.50,.15,.1375),k.root)
    empty('SOCKET_Join',(0,1.80,3.30),k.root)
    empty('SOCKET_Travel',(1.50,1.80,3.30),k.root,going_m=.275,rise_m=.15,count=12)
    profile=[(0,.027),(0,.438),(1.561,3.30)]
    for i in range(11,-1,-1):
        h=.15*(i+1)-.055
        profile.extend([(h,(i+1)*.275),(h,i*.275+.027)])
    pr(profile,.019,2.981,0,1,(.67,.64,.60),0)
    # Under-slung continuous cheeks, given their own side relief below.
    for a,b in [(.001,.146),(2.854,2.999)]:
        edge=[(0,.011),(0,.45),(1.525,3.30),(1.638,3.30),(.012,.011)]
        pr(edge,a,b,.002 if f else 0,1,.85,0)
    for i in range(12):
        a=i*.275;b=a+.275;y=(i+1)*.150
        # The collision is deliberately stepped, not a bulky solid AABB.
        k.col('COL_Tread_%02d'%(i+1),(1.50,y-.075,a+.1375),(3,.15,.275))
        k.group='SteppedBed'
        box(.009,2.991,y-.056,y-.003,a+.014,b,0,1,.59)
        # Staggered jointing on soffit and face. Cambered front extends to the module edge.
        k.group='Going'
        cuts=([0,.51,1.184,1.886,2.493,3] if i%2==0 else [0,.687,1.5,2.313,3]) if f else [0,.61,1.5,2.39,3] if mid else [0,3]
        for j,(x,w) in enumerate(zip(cuts,cuts[1:])):
            u=x+.001 if x>0 else x;v=w-.001 if w<3 else w
            profile=[(y-.053,a+.011),(y-.053,b-.0006),(y,b-.0006),(y,a+.011),(y-.007,a+.002),(y-.016,a),(y-.040,a)] if mid else [(y-.054,a),(y-.054,b),(y,b),(y,a+.010),(y-.008,a)]
            pr(profile,u,v,.0026 if f else 0,1,k.rng.uniform(.87,1),0)
        k.group='Rise'
        cuts=[0,.683,1.463,2.332,3] if f and not i%2 else [0,.511,1.50,2.49,3] if f else [0,1.5,3] if mid else [0,3]
        for u,v in zip(cuts,cuts[1:]):
            box(u+.001,v-.001,y-.150,y-.052,a+.017,a+.061,.003 if f else 0,1,k.rng.uniform(.73,.91))
        # Distance markers, incised fillets and chips on the exposed riser: nothing projects above the walk.
        if i in (0,5,11):
            k.group='Waymark'
            for x in (.196,2.804):
                box(x-.085,x+.085,y-.14,y-.060,a+.013,a+.021,.001 if f else 0,3,.87)
                shield(k,x,y-.10,a+.014,.034)
                if f:
                    for s in [-1,1]:k.disk(x+s*.064,y-.10,.008,a+.008,a+.014,8,0,4)
        if mid:
            k.group='Drip'
            box(.023,2.977,y-.062,y-.054,a+.012,a+.026,0,1,.57)
        if f:
            k.group='MasonMarks'
            for j in range(6):
                x=.337+.455*j+k.rng.uniform(-.078,.078);q=k.rng.uniform(.007,.019)
                h=y-.039+k.rng.uniform(-.001,.002)
                pr([(x-q,h),(x+.001,h+.004),(x+q,h-.001),(x-.003,h-.004)],a+.002,a+.018,0,1,.62)
    if mid:
        # Sloping side fillet aligned with bottom shell, articulated into three lengths.
        k.group='Stringcourse'
        for i in range(3):
            a=.475+.937*i;z=a+.933
            def H(d):return (d-.45)*1.525/2.85
            for x0,x1 in [(0,.027),(2.973,3)]:
                pr([(H(a)+.017,a),(H(z)+.017,z),(H(z)+.064,z),(H(a)+.064,a)],x0,x1,.002 if f else 0,1,.97,0)

def landing(k):
    f=k.l==0;mid=k.l<2;pr=k.prism;box=k.box
    k.col('COL_Deck',(1.5,-.09,.90),(3,.18,1.8))
    empty('SOCKET_Join',(3,0,0),k.root)
    empty('SOCKET_Rail',(0,0,1.725),k.root)
    empty('SOCKET_Run',(1.5,0,0),k.root)
    k.group='Soffit'
    box(.003,2.997,-.18,-.007,.004,1.796,.003 if f else 0,1,.68)
    # Continuous 6 mm recessed grout carrier seals the paired deck joint.
    box(0,3,-.012,-.006,0,1.8,0,1,.67)
    k.group='Flags'
    for i in range(3):
        z=i*.5
        stops=([0,.5,1.,1.5,2.,2.5,3] if i%2==0 else [0,.25,.75,1.25,1.75,2.25,2.75,3]) if mid else [0,1.5,3]
        for a,b in zip(stops,stops[1:]):
            box(a+.001,b-.001,-.094,0,z+.001,z+.499,.004 if f else 0,1,k.rng.uniform(.86,1))
    k.group='Fascia'
    for i in range(6 if mid else 2):
        w=.5 if mid else 1.5;x=i*w
        pr([(-.18,.018),(-.18,.113),(-.053,.113),(-.018,.017),(-.036,0),(-.085,0),(-.095,.016),(-.126,.016),(-.142,.007),(-.167,.007)],x+.001,x+w-.001,.003 if f else 0,1,k.rng.uniform(.85,1),0)
        box(x+.001,x+w-.001,-.178,0,1.660,1.80,.004 if f else 0,1,.93)
    for a,b in [(0,.055),(2.945,3)]:
        for j in range(3):
            z=.064+j*.55
            box(a,b,-.168,-.054,z,z+.546,.004 if f else 0,1,k.rng.uniform(.8,.96))
    # Gilded thread lies beneath the top plane; a visual warning at the guarded edge only.
    k.group='BraidedBorder'
    box(0,3,-.075,-.003,1.5,1.660,0,3)
    for s in (1.502,1.649):box(.001,2.999,-.004,0,s,s+.009,0,4)
    if mid:
        for i in range(15):
            a=i*.20
            for side in (-1,1):
                z=1.58
                pr([(a+.002,z),(a+.1,z+.057*side),(a+.198,z),(a+.175,z),(a+.1,z+.041*side),(a+.025,z)],-.0034,-.0006,0,4,1,1)
            pr([(a+.068,1.58),(a+.100,1.602),(a+.132,1.58),(a+.100,1.558)],-.0035,-.0003,0,4,1,1)
    else:
        for i in range(10):
            x=.15+.3*i
            pr([(x-.072,1.58),(x,1.631),(x+.072,1.58),(x,1.529)],-.0034,-.0003,0,4,1,1)

def rail(k):
    f=k.l==0;mid=k.l<2;box=k.box;pr=k.prism
    k.col('COL_Guard',(1.5,.50,0),(3.,1.,.15))
    empty('SOCKET_Join',(3.,0,0),k.root)
    k.group='Plinth'
    box(0,3,0,.081,-.074,.074,.005 if f else 0,1,.85)
    box(.006,2.994,.074,.128,-.065,.065,.004 if f else 0,1)
    k.group='Grip'
    pr([(.799,-.052),(.799,.052),(.841,.075),(.874,.075),(.90,.055),(.90,-.055),(.874,-.075),(.841,-.075)],0,3,.003 if f else 0,1,.99,0)
    if mid:
        for sg in [-1,1]:box(.002,2.998,.832,.845,*sorted([.068*sg,.075*sg]),0,4)
    k.group='Ends'
    for x in (.080,1.50,2.920):
        w=.076 if x!=1.50 else .098
        box(x-w,x+w,.088,.865,-.067,.067,.004 if f else 0,1,.93)
        for a,b in [(.13,.19),(.72,.777)]:
            box(x-w-.002,x+w+.002,a,b,-.074,.074,.003 if f else 0,1)
        if mid or x==1.50:
            for sg in [-1,1]:
                box(x-w+.013,x+w-.013,.225,.686,*sorted([sg*.066,sg*.068]),0,3)
                for s,r in [(1,.043),(-1,.036)]:shield(k,x,.462+.101*s,.066*sg,r,sg)
        if f:
            for h in (.197,.711):
                box(x-w-.002,x+w+.002,h-.007,h+.007,-.074,.074,.001,4)
        # Low acorn finial, paired around the central key post.
        k.lathe(x,0,[(.893,.056),(.918,.064),(.924,.039),(.943,.050),(.96,.048),(.989,.029),(1,.008)] if mid else [(.895,.052),(.953,.05),(1,.008)],12 if f else 8 if mid else 5,4,1,axis=1)
    k.group='TurnedStone'
    for a in [.158,1.600]:
        for i in range(5):
            x=a+.125+i*.248
            prof=[(.121,.060),(.156,.066),(.174,.063),(.192,.047),(.208,.049),(.223,.040),(.265,.033),(.32,.047),(.361,.064),(.399,.069),(.440,.061),(.505,.043),(.59,.029),(.644,.030),(.668,.038),(.682,.046),(.701,.041),(.716,.039),(.760,.062),(.81,.063)] if f else [(.120,.061),(.186,.053),(.239,.033),(.380,.069),(.477,.052),(.619,.029),(.686,.044),(.79,.062),(.81,.064)] if mid else [(.119,.055),(.38,.065),(.61,.031),(.819,.058)]
            k.lathe(x,0,prof,12 if f else 8 if mid else 5,1,k.rng.uniform(.84,1),axis=1)
            if f:k.lathe(x,0,[(.683,.045),(.688,.048),(.694,.047)],12,4,.91,axis=1)

if __name__=="__main__":
    ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    parts={'STR-01':flight,'STR-04':landing,'STR-11':rail}
    for part in ids or list(parts):
        for l in range(3):
            clear();k=Kit(part,l);parts[part](k);k.export()
