"""SK-22 • Apple Lane • Blender 4.3.2 • metres.
Blender +X down flume / along fence, +Z vertical. glTF +Y vertical, front +Z.
"""
import sys
from pathlib import Path
from mathutils import Vector as V
import bpy,bmesh,math,random,json
from math import tau,sin,cos
from hashlib import sha1
base=Path(__file__).resolve().parent.parent
key=sys.argv[sys.argv.index('--')+1];assert key in ('AGR-09','AGR-10')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.frame_start=1;sc.frame_end=241;sc.render.fps=24
def prop_atlas():
    m=bpy.data.materials.new('MAT-07.OrchardPine');m.use_nodes=True;m.use_backface_culling=True
    nodes=m.node_tree.nodes;link=m.node_tree.links.new
    s=nodes.get('Principled BSDF')
    def img(kind,y):
        t=nodes.new('ShaderNodeTexImage');t.location=(-1060,y);t.image=bpy.data.images.load(str(base/'maps'/f'Orchard_{kind}.png'))
        if kind!='base':t.image.colorspace_settings.name='Non-Color'
        t.image.pack()
        return t.outputs[0]
    v=nodes.new('ShaderNodeVertexColor');v.layer_name='Tints';v.location=(-740,250)
    mul=nodes.new('ShaderNodeMixRGB');mul.location=(-350,470);mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1
    link(img('base',555),mul.inputs[1]);link(v.outputs[0],mul.inputs[2]);link(mul.outputs[0],s.inputs['Base Color'])
    sep=nodes.new('ShaderNodeSeparateColor');sep.location=(-596,46);link(img('orm',119),sep.inputs[0]);link(sep.outputs[1],s.inputs['Roughness']);link(sep.outputs[2],s.inputs['Metallic'])
    nr=nodes.new('ShaderNodeNormalMap');nr.location=(-594,-271);nr.inputs['Strength'].default_value=.77;link(img('normal',-293),nr.inputs[1]);link(nr.outputs[0],s.inputs['Normal'])
    m['primary']='MAT-07';m['accent']='MAT-04 + MAT-03 small fittings';m['texelsPerMetre']=256
    return m
mat=prop_atlas()
def empty(name,par=None,loc=(0,0,0)):
    q=bpy.data.objects.new(name,None);sc.collection.objects.link(q);q.parent=par;q.location=loc;q.empty_display_size=.055
    return q
root=empty(key);root['catalogue']='L1';root['grade_m']=0.
sockets=[]
def socket(k,p):sockets.append(empty("SOCKET_"+k,root,p))
BANDS={'pine':(.515,.981),'end':(.322,.487),'brass':(.141,.303),'tile':(.015,.121)}
def create(name,par,verts,faces,maps,stain):
    v=[tuple(V(p)-par.location)for p in verts]
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],faces);mesh.update()
    assert not mesh.validate(),name
    mesh.materials.append(mat);uv=mesh.uv_layers.new(name='Atlas256');tint=mesh.color_attributes.new(name='Tints',type='FLOAT_COLOR',domain='CORNER')
    uv=mesh.uv_layers.get("Atlas256");tint=mesh.color_attributes.get("Tints")
    rr=random.Random(int(sha1(name.encode()).hexdigest()[:10],16))
    for poly,(kind,coords,brightness) in zip(mesh.polygons,maps):
        lo,hi=BANDS[kind];mn=min(a for a,b in coords);mx=max(a for a,b in coords)
        vmin=min(b for a,b in coords);vmax=max(b for a,b in coords)
        assert (mx-mn)*.25<.975 and (vmax-vmin)*.25<hi-lo,(name,kind,coords)
        offx=rr.uniform(.012, .988-(mx-mn)*.25);offy=rr.uniform(lo,hi-(vmax-vmin)*.25)
        for idx,(a,b) in zip(poly.loop_indices,coords):
            uv.data[idx].uv=(offx+(a-mn)*.25,offy+(b-vmin)*.25)
            z=verts[mesh.loops[idx].vertex_index][2]
            damp=max(0,min(1,(.25-z)*4.2)) if kind in ('pine','end') else 0
            light=brightness*stain
            tint.data[idx].color=tuple(min(1,c*light)for c in (1-.49*damp,1-.38*damp,1-.31*damp))+(1.,)
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>1e-10,name
    bm.to_mesh(mesh);bm.free();mesh.update()
    o=bpy.data.objects.new(name,mesh);sc.collection.objects.link(o);o.parent=par
    return o
def beam(name,a,b,w,h,tone=.91,bev=.006,kind='pine',sides=None,par=None):
    if par is None:par=fixed
    a,b=V(a),V(b);u=(b-a).normalized();axis=V((0,0,1)) if abs(u.z)<.99 else V((0,-1,0));v=axis.cross(u).normalized();t=u.cross(v)
    x=w/2;y=h/2;d=min(bev,x*.6,y*.6) if tier==0 else 0.
    if sides:shape=[(x*cos(tau*i/sides),y*sin(tau*i/sides)) for i in range(sides)]
    elif d:shape=[(-x+d,-y),(x-d,-y),(x,-y+d),(x,y-d),(x-d,y),(-x+d,y),(-x,y-d),(-x,-y+d)]
    else:shape=[(-x,-y),(x,-y),(x,y),(-x,y)]
    n=len(shape);verts=[tuple(p+v*i+t*j)for p in (a,b)for i,j in shape];faces=[];maps=[]
    l=(b-a).length
    for i in range(n):
        j=(i+1)%n;faces.append((i,j,n+j,n+i))
        width=math.dist(shape[i],shape[j]);maps.append((kind,[(0,0),(0,width),(l,width),(l,0)],1.22 if d and i%2 and not sides else 1.))
    for offset in (0,n):
        faces.append([offset+i for i in range(n)]);maps.append(('end' if kind=='pine' else kind,shape if w>=h else [(y,x)for x,y in shape],.90))
    return create(name,par,verts,faces,maps,tone)
def solid(name,verts,kind='pine',shade=.95):
    # Two matching loops, including pitched or raked stock. Planar wood grain remains longitudinal.
    n=len(verts)//2;faces=[];maps=[]
    def face(seq,brightness=1.,end=False):
        ps=[V(verts[k]) for k in seq]
        u=(ps[1]-ps[0]).normalized()
        v=(ps[-1]-ps[0]);v=(v-u*u.dot(v)).normalized()
        ab=[(u.dot(p-ps[0]),v.dot(p-ps[0]))for p in ps]
        if max(p[1]for p in ab)-min(p[1]for p in ab)>max(p[0]for p in ab)-min(p[0]for p in ab):ab=[(b,a)for a,b in ab]
        maps.append(('end' if end and kind=='pine' else kind,ab,brightness));faces.append(seq)
    face(list(range(n)),.97);face(list(range(n,2*n)))
    for i in range(n):
        j=(i+1)%n;face([i,j,j+n,i+n],.90 if i%2 else .97,i%2==1)
    return create(name,fixed,verts,faces,maps,shade)
def slab(name,a,b,c,d,top,thick,kind='pine',shade=.95):
    solid(name,[(x,y,top(x,y)+dz)for dz in (-thick,0) for x,y in [(a,c),(b,c),(b,d),(a,d)]],kind,shade)
def panel(name,section,y0,y1,kind='pine',shade=.94):
    solid(name,[(x,y,z)for y in (y0,y1)for x,z in section],kind,shade)
def pin(name,x,y,z,depth,d,kind='brass',n=8,tone=.89):
    beam(name,(x,y-.5*depth,z),(x,y+.5*depth,z),d,d,tone,0,kind,n)
def rose(name,x,y,z,r,side):
    # Pressed sun medallion: brass rim / lapis field, pip and alternating rays.
    pin(name+' rim',x,y,z,.010,2*r,'brass',16 if not tier else 8)
    pin(name+' enamel',x,y+.006*side,z,.006,1.73*r,'tile',16 if not tier else 8)
    pin(name+' eye',x,y+.011*side,z,.006,.63*r,'brass',10 if not tier else 6)
    if not tier:
        for i in range(8):
            a=tau*i/8;run=.73 if i%2==0 else .59
            u=lambda dr,da=0:(x+r*dr*sin(a+da),z+r*dr*cos(a+da))
            panel(name+' ray.'+str(i),[u(.35),u(.48,.137),u(run),u(.48,-.137)],y+.0089*side,y+.011*side,'brass')
def fence():
    # 3 m portable woven hurdle. Ends have opposed crowned coping, not duplicate end faces.
    for s,n in ((-1,'West'),(1,'East')):
        x=1.4375*s
        beam(n+' stile',(x,0,.0),(x,0,.93),.108,.086,.92,.009)
        beam(n+' shoe',(x,0,0),(x,0,.085),.118,.1,.71,.009,'brass')
        if tier<2:
            beam(n+' wainscot',(x,0,.864),(x,0,.899),.116,.096,.94,.005,'brass')
            beam(n+' dado',(x,0,.907),(x,0,.948),.119,.096,.78,.004)
            # Splayed four-sided gilded cap narrows to a central spine.
            solid(n+' crown',[(x+i*d,y*w,h)for h,d,w in [(.942,.0625,.05),(1.,.022,.016)] for i,y in [(-1,-1),(1,-1),(1,1),(-1,1)]],'brass')
            for side in (-1,1):
                y=side*.0455;name=n+(' path' if side<0 else ' row')
                panel(name+' inlay',[(x-.028,.33),(x+.028,.33),(x+.028,.664),(x,.717),(x-.028,.664)],side*.042,side*.047,'tile')
                if not tier:
                    panel(name+' seed',[(x,.556),(x+.018,.619),(x,.679),(x-.018,.619)],side*.046,side*.049,'brass')
                    for h in (.376,.428,.48):
                        beam(name+' tick',(x-.019,y+side*.002,h),(x+.019,y+side*.002,h),.004,.007,.97,0,'brass')
                    for h in (.17,.82):pin(name+' dog',x,y,h,.008,.037,'brass',8)
        else:
            solid(n+' crown',[(x+i*d,y*w,h)for h,d,w in [(.925,.0625,.05),(1.,.022,.016)] for i,y in [(-1,-1),(1,-1),(1,1),(-1,1)]],'brass')
        # A bend let into the king post; half-depth diagonals sit in alternating rebates.
        beam(n+' rail',(.014*s,0,.696),(x,0,.824),.067,.091,.90,.009)
        beam(n+' brace',(.047*s,.016,.192),(1.32*s,.016,.78),.033,.064,.73,.006)
        if tier<2:
            beam(n+' return',(.143*s,-.016,.672),(1.29*s,-.016,.208),.033,.045,.94,.006)
            beam(n+' mullion',(.746*s,0,.178),(.746*s,0,.765),.073,.074,.89,.007)
            for h in (.17,.449,.757):
                pin(n+' trunnel',.746*s,0,h,.083,.028,'brass',8 if not tier else 6)
            if not tier:
                for f in (.326,1.136):
                    beam(n+' reed',(s*f,0,.187),(s*f,0,.686+f*.09),.042,.057,.87,.004)
                    for h in (.174,.692+f*.09):pin(n+' rail rose',s*f,0,h,.076,.023,'brass',6)
                # Narrow gleam follows the rail, interrupted at tenons.
                beam(n+' fillet',(s*.095,0,.747),(s*1.385,0,.862),.051,.014,.86,.003,'brass')
    beam('Sole',(-1.433,0,.17),(1.433,0,.17),.067,.097,.81,.01)
    beam('King post',(0,0,.141),(0,0,.834),.144,.066,.96,.008)
    beam('Saddle',(0,0,.778),(0,0,.809),.174,.085,.85,.004,'brass')
    if tier<2:
        beam('Heart board',(0,0,.49),(0,0,.753),.208,.068,.86,.006)
        for s in (-1,1):
            rose('Noon' if s<0 else 'Dawn',0,.035*s,.617,.091,s)
            if not tier:
                for h in (.17,.337,.417):pin('Rivet',0,.034*s,h,.012,.025)
    else:pin('Eye',0,0,.623,.08,.132,'tile',6)
def bed(x,y):
    # Twin-plane invert falls 80 mm/m to the east and 190 mm/m from each side.
    return .240-.080*x+.19*abs(y)
def trough():
    for s,n in ((-1,'Path'),(1,'Row')):
        y=s*.281
        slab(n+' invert',-.956,.794,0,s*.267,bed,.054,shade=.78)
        slab(n+' scupper',.794,1,0,s*.077,bed,.035,'brass',.82)
        # Inclined apron bears on bed. End caps and fascia seal sloped side returns.
        p=lambda x:bed(x,.255)-.041
        panel(n+' lower strake',[(-.958,p(-.958)),(.79,p(.79)),(.79,.397),(-.958,.397)],s*.25,s*.315,shade=.80)
        if tier<2:
            for j,h in enumerate([.440,.526]):
                beam(n+' wale.'+str(j),(-.958,y,h),(.79,y,h),.064,.086,.95 if j else .85,.005)
        else:
            beam(n+' wale',(-.958,y,.482),(.79,y,.482),.064,.17,.90,0)
        beam(n+' churn lip',(-1.,s*.299,.582),(.8,s*.299,.582),.102,.036,.97,.005)
        # Visible spill slot 128 mm W, crown 273 mm, V invert. No plug in mesh.
        if tier<2:
            beam(n+' jamb',(.761,s*.164,.158),(.761,s*.164,.566),.066,.2,.93,.005)
            beam(n+' chute return',(.783,s*.071,.204),(1-.002,s*.071,.1868),.012,.047,.86,.001,'brass')
        else:
            beam(n+' chute return',(.783,s*.071,.204),(.998,s*.071,.1868),.012,.047,.86,0,'brass')
            beam(n+' jamb',(.761,s*.164,.158),(.761,s*.164,.566),.066,.2,.93,0)
        # Exposed dry timbers, top return and foot on two separate trestles.
        for x,id in [(-.619,'03'),(.523,'10')]:
            if tier<2:
                beam(n+' knee.'+id,(x,s*.285,.084),(x,s*.285,.58),.116,.102,.91,.009)
                for z,h in ((.139,.024),(.521,.031)):
                    beam(n+' cinch.'+id,(x,s*.285,z),(x,s*.285,z+h),.13,.113,.87,.004,'brass')
                if not tier:
                    for z in (.319,.485):pin(n+' pin.'+id,x,s*.335,z,.021,.037,'brass',8)
                    beam(n+' key.'+id,(x,s*.338,.335),(x,s*.338,.455),.042,.008,.99,.001,'tile')
        if not tier:
            for x in (-.916,.746):
                beam(n+' strap',(x,s*.318,p(x)+.013),(x,s*.318,.581),.048,.018,.85,.003,'brass')
                for h in (p(x)+.046,.511):pin(n+' strap stud',x,s*.328,h,.011,.025,'brass',6,.63)
        if tier<2:
            x=-.058;h=.448
            panel(n+' crest',[(x-.156,h),(x-.086,h-.096),(x+.086,h-.096),(x+.156,h),(x+.086,h+.096),(x-.086,h+.096)],s*.308,s*.323,shade=.66)
            rose(n+' sun',x,s*.325,h,.084,s)
            if not tier:
                for side in (-1,1):
                    u=x+.12*side
                    panel(n+' verge',[(u,.503),(u+side*.278,.481),(u+side*.334,.446),(u,.446)],s*.31,s*.317,'tile')
                    beam(n+' verge seam',(u,s*.318,.445),(u+side*.334,s*.318,.445),.006,.010,.93,.001,'brass')
    # Head wall and outlet lintel. Short end mitres butt into the long rims.
    beam('Head',(-.964,0,.245),(-.964,0,.57),.072,.526,.91,.003)
    beam('Header',(.761,0,.273),(.761,0,.568),.066,.14,.88,.003)
    for x in (-.964,.764):beam('End bead',(x,-.248,.582),(x,.248,.582),.072,.036,.88,.004)
    for x,n in [(-.619,'West'),(.523,'East')]:
        # Saddle top is a pair of pitched bearers fitted into the V; recess supports no floating legs.
        z=bed(x,0)-.054
        if tier<2:
            beam(n+' foot',(x,-.341,.049),(x,.341,.049),.148,.098,.71,.009)
            for s in (-1,1):
                slab(n+' riser',x-.061,x+.061,0,.251*s,lambda x,y:bed(x,y)-.052,z-.048,shade=.74)
                # Riser tails on upper side need a solid foot to the bearing line.
                beam(n+' sill',(x,.176*s,.120),(x,.290*s,.120),.127,.071,.75,.004)
                if not tier:
                    beam(n+' shoe',(x,.29*s,.0),(x,.29*s,.031),.153,.111,.69,.006,'brass')
        else:
            beam(n+' support',(x,0,0),(x,0,z+.014),.139,.674,.70,0)


if key=='AGR-09':
    dims=(3,.1,1);work=fence
    for s,k in [(-1,'W'),(1,'E')]:
        socket('BAY_'+k,(1.5*s,0,0));socket('FOOT_'+k,(1.4375*s,0,0))
else:
    dims=(2,.7,.6);work=trough
    socket('INVERT',(-.92,0,bed(-.92,0)));socket('OUTFALL',(1,0,bed(1,0)))
    for x,k in [(-.619,'W'),(.523,'E')]:socket('SILL_'+k,(x,0,0))
tiers=[]
for tier in range(3):
    parent=empty(key+'_LOD'+str(tier),root);tiers.append(parent)
    fixed=empty('Assembly_'+str(tier),parent)
    work()
    print('COUNT',key,tier,len(fixed.children),sum(len(f.vertices)-2 for o in fixed.children for f in o.data.polygons),flush=True)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,dims[2]*.5))
col=bpy.context.object;col.name='UCX_'+key+'_Block';col.dimensions=dims
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);col.parent=root;col.hide_render=True;col.display_type='WIRE'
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
        export_copyright='Skykeeper Refresh | Kai | SK-22')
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
