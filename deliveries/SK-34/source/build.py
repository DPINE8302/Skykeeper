"""SK-34 • Waterworks • Blender 4.3.2 • metres.
Blender +X across channel, +Z vertical. glTF +Y vertical, front +Z.
"""
import sys
from pathlib import Path
from mathutils import Vector as V
import bpy,bmesh,math,random,json
from math import tau,sin,cos
from hashlib import sha1
base=Path(__file__).resolve().parent.parent
key=sys.argv[sys.argv.index('--')+1];assert key in ('BRG-04','BRG-07')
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
flume=key=='BRG-04'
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
            inside=flume and abs(x)<1.153
            mark=.636+.014*sin(y*13.2+x)+.008*sin(x*27.-y*6.5)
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
def framing():
    # Front-to-back joints stay square; collar and upper bullnose are separately cut.
    D=1 if flume else .25
    width=1.414 if flume else 1.50
    dcore=D if flume else .241
    top=.319 if flume else .302
    # Stone centre and two integral bearing rails. Centre face deliberately recessed underneath.
    block('Apron heart',-1.212,1.212,-dcore,dcore,.123,top,.78,.006)
    for s,n in [(-1,'West'),(1,'East')]:
        block(n+' wall seat',s*1.20,s*width,-dcore,dcore,.114,top,.83,.007)
        block(n+' foot',s*.97,s*1.478,-D,D,0.,.151,.74,.009,axis='X')
        if tier<2:
            # One continuous drip reveal cut outside each shoe, away from the water face.
            block(n+' drip',s*1.438,s*1.496,-D,D,.103,.164,.88,.006,axis='X')
            block(n+' toe trim',s*.901,s*1.007,-D,D,.054,.166,.81,.007,axis='X')
    if tier<2:
        if flume:
            for u in (-.938,0,.938):
                block('Cross bearer',-.964,.964,u-.061,u+.061,.072,.132,.78,.008,axis='Z')
            for y in (-.45,.45):
                for s in (-1,1):
                    block('Soffit bead',s*.68,s*.757,y-.41,y+.41,.093,.14,.734,.006,axis='Z')
                    if not tier:
                        block('Soffit return',s*.071,s*.698,y-.036,y+.036,.099,.142,.86,.007,axis='Z')
                        for t in (-1,1):
                            u=x=s*.424
                            prism('Set mark',[(x-.084,y+t*.19),(x,y+t*.19+.044),(x+.084,y+t*.19),(x,y+t*.19-.044)],.111,.137,'Z','ash',.61,.003)
        else:
            for s in (-1,1):
                block('Feather',-.968,.968,s*.184,s*.241,.085,.139,.854,.005,axis='Z')
            if not tier:
                for x in [-.59,0,.59]:
                    block('Bedding key',x-.058,x+.058,-.193,.193,.091,.132,.72,.004,axis='Z')
def vault_stud(s,c,j):
    # Blind drain niche on the dry face, not a through-opening.
    l='Arc'+str(s)+'.'+str(j)+'.'
    n=7 if not tier else 5
    def point(t,r):return (c+r*math.cos(t*math.pi/n),.574+r*.915*math.sin(t*math.pi/n))
    a=.202;outer=.276
    back=[(c-a,.356),(c+a,.356)]+[point(i,a)for i in range(n+1)]
    prism(l+'recess',back,s*1.393,s*1.414,'X','ash',.438,.004)
    for sign in (-1,1):
        block(l+'leg',s*1.394,s*1.449,c+sign*a,c+sign*outer,.338,.574,.90,.006,axis='X')
    block(l+'ledge',s*1.394,s*1.454,c-.293,c+.293,.304,.358,.73,.005,axis='X')
    for i in range(n):
        profile=[point(i,a),point(i+1,a),point(i+1,outer),point(i,outer)]
        prism(l+'voussoir'+str(i),profile,1.394*s,(1.449+.012*(i==n//2))*s,'X','ash',mottled(i+j),.004)
    if not tier:
        for m in range(3):
            y=c+(m-1)*.081
            h=.641 if m!=1 else .685
            block(l+'chisel',s*1.411,1.423*s,y-.021,y+.021,.35,h,.566,.005,axis='X')
        # Single visible pin at apex; no repeated identity seals.
        disk(l+'pin',c,.79,.018,s*1.456,s*1.469,'X','brass',8,.76)
def waterway():
    framing()
    # Stable V-toe relief outside 1.8 m wide flat invert. Cross section constant all LODs.
    if not tier:
        for sign in (-1,1):
            for i in range(4):
                y=-1+i*.5
                block('Invert tile',sign*.0,sign*.901,y,y+.50,.314,.4,mottled(i+sign*3),.002,axis='Z')
        block('Bedding grout',-.923,.923,-1.,1.,.310,.398,.655)
    else:block('Invert',-.90,.90,-1.,1.,.314,.4,.855)
    for s,n in [(-1,'West'),(1,'East')]:
        shape=[(.9,.314),(1.398,.314),(1.398,.933),(1.076,.933),(1.076,.53),(.90,.40)]
        prism(n+' Main cheek',[(s*x,h)for x,h in shape],-1,1,tint=.839)
        if tier<2:
            for i in range(2):
                y=-1.+i
                vault_stud(s,y+.5,i)
                block(n+' lower moulding',s*1.402,s*1.475,y,y+1.,.207,.327,mottled(5+i),.007,axis='X')
                block(n+' cap apron',s*1.393,s*1.45,y,y+1.,.831,.913,.763,.006,axis='X')
                # Face fillet in old brass traces the bed break; not on the wetted plane.
                block(n+' fillet',s*1.434,s*1.464,y,y+1.,.859,.883,.79,.003,'brass','X')
                for j in (-1,1):
                    x=s*1.075
                    block(n+' wash line',x-s*.003,x+s*.006,y,y+1.,.651,.674,.484,.001,'ash','X')
            for j,(y,w) in enumerate([(-.923,.154),(0,.269),(.923,.154)]):
                block(n+' quoin',s*1.371,s*1.481,y-w/2,y+w/2,.163,.921,.807,.012,axis='X')
                for h in [.182,.811]:
                    block(n+' capital',s*1.385,s*1.50,y-w/2,y+w/2,h,h+.084,.915,.005,axis='X')
                if j!=1 and not tier:
                    for h in [.364,.64]:
                        block(n+' join',s*1.477,s*1.489,y-w*.47,y+w*.47,h,h+.015,.627,.002,axis='X')
            block(n+' datum slip',1.477*s,1.490*s,-.087,.087,.346,.761,.628,.003,'lapis','X')
            for i in range(8 if not tier else 4):
                v=.40+i*(.05 if not tier else .1)
                # 50 mm half-step ticks on near tier; long marks retained every 100 mm.
                long=(tier or i%2==0)
                block(n+' measure',s*1.487,s*1.495,-.073,.056 if long else -.014,v-.006,v+.006,.945,.001,'brass','X')
            if not tier:
                for end in (-1,1):
                    y=end*.693
                    block(n+' iron stay',s*1.44,s*1.476,y-.024,y+.024,.219,.341,.71,.003,'brass','X')
                    disk(n+' stay pin',y,.288,.017,s*1.461,s*1.485,'X','brass',8)
        # Chamfer on dry, outer edge. The wet face is free of protruding fittings.
        profile=[(1.077,.911),(1.475,.911),(1.50,.938),(1.50,.975),(1.462,1.),(1.105,1.),(1.077,.977)]
        count=4 if not tier else (2 if tier==1 else 1)
        for j in range(count):
            y=-1+j*2/count
            prism(n+' Cornice'+str(j),[(s*x,h) for x,h in profile],y,y+2/count,tint=mottled(j-2) if tier<2 else .91,bev=.004)
def lip():
    framing()
    # Axially independent sill. Flush nose, short sacrificial wear strip and a visible drip step.
    if tier==2:
        block('Landing',-1.5,1.5,-.25,.25,.301,.4,.843)
        return
    for sign in (-1,1):
        block('Shoulder',.9*sign,1.50*sign,-.25,.25,.297,.397,.861,.004,axis='Z')
        x=sign*1.265
        # Tapered corner splice, kept outside 1.8 m clear invert.
        prism('Saddle join',[(x-.086,-.244),(x+.086,-.244),(x+.052,-.062),(x+.086,.179),(x-.086,.179),(x-.052,-.062)],.391,.3995,'Z','brass',.664)
        if not tier:
            for y in (-.181,.106):
                disk('Keeper',x,y,.026,.398,.4,'Z','ash',8,.50)
        for y in [-.242,.242]:
            block('Socket shoulder',x-.137,x+.137,y-.006,y+.006,.176,.292,.642,.004,axis='Y')
            if not tier:
                block('Cramp',x-.035,x+.035,y-.008,y+.008,.151,.291,.65,.004,'brass')
    # Top bed is full to the edge; two shallow seams at replaceable bronze strip.
    for i in [-1,0,1]:
        for y0,y1 in [(-.25,-.151),(-.074,.25)]:
            block('Sill seat',i*.60-.3,i*.60+.3,y0,y1,.291,.4,mottled(i),.001,axis='Z')
    block('Joint backing',-.913,.913,-.25,.25,.294,.398,.774)
    block('Bronze wear nose',-.90,.90,-.151,-.074,.373,.40,.758,.001,'brass','Z')
    for s in (-1,1):
        # Weathered front stone, drip relief and pressed copper steps.
        x=s*.78
        block('Front rub',x-.201,x+.201,-.246,-.239,.172,.255,.816,.002)
        for i in range(3 if not tier else 1):
            u=x+(i-1)*.084
            prism('Gauge',[(u-.018,.158),(u+.018,.158),(u+.012,.283),(u-.012,.283)],-.25,-.232,kind='brass',tint=.624)
    if not tier:
        for i in [-1,0,1]:
            x=i*.267
            prism('Lip fluke',[(x-.104,.225),(x,.155),(x+.104,.225),(x+.059,.256),(x,.21),(x-.059,.256)],-.25,-.228,tint=.565)
def collision():
    if flume:
        poly=[(-1.5,0),(1.5,0),(1.5,1),(1.076,1),(1.076,.53),(.90,.40),(-.90,.40),(-1.076,.53),(-1.076,1),(-1.5,1)]
        return prism('Static_'+key+'_Invert',poly,-1,1,collision=True)
    return prism('UCX_'+key+'_Sill',boxloop(-1.5,1.5,0,.4),-.25,.25,collision=True)
D=1. if flume else .25
for role,s in [('UP',1.),('DOWN',-1.)]:
    socket('INVERT_'+role,(0,D*s,.40))
    for tag,u in [('W',-1),('E',1)]:socket('RAIL_'+tag+'_'+role,(1.222*u,D*s,0.))
if flume:socket('READING_E',(1.494,0,.600))
tiers=[]
for tier in range(3):
    parent=empty(key+'_LOD'+str(tier),root);tiers.append(parent)
    part=empty('Assembly_'+str(tier),parent)
    if flume:waterway()
    else:lip()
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
        export_copyright='Skykeeper Refresh | Kai | SK-34')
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
