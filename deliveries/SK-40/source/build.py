"""SK-40 • Waterworks • Blender 4.3.2 • metres.
Blender +X across channel, +Z vertical. glTF +Y vertical, front +Z.
"""
import sys
from pathlib import Path
from mathutils import Vector as V
import bpy,bmesh,math,random,json
from math import tau,sin,cos
from hashlib import sha1
base=Path(__file__).resolve().parent.parent
key=sys.argv[sys.argv.index('--')+1];assert key in ('BRG-11','BRG-12')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.frame_start=1;sc.frame_end=241;sc.render.fps=24
def prop_atlas():
    m=bpy.data.materials.new('MAT-01.Span');m.use_nodes=True;m.use_backface_culling=True
    nodes=m.node_tree.nodes;link=m.node_tree.links.new
    s=nodes.get('Principled BSDF')
    def img(kind,y):
        t=nodes.new('ShaderNodeTexImage');t.location=(-1060,y);t.image=bpy.data.images.load(str(base/'maps'/f'Span_{kind}.png'))
        if kind!='base':t.image.colorspace_settings.name='Non-Color'
        t.image.pack()
        return t.outputs[0]
    v=nodes.new('ShaderNodeVertexColor');v.layer_name='Tints';v.location=(-740,250)
    mul=nodes.new('ShaderNodeMixRGB');mul.location=(-350,470);mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1
    link(img('base',555),mul.inputs[1]);link(v.outputs[0],mul.inputs[2]);link(mul.outputs[0],s.inputs['Base Color'])
    sep=nodes.new('ShaderNodeSeparateColor');sep.location=(-596,46);link(img('orm',119),sep.inputs[0]);link(sep.outputs[1],s.inputs['Roughness']);link(sep.outputs[2],s.inputs['Metallic'])
    nr=nodes.new('ShaderNodeNormalMap');nr.location=(-594,-271);nr.inputs['Strength'].default_value=.77;link(img('normal',-293),nr.inputs[1]);link(nr.outputs[0],s.inputs['Normal'])
    m['primary']='MAT-01';m['accent']='MAT-04 + MAT-03 small fittings';m['texelsPerMetre']=512
    return m
mat=prop_atlas()
def empty(name,par=None,loc=(0,0,0)):
    q=bpy.data.objects.new(name,None);sc.collection.objects.link(q);q.parent=par;q.location=loc;q.empty_display_size=.055
    return q
root=empty(key);root['catalogue']='R1';root['grade_m']=0.
sockets=[]
def socket(k,p):sockets.append(empty("SOCKET_"+k,root,p))
from math import pi
lip=key=='BRG-11'
BANDS={'ash':(.344,.990),'lapis':(.134,.273),'brass':(.009,.116)}
def orient(ps,kind):
    # Pick an in-plane grain basis that fits and preserves the true polygon area.
    cap=BANDS[kind][1]-BANDS[kind][0];n=ps[0]*0.
    for a,b in zip(ps,ps[1:]+ps[:1]):n+=a.cross(b)
    n.normalize()
    for i in sorted(range(len(ps)),key=lambda i:-(ps[i]-ps[i-1]).length):
        u=(ps[i]-ps[i-1]).normalized();v=n.cross(u).normalized()
        coord=[((p-ps[0]).dot(u),(p-ps[0]).dot(v))for p in ps]
        lo=min(x for x,y in coord);w=max(x for x,y in coord)-lo;bt=min(y for x,y in coord);h=max(y for x,y in coord)-bt
        if h<cap*4 and w<3.90:return [(x-lo,y-bt)for x,y in coord],w,h
    raise ValueError((kind,ps))
def create(name,vs,faces,kind='ash',tint=.92,collision=False):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],faces);me.update()
    assert not me.validate(),name
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>1.e-11,name
    bm.to_mesh(me);bm.free();me.update()
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.parent=root if collision else part
    if collision:return o
    me.materials.append(mat);me.uv_layers.new(name='Trim512');me.color_attributes.new(name='Tints',type='FLOAT_COLOR',domain='CORNER')
    uv=me.uv_layers.get('Trim512');color=me.color_attributes.get('Tints')
    rng=random.Random(int(sha1(name.encode()).hexdigest()[:12],16))
    lo,hi=BANDS[kind]
    for face in me.polygons:
        points=[me.vertices[v].co for v in face.vertices]
        ab,w,h=orient(points,kind)
        x0=rng.uniform(.012,.988-w/4);y0=rng.uniform(lo,hi-h/4)
        if kind=='ash' and abs(h-.12)<.00008:y0=.3010546875
        for i,(a,b)in zip(face.loop_indices,ab):
            uv.data[i].uv=(x0+a*.25,y0+b*.25)
            x,y,z=me.vertices[me.loops[i].vertex_index].co
            # Irregular receded tide stain, independent of glTF lighting; warm worn lip.
            inside=(lip and abs(x)<.94) or (not lip and y<-.067)
            mark=(.277 if lip else .685)+.014*sin(y*13.2+x)+.008*sin(x*27.-y*6.5)
            damp=max(0,min(1,(mark-z)*6.3 if inside else (.254-z)*3.8)) if kind=='ash' else 0
            stain=1-.06*max(0,-face.normal.z) if kind=='ash' else 1
            t=tint*stain
            if kind=='brass':color.data[i].color=(t*.66,t*.71,t*.74,1)
            elif kind=='lapis':color.data[i].color=(t*.62,t*.53,t*.385,1)
            else:color.data[i].color=(min(1,t*(1-.56*damp)),min(1,t*(1-.37*damp)),min(1,t*(1-.29*damp)),1)
    return o
def boxloop(a,b,c,d):return [(a,c),(b,c),(b,d),(a,d)]
def prism(name,poly,a,b,axis='Y',kind='ash',tint=.92,bev=0,collision=False):
    # Straight prism, optional two deliberately cut arrises. All profile faces remain planar.
    points=[V((x,z))for x,z in poly]
    if sum(p.cross(q) for p,q in zip(points,points[1:]+points[:1]))<0:points.reverse()
    n=len(points);rings=[(a,points),(b,points)]
    if bev>0 and tier==0:
        bevel=min(abs(b-a)*.30,bev)
        inset=[]
        for i,p in enumerate(points):
            rev=(points[i-1]-p).normalized();fwd=(points[(i+1)%n]-p).normalized()
            if abs(rev.cross(fwd))<1e-6:bis=V((-fwd.y,fwd.x))
            else:bis=(rev+fwd)/abs(rev.cross(fwd))
            inset.append(bis)
        for i,p in enumerate(points):
            d=(p-points[i-1]);loss=(inset[i-1]-inset[i]).dot(d.normalized())
            if loss>0:bevel=min(bevel,d.length*.48/loss)
        if bevel>.00007:
            thin=[p+bevel*off for p,off in zip(points,inset)];dc=math.copysign(bevel,b-a)
            rings=[(a,thin),(a+dc,points),(b-dc,points),(b,thin)]
    verts=[(p.x,t,p.y) if axis=='Y' else (p.x,p.y,t) if axis=='Z' else (t,p.x,p.y) for t,g in rings for p in g]
    faces=[list(range(n)),list(range(len(verts)-n,len(verts)))]
    for u in range(len(rings)-1):
        for i in range(n):
            j=(i+1)%n;faces.append([u*n+i,u*n+j,(u+1)*n+j,(u+1)*n+i])
    return create(name,verts,faces,kind,tint,collision)
def block(name,x0,x1,y0,y1,z0,z1,tint=.91,b=.0,k='ash',axis='Y'):
    if axis=='Y':return prism(name,boxloop(x0,x1,z0,z1),y0,y1,axis,k,tint,b)
    if axis=='Z':return prism(name,boxloop(x0,x1,y0,y1),z0,z1,axis,k,tint,b)
    return prism(name,boxloop(y0,y1,z0,z1),x0,x1,axis,k,tint,b)
def disk(name,x,y,r,a,b,axis,kind='brass',sides=16,tint=.97,bevel=0):
    prism(name,[(x+r*math.cos(tau*i/sides),y+r*math.sin(tau*i/sides))for i in range(sides)],a,b,axis,kind,tint,bevel)
def mottled(i):return .739+.204*((i*13+11)%17)/16
# Helpers below take cross sections in metres, viewed in glTF X / Y / Z coordinates.
def long(name,cross,x0,x1,tint=.9,b=.0,kind='ash',collision=False):
    return prism(name,[(-z,h)for z,h in cross],x0,x1,'X',kind,tint,b,collision)
def cub(name,x0,x1,z0,z1,h0,h1,t=.91,b=.0,k='ash',axis='Y'):
    return block(name,x0,x1,-z1,-z0,h0,h1,t,b,k,axis)
CREST=[(-.30,.28),(-.251,.28),(-.185,.308),(-.113,.349),(-.080,.360),(-.016,.360),
       (.055,.352),(.130,.328),(.200,.288),(.264,.236),(.300,.190)]
WING=[(-.30,.357),(-.265,.389),(-.210,.4),(.078,.4),(.184,.363),(.25,.311),(.300,.248)]
BED=[(-.30,.078),(-.291,.066),(.104,.066),(.129,.080),(.182,.080),(.192,.104),(.245,.104),(.251,.143),(.277,.143),(.286,.129),(.30,.129)]
def ogee():
    # Real working surfaces are continuous across the front; a bronze crown carries wear at the crest.
    if tier==2:
        long('Spill sheet',CREST+[(.30,.129),(.19,.104),(.10,.066),(-.30,.066)],-.90,.90,.875)
    else:
        core=[(u,y-.005 if -.080<=u<=-.016 else y)for u,y in CREST]
        for i in range(3 if not tier else 1):
            x=-.90+i*.60;dx=.60 if not tier else 1.8
            long('Ogee block '+str(i+1),core+list(reversed(BED)),x,x+dx,.845+.029*i,.0014)
        long('Continuous crown', [(-.090,.341),(-.081,.3595),(-.08,.36),(-.016,.36),(-.009,.3593),(-.005,.336)],-.90,.90,.797,0,'brass')
        long('Drip edge',[(.272,.157),(.276,.135),(.284,.122),(.298,.122),(.298,.162)],-.894,.894,.565,.001,'brass')
        for i in [-1,0,1]:
            x=.58*i
            long('Soffit key', [(-.282,.074),(-.248,.049),(.070,.049),(.12,.081),(-.282,.082)],x-.053,x+.053,.876,.003)
        if not tier:
            for i in [-1,0,1]:
                x=.58*i
                prism('Setter cleat',[(x-.059,-.022),(x-.129,.015),(x-.129,.129),(x+.129,.129),(x+.129,.015),(x+.059,-.022)],.041,.063,'Z','ash',.80,.003)
                for f in [-1,1]:
                    disk('Setter dowel',x+.081*f,.065,.016,.035,.046,'Z','brass',10,.712,.001)
    for s,n in [(-1,'Left'),(1,'Right')]:
        # Continuous foot, side return with rolled shoulder and inner sacrificial cheek.
        cub(n+' bearing',s*.908,s*1.485,-.30,.164,0,.119,.745,.006)
        long(n+' seat',[(-.30,.074),(-.30,.231),(.256,.218),(.252,.116),(.123,.116),(.089,.074)],s*.845,s*1.50,.853,.005)
        long(n+' flanking ogee',([(v,min(y,.387))for v,y in WING] if tier<2 else WING)+[(.30,.158),(.223,.143),(.21,.181),(-.30,.185)],s*.90,s*1.50,.922,.004)
        if tier<2:
            long(n+' wing shoe',[(-.29,.215),(-.29,.350),(-.256,.391),(-.210,.40),(.079,.4),(.188,.364),(.258,.296),(.296,.247),(.294,.213),(.237,.21),(.14,.222)],s*.892,s*.924,.718,.002,'brass')
            cub(n+' keeper',s*.973,s*1.381,-.190,.055,.377,.389,.638,.002,'brass','Z')
            cub(n+' infill',s*1.002,s*1.351,-.169,.031,.379,.393,.763,.002,'ash','Z')
            # Recess the stone directly under the repair clamp to avoid coincident faces.
            if not tier:
                cub(n+' cramp',s*1.081,s*1.271,-.153,.017,.374,.397,.71,.002,'brass','Z')
                for v in [-.114,-.012]:
                    disk(n+' splice rivet',s*1.176,-v,.029,.385,.4,'Z','ash',12,.856,.002)
                # Low shadow rebate and narrow fascia beads on the downstream cheek.
                cub(n+' shadow',s*.969,s*1.444,.242,.260,.126,.203,.604,.005)
                for x in [1.018,1.394]:
                    cub(n+' fascia',s*(x-.028),s*(x+.028),.236,.266,.113,.204,.915,.004)
                for x in [1.08,1.194,1.308]:
                    cub(n+' bottom score',s*(x-.017),s*(x+.017),.111,.177,.035,.084,.745,.002,'brass')
def lining():
    # +Z receives the channel. First 535 mm are flush, including the interface to a raised sill.
    # Two 75 mm continuous seat ribbons; the underside's locating groove returns at both ends.
    long('Haunch',[(-.15,.0),(-.075,0),(-.054,.037),(.054,.037),(.075,.0),(.15,.0),(.15,.539),(.129,.573),(-.110,.573),(-.110,.272),(-.150,.216)],-1.5,1.5,.823)
    if tier<2:
        for x in (-1.,0.,1.):
            prism('Foot locator',[(x-.153,-.043),(x+.153,-.043),(x+.177,0.),(x+.153,.043),(x-.153,.043),(x-.177,0.)],.021,.044,'Z','ash',.701,.002)
            if not tier:
                for u in (-.103,.103):
                    disk('Underset heel pin',x+u,0,.018,.015,.026,'Z','brass',10,.657,.001)
    if tier==2:
        cub('Lining mass',-1.5,1.5,-.119,.126,.535,1.405,.866)
        long('Cap',[(-.15,1.36),(-.15,1.469),(-.118,1.5),(.129,1.50),(.15,1.46),(.15,1.36)],-1.5,1.5,.922)
        return
    # Vertical returns at the two control planes retain the 3 m pitch.
    cub('Bond beam',-1.5,1.5,-.089,.092,.541,1.39,.692)
    for row in range(3 if tier==0 else 1):
        h=.569+row*.259; delta=.259 if not tier else .777
        w=([-1.5,-.734,.03,.784,1.50] if row!=1 else [-1.5,-1.105,-.348,.418,1.172,1.5])if tier==0 else [-1.5,0.,1.5]
        for i,(a,b)in enumerate(zip(w,w[1:])):
            cub('Waterside ashlar',a,b,.084,.129,h,h+delta,.834+.093*sin(1.72*i+row),.004)
    long('Wash top',[(.076,1.339),(.076,1.412),(.148,1.408),(.148,1.366),(.129,1.336)],-1.5,1.5,.719,.002)
    # Dry stone back with shallow fluted panels, paired locating cuts and one repair brace per bay.
    for j,x in enumerate([-1.,0.,1.]):
        cub('Recessed backstone',x-.489,x+.489,-.106,-.083,.27,1.342,.739+.057*cos(j*2.3),.007)
        cub('Dry kick return',x-.50,x+.50,-.146,-.089,.248,.396,.801,.007)
        cub('Sill fillet',x-.483,x+.483,-.139,-.102,.394,.433,.935,.005)
        cub('Impost',x-.5,x+.5,-.144,-.099,1.219,1.361,.914,.007)
        if not tier:
            # Three sweeping narrow folds. The change in height echoes the offset ashlar bonds.
            for i in range(5):
                c=x+(i-2)*.151;z=.889+.176*cos(i*.89+j*.5-.83)
                shape=[(c-.066,.421),(c+.066,.421),(c+.066,z-.046),(c+.027,z),(c-.027,z),(c-.066,z-.046)]
                prism('Dressed flute',shape,.103,.121,'Y','ash',.888+.044*sin(i+2*j),.006)
                cub('Flute bed',c-.044,c+.044,-.129,-.116,.432,.495,.805,.004)
            for side in [-1,1]:
                disk('Register',x+.353*side,1.29,.021,.134,.148,'Y','brass',10,.621,.002)
        else:
            cub('Dressed field',x-.381,x+.381,-.121,-.098,.42,.934,.864)
    for i,x in enumerate([-1.5,-.50,.50,1.5]):
        a=max(-1.50,x-.068);b=min(1.50,x+.068)
        cub('Rib',a,b,-.142,-.067,.307,1.289,.927,.004)
        cub('Rib base',a,b,-.150,-.089,.311,.533,.904,.005)
        cub('Rib head',a,b,-.15,-.098,1.13,1.326,.834,.005)
        if i==1:
            # Distinct, muted bronze repair stay centred over a single seam.
            cub('Repair tail',x-.043,x+.043,-.149,-.134,.595,1.11,.727,.003,'brass')
            if not tier:
                for h in [.675,1.032]:
                    disk('Repair eye',x,h,.026,.145,.15,'Y','ash',12,.712,.001)
    # Cap beds, seal course and the incised dry-side line continue at the tile seam.
    cub('Seal',-1.50,1.50,-.149,.128,1.332,1.388,.656,.004)
    cub('Cap foot',-1.5,1.5,-.15,.15,1.377,1.406,.973,.002)
    for i in range(4 if not tier else 2):
        a=-1.5+i*(.75 if not tier else 1.50)
        long('Worn coping',[(-.144,1.397),(.15,1.397),(.15,1.455),(.143,1.480),(.121,1.50),(-.11,1.50),(-.144,1.468)],a,a+(.75 if not tier else 1.50),.915+.05*cos(i*5.),0)
    if not tier:
        # Service-line datums along the cap, aligned on mating tiles.
        for x in [-1.24,-.50,.50,1.24]:
            cub('Anchor seat',x-.062,x+.062,-.145,-.101,.212,.266,.722,.003)
            disk('Anchor pin',x,.245,.015,.140,.149,'Y','brass',12,.673,.001)
def collision():
    if not lip:return prism('UCX_'+key+'_Lining',boxloop(-1.5,1.5,0,1.5),-.15,.15,collision=True)
    elements=[]
    for i,(shape,a,b) in enumerate([(CREST,-.9,.9),(WING,.9,1.5),(WING,-1.5,-.90)]):
        elements.append(long('Flow section '+str(i),shape+[(.30,.0),(-.30,.0)],a,b,collision=True))
    bpy.ops.object.select_all(action='DESELECT')
    for o in elements:o.select_set(True)
    bpy.context.view_layer.objects.active=elements[0];bpy.ops.object.join()
    combined=bpy.context.object;combined.name='Static_'+key+'_Crest'
    return combined
if lip:
    socket('INVERT_UP',(0.,.30,.28))
    socket('CREST',(0.,.047,.36))
    socket('DRIP',(0.,-.30,.19))
    for n,s in [('W',-1),('E',1)]:
        socket('RAIL_'+n,(s*1.222,.05,.0))
        socket('WALL_'+n,(1.50*s,0.,.25))
else:
    for n,s in [('L',-1),('R',1)]:
        socket('COPING_'+n,(1.50*s,0.,1.50))
        socket('SEAT_'+n,(1.50*s,0.,0.))
        socket('WET_'+n,(1.50*s,-.15,.40))
    socket('REPAIR',(-.50,.149,.84))
tiers=[]
for tier in range(3):
    parent=empty(key+'_LOD'+str(tier),root);tiers.append(parent)
    part=empty('Assembly_'+str(tier),parent)
    if lip:ogee()
    else:lining()
    print('COUNT',key,tier,len(part.children),sum(len(f.vertices)-2 for o in part.children for f in o.data.polygons),flush=True)
col=collision();col.hide_render=True;col.display_type='WIRE'
for t in tiers[1:]:
    for m in t.children_recursive:m.hide_set(True);m.hide_render=True
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(base/'source'/(key+'.blend')),compress=True)
def emit(suffix,targets,motion):
    sc.frame_set(1);bpy.ops.object.select_all(action='DESELECT')
    for t in [root]+targets:t.hide_set(False);t.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(base/'models'/(key+suffix+'.glb')),export_format='GLB',use_selection=True,
        export_texcoords=True,export_normals=True,export_tangents=True,export_image_format='AUTO',export_vertex_color='ACTIVE',export_extras=True,
        export_yup=True,export_animations=motion,export_animation_mode='SCENE',export_anim_scene_split_object=False,export_force_sampling=True,export_frame_range=True,
        export_copyright='Skykeeper Refresh | Kai | SK-40')
for i,t in enumerate(tiers):
    for part in t.children:
        bpy.ops.object.select_all(action='DESELECT')
        for o in [part]+list(part.children):o.hide_set(False);o.hide_render=False
        for o in part.children:o.select_set(True)
        bpy.context.view_layer.objects.active=part.children[0]
        bpy.ops.object.join()
        o=bpy.context.object;o.name=part.name+'_mesh'
        tmod=o.modifiers.new('Triangulate exports','TRIANGULATE')
        bpy.ops.object.modifier_apply(modifier=tmod.name)
    emit('' if not i else '_LOD'+str(i),[t]+list(t.children_recursive)+(sockets if not i else []),False)
emit('_Collision',[col],False)
