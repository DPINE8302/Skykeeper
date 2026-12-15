"""AGR-12 · hand-operated orchard sluice • Blender 4.3.2 • dimensions in metres.
Across +X; Blender +Z vertical; flow into -Y. glTF +Y vertical; flow +Z.
"""
from pathlib import Path
from mathutils import Vector as V
import bpy,bmesh,math,random,json
from math import tau,sin,cos
from hashlib import sha1
base=Path(__file__).resolve().parent.parent
key='AGR-12'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.frame_start=1;sc.frame_end=241;sc.render.fps=24
def prop_atlas():
    m=bpy.data.materials.new('MAT-07.OrchardPine.AGR12');m.use_nodes=True;m.use_backface_culling=True
    nodes=m.node_tree.nodes;link=m.node_tree.links.new
    s=nodes.get('Principled BSDF')
    def img(kind,y):
        t=nodes.new('ShaderNodeTexImage');t.location=(-1060,y);t.image=bpy.data.images.load(str(base/'maps'/f'{key}_{kind}.png'))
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
root=empty(key);root['catalogue']='L1';root['consumer']='L-06';root['grade_m']=0.
C=-.063
sockets=[empty('SOCKET_'+n,root,p)for n,p in [('LOW_MARK',(-.779,-.185,.316)),('USE',(-.70,-.60,.492)),('INLET',(0,.225,.112)),('OUTLET',(0,-.225,.112)),('SEAT',(0,.055,.112))]]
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
            damp=max(0,min(1,(.39-z)*3.1)) if kind in ('pine','end') else 0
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
        faces.append([offset+i for i in range(n)]);maps.append(('end' if kind=='pine' else kind,shape,.90))
    return create(name,par,verts,faces,maps,tone)
def turn(name,x,y,z,ri,ro,h,n,parent,shade=.98):
    # Hollow annular bushing or wheel with radiused rim. No central obstruction.
    u=h*.5
    profile=[(ri,-u),(ro,-u),(ro,u),(ri,u)] if tier>0 or n<12 else [(ri,-.58*u),(ri+.004,-u),(ro-.006,-u),(ro,-.42*u),(ro,.42*u),(ro-.006,u),(ri+.004,u),(ri,.58*u)]
    return revolve(name,x,y,z,profile,n,parent,shade)
def revolve(name,x,y,z,profile,n,parent,shade=1):
    verts=[];faces=[];maps=[];p=len(profile)
    for i in range(n):
        v=tau*i/n
        verts.extend((x+r*cos(v),y+r*sin(v),z+b)for r,b in profile)
    for i in range(n):
        for j in range(p):
            k=(j+1)%p;l=(i+1)%n
            ii=(i*p+j,l*p+j,l*p+k,i*p+k);faces.append(ii)
            a,b,c,d=[V(verts[q])for q in ii];h=(a-d).length;w=(a-b).length;w2=(c-d).length
            maps.append(('brass',[(0,0),(w,0),((w+w2)*.5,h),((w-w2)*.5,h)],1 if j else .79))
    return create(name,parent,verts,faces,maps,shade)
def spiral():
    # 50 mm lead, 13 turns. Clockwise rotor sends fixed travelling nut upward.
    p=3;n=13*7;verts=[];faces=[];maps=[]
    for i in range(n+1):
        a=i*tau/7
        for r,d in [(.0215,-.011),(.033,0),(.0215,.011)]:
            verts.append((r*cos(a),C+r*sin(a),.648+a/tau*.05+d))
    for i in range(n):
        for j in range(3):
            k=(j+1)%3;q=[3*i+j,3*(i+1)+j,3*(i+1)+k,3*i+k];faces.append(q)
            a,b,c,d=[V(verts[h])for h in q];w=(a-b).length;w2=(c-d).length;h=(d-a).length
            maps.append(('brass',[(0,0),(w,0),((w+w2)*.5,h),((w-w2)*.5,h)],[.71,1.,.44][j]))
    for j in (0,n):
        faces.append([3*j+i for i in range(3)]);maps.append(('brass',[(0,0),(.011,.012),(0,.022)],.77))
    create('Lead.13x50',rotor,verts,faces,maps,.90)
def frame():
    beam('Sill',(-.50,.055,.056),(.50,.055,.056),.298,.112,.72,.007)
    for s in [-1,1]:
        k='West' if s<0 else 'East'
        beam(k+' Foot',(.615*s,0,.078),(1*s,0,.078),.45,.156,.79,.018)
        beam(k+' Post',(.783*s,.028,.156),(.783*s,.028,1.253),.334,.314,.96,.024)
        beam(k+' GuideBack',(.585*s,.151,0.),(.585*s,.151,1.253),.17,.096,.67,.009)
        beam(k+' GuideFront',(.585*s,-.041,0.),(.585*s,-.041,1.253),.170,.096,.78,.009)
        if tier<2:
            beam(k+' Primary',(.78*s,-.142,.18),(.78*s,-.142,1.239),.222,.034,.84,.011)
            for j,z in enumerate([.202,1.212]):
                beam(k+' Fascia.'+str(j),(.651*s,-.168,z),(.962*s,-.168,z),.04,.069,.86,.005,'brass')
                if tier==0:
                    for idx in (.691,.924):beam(k+f' Pin.{j}.{idx}',(s*idx,-.185,z),(s*idx,-.204,z),.031,.031,.70,0,'brass',6)
            beam(k+' Cap',(.517*s,.031,1.441),(.967*s,.031,1.441),.325,.112,.72,.013)
            beam(k+' Crown',(.535*s,.026,1.512),(.946*s,.026,1.512),.273,.032,.97,.005,'brass')
            beam(k+' Inset',(.779*s,-.165,.308),(.779*s,-.165,1.121),.128,.017,.96,.004,'tile')
            if tier==1:
                beam(k+'.Low',(.720*s,-.179,.316),(.838*s,-.179,.316),.012,.020,.97,0,'brass')
            if tier==0:
                for q in [-1,1]:beam(k+' Liner.'+str(q),(.779*s+.067*q,-.168,.303),(.779*s+.067*q,-.168,1.126),.008,.018,.95,0,'brass')
                for j,z in enumerate((.316,.414,.515,.614,.713)):
                    w=.118 if not j else .054
                    beam(k+'.Level.'+str(j),(.779*s-w*.5,-.179,z),(.779*s+w*.5,-.179,z),.012,.020 if j==0 else .011,.94,0,'brass')
                # Set a solid registration diamond above the level scale.
                beam(k+' Beacon',(.779*s,-.172,.984),(.779*s,-.188,.984),.098,.149,.99,0,'brass',4)
    beam('Lintel',(-.983,.093,1.319),(.983,.093,1.319),.158,.132,.88,.013)
    if tier<2:
        beam('Frieze',(-.496,.006,1.32),(.496,.006,1.32),.03,.081,.91,.006,'tile')
        for s in [-1,1]:
            beam('Key.'+str(s),(.063*s,C,1.317),(.063*s,.055,1.317),.026,.089,.89,0,'brass')
        turn('Bearing',0,C,1.318,.040,.073,.10,10 if tier==0 else 6,fixed)
def slide():
    if tier==2:
        beam('Leaf',(-.597,.055,.425),(.597,.055,.425),.092,.626,.79,0,par=trav)
        beam("Yoke",(-.074,-.007,.674),(.074,-.007,.674),.064,.089,.95,0,"brass",par=trav)
    else:
        cuts=[.112,.233,.370,.492,.616,.738]
        for i,(a,b)in enumerate(zip(cuts,cuts[1:])):
            beam('Panel.'+str(i),(-.597,.055,(a+b)*.5),(.597,.055,(a+b)*.5),.092,b-a,[.66,.89,.79,.97,.73][i],.003,par=trav)
        for s in [-1,1]:
            if tier==0:
                beam('Heel.'+str(s),(.386*s,-.010,.128),(.386*s,-.010,.721),.082,.04,.69,.006,par=trav)
                for j,z in enumerate((.194,.665)):
                    beam(f'Heelpin.{s}.{j}',(.386*s,-.050,z),(.386*s,-.017,z),.039,.039,.99,0,'brass',6,trav)
        beam('Seat binding',(-.452,-.010,.127),(.452,-.010,.127),.032,.030,.76,.004,'brass',par=trav)
        beam('Lift bolster',(-.326,-.006,.654),(.326,-.006,.654),.034,.103,.84,.006,par=trav)
        if tier==0:
            # Two timber braces sloping down to the crossbar from the guide rails.
            for s in [-1,1]:
                beam('Brace.'+str(s),(.30*s,-.014,.20),(.041*s,-.014,.585),.032,.063,.71,.006,par=trav)
        turn('Nut',0,C,.684,.036,.065,.088,10 if tier==0 else 6,trav)
def actuator():
    n=10 if tier==0 else 8 if tier==1 else 5
    beam('Spindle',(0,C,.620),(0,C,1.56),.046,.046,.60,0,'brass',n,rotor)
    if tier==0:spiral()
    turn('Wheel rim',0,C,1.519,.121,.158,.033,18 if tier==0 else 12 if tier==1 else 6,rotor)
    for i in range(3 if tier<2 else 2):
        a=tau*i/6 if tier<2 else tau*i/4
        x=.13*cos(a);y=.13*sin(a)
        beam('Spoke.'+str(i),(-x,C-y,1.519),(x,C+y,1.519),.022,.026,.93,.005,'brass',par=rotor)
    if tier<2:
        beam('Hub',(0,C,1.466),(0,C,1.567),.089,.089,.96,0,'brass',n,rotor)
        beam('Jewel',(0,C,1.56),(0,C,1.579),.065,.065,.93,0,'tile',n,rotor)
    beam('Knob',(.135,C,1.526),(.135,C,1.6),.040,.040,.76,0,'brass',n,rotor)
def rig(i):
    for name,part,axis,start,stop in [('lift',trav,'location',.112,.612),('drive',rotor,'rotation_euler',0,-10*tau)]:
        for frame,value in [(1,start),(25,start),(121,stop),(145,stop),(241,start)]:
            getattr(part,axis)[2]=value;part.keyframe_insert(data_path=axis,index=2,frame=frame)
        action=part.animation_data.action;action.name=key+'.'+name+'.LOD'+str(i)
        for curve in action.fcurves:
            for pt in curve.keyframe_points:pt.interpolation='LINEAR'
    sc.frame_set(1)
tiers=[]
for tier in range(3):
    parent=empty(key+'_LOD'+str(tier),root);tiers.append(parent)
    fixed=empty('Fixed_'+str(tier),parent);trav=empty('Shutter_'+str(tier),parent,(0,.055,.112));rotor=empty('Drive_'+str(tier),parent,(0,C,0))
    frame();slide();actuator()
    tris=[sum(sum(len(f.vertices)-2 for f in o.data.polygons)for o in grp.children)for grp in (fixed,trav,rotor)]
    print('COUNT',tier,tris,sum(tris),flush=True)
    rig(tier)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,.80))
col=bpy.context.object;col.name='UCX_AGR-12_Block';col.dimensions=(2,.45,1.6)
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
        export_copyright='Skykeeper Refresh | Kai | SK-16')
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
    emit('' if not i else '_LOD'+str(i),[t]+list(t.children_recursive)+(sockets if not i else []),True)
emit('_Collision',[col],False)
