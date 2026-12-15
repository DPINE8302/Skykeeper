"""SK-19 • Finn • Blender 4.3.2. Execute with blender -b -t 2 -P source/build.py
Right-handed glTF metres throughout; convert external ship X,Y,Z into Z-up Blender X,-Z,Y once.
"""
from math import *
from pathlib import Path
import bpy, bmesh, numpy as np, os, json, sys, random, itertools
from mathutils import Vector as V
HERE=Path(__file__).resolve().parents[1]
os.chdir(HERE)
for d in ('source','qa','maps','exports','previews'):Path(d).mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.render.engine='CYCLES'
scene.cycles.samples=8
scene.render.image_settings.file_format='PNG'
bpy.context.preferences.edit.use_global_undo=False
ship=lambda v: V((v[0],-v[2],v[1]))
def node(name,p=(0,0,0),parent=None):
    ob=bpy.data.objects.new(name,None)
    scene.collection.objects.link(ob)
    ob.empty_display_size=.10
    ob.parent=parent;ob.location=ship(p)
    return ob
def color(t):
    return [((int(t[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4)]
def grain(name,n,rgb,strength):
    # Tileable, member-oriented pigment, long pores and elliptical knots.
    K={'pine':619,'oak':7,'teal':11,'brass':42,'slate':4}[name]
    rng=np.random.default_rng(K)
    x,z=np.meshgrid(np.arange(n,dtype='f')/n,np.arange(n,dtype='f')/n)
    t=z+.013*np.sin(2*pi*x+.75*np.sin(8*pi*z))+.003*np.sin(6*pi*x-4*pi*z)
    for a,b in [(0.34,.22),(.76,.69)]:
        m=np.sin(pi*(x-a))**2*.25+np.sin(pi*(z-b))**2*2
        t+=.2*np.sin(2*pi*(z-b))*np.exp(-m*15)
    f=np.sin(2*pi*t*37+np.sin(t*107)*3.6)+.57*np.sin(2*pi*t*91+np.sin(10*pi*x))
    f+=.9*np.sin(2*pi*t*11+.3*np.sin(6*pi*x))+.28*rng.normal(size=x.shape)
    f+=.4*np.sin(2*pi*t*150+np.sin(2*pi*z*16)*1.5)
    if name=='brass':f=1.4*np.sin(2*pi*z*72)+.52*rng.normal(size=x.shape)
    if name=='slate':f=.72*np.sin(x*16*pi)*np.sin(z*16*pi)+.27*rng.normal(size=x.shape)
    f+=.4*np.cos(2*pi*t*7)+.14*np.sin(2*pi*(t*421+x*4))
    v=np.clip(1.0+f*strength,.58,1.37)
    arr=np.empty((n,n,4),dtype='f')
    arr[:,:,:3]=np.clip(v[:,:,None]*np.array(color(rgb)),0,1);arr[:,:,3]=1
    # Float image, then encode to sRGB JPEG once and use the file that travels in GLB.
    img=bpy.data.images.new(name+'_lin',width=n,height=n,float_buffer=True,alpha=False)
    img.pixels.foreach_set(arr.ravel())
    img.filepath_raw=str(HERE/'maps'/(name+'.jpg'))
    img.file_format='JPEG'
    scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=96
    scene.view_settings.view_transform='Standard'
    img.save_render(img.filepath_raw,scene=scene)
    scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
    filepath=img.filepath_raw
    bpy.data.images.remove(img)
    img=bpy.data.images.load(filepath)
    return img
M={}; tiles={}
def mat(key,name,c,m,s,kind=None,tile=1.0,emiss=None):
    ma=bpy.data.materials.new(name);ma.use_nodes=True;ma.diffuse_color=tuple(color(c)+[1.])
    P=ma.node_tree.nodes.get('Principled BSDF')
    P.inputs['Metallic'].default_value=m;P.inputs['Roughness'].default_value=1-s
    P.inputs['Base Color'].default_value=ma.diffuse_color
    if kind:
        im=grain(kind,round(tile*512),c,{'pine':.087,'oak':.142,'teal':.077,'brass':.056,'slate':.068}[kind])
        tex=ma.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;tex.location=(-340,220)
        ma.node_tree.links.new(tex.outputs[0],P.inputs['Base Color'])
    if emiss:
        P.inputs['Emission Color'].default_value=(*color(emiss),1);P.inputs['Emission Strength'].default_value=2
    M[key]=ma;tiles[key]=tile
mat('p','MAT-07 • Pine','bd8c57',0,.26,'pine',1.5)
mat('g','MAT-04 • Brushed brass','ce973f',1,.66,'brass',.4)
mat('b','MAT-08 • Bronze','886136',1,.44)
mat('d','MAT-05 • Keel tar','362124',0,.40)
mat('l','MAT-03 • Lapis enamel','244788',0,.68)
mat('i','MAT-26 • Binding','d2aa6e',0,.18)
mat('c','MAT-26 • Solar print','f3dfb0',0,.18)
ma=M['c'];im=bpy.data.images.load(str(HERE/'maps/sailprint.jpg'))
tex=ma.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;tex.location=(-340,220)
ma.node_tree.links.new(tex.outputs[0],ma.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
mat('x','Collision only','B34860',0,.1)
stats={}
def packed_charts(mesh):
    # Independent face charts in a single normalized, non-overlapping secondary UV set.
    # UV0 is a 512px/m tile; UV1 is a unique, material-independent mask/bake layout.
    UV=mesh.uv_layers.new(name='Hero_unique')
    charts=[]
    for face in mesh.polygons:
        vs=[mesh.vertices[i].co for i in face.vertices]
        major=max((v-w for v,w in zip(vs,vs[1:]+vs[:1])),key=lambda d:d.length).normalized()
        minor=face.normal.cross(major).normalized()
        pts=[(v.dot(major),v.dot(minor)) for v in vs]
        lo=min(u for u,v in pts);bot=min(v for u,v in pts)
        charts.append((max(v for u,v in pts)-bot,max(u for u,v in pts)-lo,face.index,[(u-lo,v-bot) for u,v in pts]))
    charts.sort(reverse=True)
    margin=.004
    span=max(max(b for a,b,c,d in charts)+3*margin,sqrt(sum((a+2*margin)*(b+2*margin) for a,b,c,d in charts)))
    lines=[];x=y=h=0
    for ht,w,i,pts in charts:
        if x+w+2*margin>span: y+=h;x=h=0
        lines.append((i,x+margin,y+margin,pts));x+=w+margin*2;h=max(h,ht+2*margin)
    scale=max(y+h,span)
    for i,X,Y,pts in lines:
        for li,(u,v) in zip(mesh.polygons[i].loop_indices,pts):
            UV.data[li].uv=((X+u)/scale,(Y+v)/scale)
    mesh.uv_layers.active_index=0
    mesh.uv_layers[0].active_render=True
    return scale
class Build:
    def __init__(self,name):
        self.name=name;self.v=[];self.f=[];self.uv=[];self.m=[]
    def poly(self,indices,m,uv=None):
        seq=tuple(indices)
        if uv is None:
            vv=[self.v[i] for i in seq]
            axis=max((v-w for v,w in zip(vv,vv[1:]+vv[:1])),key=lambda d:d.length).normalized()
            normal=(vv[1]-vv[0]).cross(vv[-1]-vv[0]).normalized()
            ortho=normal.cross(axis)
            uv=[(p.dot(axis),p.dot(ortho)) for p in vv]
        s=tiles[m]
        self.f.append(seq);self.m.append(m);self.uv.append([(a/s,b/s) for a,b in uv])
    def sweep(self,rows,m,closed=False,cap=True,loop=False,ends=None):
        # General indexed strip sweep. All profile rows share their vertex order.
        r=rows; n=len(r[0]);N=len(r);start=len(self.v)
        for row in r:self.v.extend(V(pt) for pt in row)
        off=[0.0]*n; seeds=[0.0]
        for j in range(1,n+1):
            seeds.append(seeds[-1]+(V(r[0][j%n])-V(r[0][j-1])).length)
        for k in range(N-1+int(loop)):
            nxt=[off[j]+(V(r[k][j])-V(r[(k+1)%N][j])).length for j in range(n)]
            a=start+n*k;b=start+n*((k+1)%N)
            for j in range(n if closed else n-1):
                l=(j+1)%n; ctr=m(k,j) if callable(m) else m
                width=(V(r[k][l])-V(r[k][j])).length
                width2=(V(r[(k+1)%N][l])-V(r[(k+1)%N][j])).length
                # Local cross-member axes use row width rather than stretching at the ends.
                d=seeds[j];offset=seeds[j]*.527
                u=off[j]+offset;u2=u+(nxt[j]-off[j])
                self.poly((a+j,b+j,b+l,a+l),ctr,[(u,d),(u2,d),(u2,d+width2),(u,d+width)])
            off=nxt
        if closed and cap and not loop:
            ec=ends if ends else m(0,0) if callable(m) else m
            self.poly(range(start,start+n),ec);self.poly(range(start+n*N-1,start+n*(N-1)-1,-1),ec)
    def box(self,c,s,m,cut=0):
        # A mitred section beam, long grain on its longest dimension.
        a=max(range(3),key=lambda j:s[j]);b=(a+1)%3;d=(a+2)%3
        pts=rect(0,0,s[b],s[d],cut)
        def vec(t,x,y):
            p=list(c);p[a]+=t;p[b]+=x;p[d]+=y;return p
        self.sweep([[vec(t,x,y) for x,y in pts] for t in (-s[a]/2,s[a]/2)],m,True)
    def rod(self,a,b,r,m,n=8,r2=None):
        a=V(a);b=V(b);v=(b-a).normalized();p=v.orthogonal().normalized();q=v.cross(p)
        self.sweep([[c+(cos(j*tau/n)*p+sin(j*tau/n)*q)*R for j in range(n)] for c,R in ((a,r),(b,r2 or r))],m,True)
    def finish(self,parent=None,at=(0,0,0),coll=False):
        if not self.v:return
        me=bpy.data.meshes.new(self.name)
        me.from_pydata([ship(v)-ship(at) for v in self.v],[],self.f);me.update()
        keys=sorted(set(self.m))
        for k in keys:me.materials.append(M[k])
        layer=me.uv_layers.new(name='Grain_512')
        for i,poly in enumerate(me.polygons):
            poly.material_index=keys.index(self.m[i])
            for li,coord in zip(poly.loop_indices,self.uv[i]):layer.data[li].uv=coord
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
        bm.normal_update()
        for face in bm.faces:face.smooth=True
        for ed in bm.edges:
            if ed.is_manifold:ed.smooth=ed.calc_face_angle(0)<radians(24)
        bm.to_mesh(me);bm.free();me.update()
        tx=packed_charts(me)
        ob=bpy.data.objects.new(self.name,me);scene.collection.objects.link(ob);ob.location=ship(at);ob.parent=parent
        ob['shipId']=self.name.split('_')[0]
        if coll:ob.display_type='WIRE';ob.hide_render=True
        verts=np.array(self.v)
        stats[self.name]={'triangles':sum(len(f)-2 for f in self.f),'sizeXYZ':np.round(np.ptp(verts,axis=0),5).tolist(),'uv1_metres_per_tile':round(tx,4)}
        return ob
def rect(x,y,w,h,r=0):
    r=min(w*.39,h*.39,r)
    a=x-w/2;b=x+w/2;c=y-h/2;d=y+h/2
    return [(a+r,c),(b-r,c),(b,c+r),(b,d-r),(b-r,d),(a+r,d),(a,d-r),(a,c+r)] if r>0 else [(a,c),(b,c),(b,d),(a,d)]
def line(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]
def lvl(a,b,c):
    return (a,b,c)[LOD]
def clamp(x):return max(0,min(1,x))

def finish(obs,name,animated=False):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    bpy.ops.export_scene.gltf(filepath=str(HERE/'exports'/(name+'.glb')),export_format='GLB',export_yup=True,export_texcoords=True,export_tangents=True,export_extras=True,use_selection=True,export_cameras=False,export_lights=False,export_animations=animated,export_animation_mode='SCENE',export_anim_scene_split_object=False,export_force_sampling=True,export_frame_range=True)
def turn(F,a,p,profile,m,n=None):
    # Indexed lathe, orientation p around axis a. Profile axial offsets paired with radii.
    if n is None:n=lvl(28,16,8)
    def point(d,r,t):
        q=list(p);q[a]+=d;q[(a+1)%3]+=r*cos(t);q[(a+2)%3]+=r*sin(t);return q
    F.sweep([[point(d,r,i*tau/n) for i in range(n)] for d,r in profile],m,True)
def annulus(F,a,p,profile,m,n=None):
    if n is None:n=lvl(48,24,12)
    def point(d,r,t):
        q=list(p);q[a]+=d;q[(a+1)%3]+=r*cos(t);q[(a+2)%3]+=r*sin(t);return q
    F.sweep([[point(d,r,i*tau/n) for d,r in profile] for i in range(n)],m,True,False,True)
def hide(obs):
    for o in obs:o.hide_set(True);o.hide_render=True
def profile(*args):return args[LOD]
def axes(a,b):
    v=(V(b)-V(a)).normalized()
    u=v.orthogonal().normalized();w=v.cross(u).normalized()
    return v,u,w
def spindle(F,a,b,rows,m,n):
    v,u,w=axes(a,b)
    F.sweep([[V(a)+v*d+r*(u*cos(tau*j/n)+w*sin(tau*j/n)) for j in range(n)] for d,r in rows],m,True)
def ball(F,c,r,m,detail=None):
    N=detail or lvl(16,12,8);ns=lvl(8,6,4)
    turn(F,1,c,[(r*sin(t),r*cos(t)) for t in line(-1.54,1.54,ns)],m,N)
def smooth(t):return t*t*(3-2*t)
scene.frame_start=1;scene.frame_end=61;scene.render.fps=30
B=2.085+1.095*.218
H=7.29
D=.214
A=atan(.218)
AH=atan((9.915-H)/3.72)
L=hypot(3.72,9.915-H)
def head(t):return H-B+(.60-(H-B))*t,AH+(A-AH)*t
def sy(n):return 'L%d'%LOD
def mast():
    stem='SHP-04';s=sy(LOD)
    root=node(stem+'_MastFoot')
    root['socket']='SKT_MastFoot';root['units']='m';root['binding']='Keep one Cutter_WL'
    joint=node('SKT_Sail',(D,B,0),root);joint.rotation_euler.z=pi/2
    joint['match']='SHP-05 • local X points toward stern, Z starboard'
    headrunner=node('SKT_TravellingRing',(0,H,0),root)
    F=Build('SHP-04_Pine_'+s);n=lvl(24,16,8)
    if LOD<2:turn(F,1,(0,0,0),[(.05,.092),(.245,.113),(1.85,.095),(2.38,.094),(2.55,.090),(7.55,.076),(9.70,.058),(9.87,.051)],'p',n)
    else:turn(F,1,(0,0,0),[(.15,.111),(2.46,.094),(9.80,.061)],'p',n)
    foot=profile([(0,.132),(.013,.14),(.053,.14),(.066,.122),(.159,.122),(.173,.135),(.191,.135),(.20,.123),(.228,.119),(.237,.109)],[(0,.14),(.057,.14),(.066,.122),(.16,.122),(.186,.135),(.22,.118)],[(0,.14),(.224,.124)])
    turn(F,1,(0,0,0),foot,lambda j,k:'b' if j==3 else 'g',n)
    if LOD<2:
        for j in range(lvl(10,8,8)):
            a=tau*j/lvl(10,8,8);V0=V((cos(a),0,sin(a)));p=V((0,.112,0))
            F.rod(p+.118*V0,p+.135*V0,.017,'g',6)
        # Short, tarred seizings at the belaying zone, separated by a lapis register.
        for y in [.34,1.17,1.425,2.06,8.61,9.66]:
            R=.111-(y-.34)*.005
            m='d' if y in [.34,9.66,2.06] else 'g'
            turn(F,1,(0,y,0),[(-.028,R+.004),(-.020,R+.009),(.020,R+.009),(.028,R+.004)] if LOD==0 else [(-.026,R+.008),(.026,R+.008)],m,n)
        turn(F,1,(0,1.296,0),[(-.116,.108),(.116,.108)],'l',n)
        # Narrow meridian inlay follows the crew-facing face only.
        for X in [-.019,.019]:
            F.rod((X,1.19,-.105),(X,1.40,-.105),.0038,'g',6)
        for a in [0,pi,pi/2,3*pi/2]:
            p=V((sin(a),0,cos(a)));c=V((0,1.293,0))
            F.rod(c+p*.105,c+p*.121,.030,'b',10)
            F.rod(c+p*.118,c+p*.124,.021,'g',10)
        for h0,x in [(.43,.115),(1.61,.106)]:
            for i in range(lvl(8,3,1)):
                Y=h0+i*lvl(.013,.030,.030)
                turn(F,1,(0,Y,0),[(-.006,x-.004),(0,x),(.006,x-.004)] if not LOD else [(-.014,x),(.014,x)],'d',lvl(16,12,8))
        # Two brass cleats receive the halyard. All protrusions sit inside the 280 mm envelope.
        for sgn in [-1,1]:
            F.box((0,.914,sgn*.111),(.047,.172,.022),'b',.006)
            F.rod((0,.777,sgn*.127),(0,1.05,sgn*.127),.0115,'g',8)
            for h in [.878,.947]:
                F.rod((0,h,sgn*.112),(0,h,sgn*.13),.014,'g',8)
        for X in [-.076,.076]:
            F.rod((X,1.545,-.084),(X,2.062,-.084),.0072,'i',6)
            F.rod((X,8.60,-.082),(X,9.73,-.076),.0072,'i',6)
            for y,r in [(1.563,.114),(2.062,.105),(8.61,.091),(9.73,.098)]:
                F.rod((X*.42,y,-r*.51),(X,y,-.088),.012,'b',8)
    def traveler(G,h):
        prof=profile([(-.132,.103),(-.119,.127),(-.093,.127),(-.086,.116),(-.069,.135),(-.046,.14),(.046,.14),(.069,.135),(.086,.116),(.094,.127),(.118,.127),(.132,.103)],[(-.122,.116),(-.10,.127),(-.06,.14),(.06,.14),(.10,.127),(.122,.116)],[(-.104,.14),(.104,.14)])
        annulus(G,1,(0,h,0),prof+[(prof[-1][0],.099),(prof[0][0],.099)],lambda j,k:'b' if k in [2,3,7,8] else 'g',n)
        if LOD<2:
            for j in [1,2,3]:
                theta=j*pi/2
                F0=V((cos(theta),0,sin(theta)));p=V((0,h,0))
                G.rod(p+F0*.134,p+F0*.139,.031,'b',8)
    traveler(F,B)
    # Masthead cap, ringed socket, smooth finial.
    turn(F,1,(0,0,0),profile([(9.713,.068),(9.736,.101),(9.79,.112),(9.812,.104),(9.833,.058),(9.865,.071)],[(9.71,.061),(9.77,.111),(9.82,.060),(9.864,.063)],[(9.71,.095),(9.818,.071),(9.86,.061)]),'g',n)
    ball(F,(0,9.912,.0),.088,'g')
    if LOD==2:F.rod((.055,9.769,0),(.128,9.769,0),.023,'b',6)
    if LOD<2:
        for j in range(4):
            a=tau*j/4;P=V((cos(a),0,sin(a)));p=V((0,9.769,0));F.rod(p+.085*P,p+.128*P,.021,'b',8)
    T=Build('SHP-04_Sleeve_'+s);traveler(T,0)
    return [root,joint,headrunner,F.finish(root),T.finish(headrunner)]
def spar(F,r0,r1,upper=False):
    # Local +X spar, rotates around its heel. The finished socket stays clear of the traveller.
    n=lvl(16,12,8)
    profile0=[(r0+.024,.052),(-.090,.068),(-.045,.071),(.045,.071),(.233,.066),(r1-.224,.052),(r1-.020,.05)] if not upper else [(r0,.068),(.027,.071),(.233,.066),(r1-.224,.052),(r1-.020,.05)]
    if LOD==2:profile0=[profile0[0],profile0[-1]]
    turn(F,0,(0,0,0),profile0,'p',n)
    for h,dt in [(r0,1),(r1,-1)]:
        if dt==1 and upper:continue
        start=len(F.v);ball(F,(h,0,0),.085,'g',n)
        q=-(AH if upper else A)
        for i in range(start,len(F.v)):
            X,Y,Z=F.v[i];F.v[i]=V((h+(X-h)*cos(q)-Y*sin(q),(X-h)*sin(q)+Y*cos(q),Z))
        if LOD!=2:
            turn(F,0,(0,0,0),sorted([(h+dt*.067,.052),(h+dt*.079,.076),(h+dt*.148,.072),(h+dt*.164,.056)]),'b',n)
            turn(F,0,(0,0,0),sorted([(h+dt*.100,.076),(h+dt*.134,.076)]),'g',n)
    if LOD!=2:
        for d in line(.47,r1-.47,lvl(4,2,2))+([] if upper else [-.622,-.97]):
            R=.072-.011*d/r1
            turn(F,0,(d,0,0),[(-.036,R),(-.030,R+.013),(.030,R+.013),(.036,R)] if not LOD else [(-.033,R+.008),(.033,R+.008)],'g',n)
            if not LOD:
                for offset in [-.054,.054]:
                    turn(F,0,(d+offset,0,0),[(-.011,R+.003),(.011,R+.003)],'d',12)
                F.rod((d,0,-.088),(d,0,.088),.019,'b',8)
    turn(F,0,(0,0,0),profile([(-.074 if not upper else -.011,.065),(-.008 if not upper else .003,.076),(.093,.075),(.113,.066)],[(0,.076),(.105,.076)],[(0,.076),(.105,.076)]),'g',n)
    for d in [-1,1]:F.rod((.042,0,d*.062),(.042,0,d*.10),.042,'b',lvl(16,10,6))
def fabric(t):
    F=Build('SHP-05_Silk_'+sy(LOD))
    H0,angle=head(t)
    nx=lvl(36,22,12);ny=lvl(48,28,16)
    def P(u,v,r=0.):
        x0=-1.048+u*5.741
        x1=.048+(L-.098)*u
        x=(1-v)*x0+v*cos(angle)*x1
        y=(1-v)*x0*.218+v*(H0+sin(angle)*x1)
        x+=sin(pi*v)*(.242*(1-u)**5-.389*u**4)
        y+=.089*sin(pi*u)*(1-v)**5-.092*sin(pi*u)*v**5
        z=sin(pi*v)*sin(pi*u)*.082*(1-t)
        z+=sin(pi*v)*(.0105*sin(17*pi*u)+.004*sin(pi*u*30))*clamp(sin(pi*u))**.4*(1-t)
        z+=.044*t*sin(pi*8*v)*(1-.25*cos(pi*u))
        return V((x,y,z+r))
    # A complete pair of pressure faces with a stitched perimeter. Mirror pigment on opposite sides.
    for sign in [-1,1]:
        for j in range(1+ny):
            for i in range(1+nx):
                F.v.append(P(i/nx,j/ny,sign*.0036))
    def index(i,j,h):return (1+nx)*((1+ny)*h+j)+i
    def poly(indices,m):
        if m=='c':F.poly(indices,m,[((F.v[i].x+1.18)/6,(F.v[i].y+B-2)/8) for i in indices])
        else:F.poly(indices,m)
    for h in [0,1]:
        for j in range(ny):
            for i in range(nx):
                q=[index(i,j,h),index(i+1,j,h),index(i+1,j+1,h),index(i,j+1,h)]
                poly(q if h else q[::-1],'c')
    for i in range(nx):
        for j in [0,ny]:
            poly([index(i,j,0),index(i,j,1),index(i+1,j,1),index(i+1,j,0)],'i')
    for j in range(ny):
        for i in [0,nx]:
            poly([index(i,j,0),index(i,j,1),index(i,j+1,1),index(i,j+1,0)],'i')
    # Raised, double-sided binding and batten ribbons; all follow exactly the same indexed reef field.
    def band(u,q,r,m):
        rows=[]
        for j in range(ny+1):
            v=j/ny
            rows.append([P(u+dx,v,dz) for dx,dz in [(-q,-r),(q,-r),(q,r),(-q,r)]])
        F.sweep(rows,m,True)
    for u in [.0035,.9965]:
        band(u,.00355,.0110,'i')
        if LOD==0:band(u,.00172,.012,'b')
    if LOD<2:
        for u in [.191,.406,.621,.836]:
            band(u,.0027,.0067,'i')
    if not LOD:
        for u in [.012,.987]:
            band(u,.00125,.0059,'i')
    # Thin tarred leech stay and halyard. Their endpoints follow the same reef field and eye.
    def stay(a,b,sag,sway):
        rows=[]
        for k in line(0,1,lvl(24,14,8)):
            c=a.lerp(b,k)+V((sway,-sag,0))*sin(pi*k)
            d=(b-a+V((sway,-sag,0))*pi*cos(pi*k)).normalized()
            u=d.cross(V((0,0,1))).normalized();q=d.cross(u)
            r=.0092 if k<.08 or k>.92 else .0077
            rows.append([c+r*(cos(tau*i/lvl(6,5,4))*u+sin(tau*i/lvl(6,5,4))*q) for i in range(lvl(6,5,4))])
        F.sweep(rows,'d',True)
    stay(V((0,9.769-B,-.089)),V((L*cos(angle),H0+L*sin(angle),-.018)),.197-.101*t,0.)
    stay(V((0,9.769-B,-.089)),V((-1.095,2.085-B,-.051)),.024,-.045)
    return F
def sail():
    root=node('SHP-05_SailPivot');root['consumer']='SKT_Sail on SHP-04';root['power']='pose samples only'
    yard=node('SHP-05_Yard',(0,H-B,0),root);yard.rotation_euler.y=-AH
    boom=node('SHP-05_Boom',(0,0,0),root);boom.rotation_euler.y=-A
    U=Build('SHP-05_Head_'+sy(LOD));spar(U,0,L,True)
    J=Build('SHP-05_Foot_'+sy(LOD));spar(J,-1.095/cos(A),4.735/cos(A))
    F=fabric(0);silk=F.finish(root)
    # Give each LOD the same morph list for the single rig controller.
    silk.shape_key_add(name='Basis',from_mix=False)
    for j in range(1,5):
        k=silk.shape_key_add(name='Reef%02d'%(25*j),from_mix=False)
        G=fabric(j*.25)
        assert len(k.data)==len(G.v)
        for item,p in zip(k.data,G.v):item.co=ship(p)
    return [root,boom,yard,J.finish(boom),U.finish(yard),silk]
def animate(obs,stem):
    for i in range(61):
        t=smooth(i/60)
        h,a=head(t)
        j=obs[2]
        if stem=='SHP-05':
            j.location=ship((0,h,0));j.rotation_euler.y=-a
            j.keyframe_insert(data_path='rotation_euler',frame=i+1)
            for ix,k in enumerate(obs[-1].data.shape_keys.key_blocks):
                if ix:
                    k.value=max(0,1-abs(4*t-ix));k.keyframe_insert(data_path='value',frame=i+1)
        else:j.location=ship((0,B+h,0))
        j.keyframe_insert(data_path='location',frame=i+1)
    scene.frame_set(1)
def collisions():
    root=node('UCX_SHP-04_MastFoot')
    G=Build('UCX_SHP-04_Step');turn(G,1,(0,0,0),[(0,.14),(10,.14)],'x',12)
    sk=node('SKT_Sail',(D,B,0),root);sk.rotation_euler.z=pi/2
    obs=[root,sk,G.finish(root,coll=True)];finish(obs,'SHP-04_Collision');sk.name='SKT_Sail_UCX';hide(obs)
    root=node('UCX_SHP-05_SailPivot');boom=node('UCX_SHP-05_Boom',(0,0,0),root);boom.rotation_euler.y=-A
    G=Build('UCX_SHP-05_Foot');G.rod((-1.095/cos(A)-.084,0,0),(4.735/cos(A)+.084,0,0),.086,'x',10)
    obs=[root,boom,G.finish(boom,coll=True)];finish(obs,'SHP-05_Collision');hide(obs)
canonical=[]
for LOD in range(3):
    scene.frame_set(1)
    for stem,f in [('SHP-04',mast),('SHP-05',sail)]:
        parts=f();finish(parts,stem+'_LOD'+str(LOD));animate(parts,stem)
        if not LOD:
            finish(parts,stem+'_Motion',True)
            if stem=='SHP-04':socket=parts[1]
            else:parts[0].parent=socket
        else:hide(parts)
        for ob in parts:
            if ob.type=='EMPTY':
                if LOD==0:canonical.append((ob,ob.name))
                ob.name+='_AuthorLOD'+str(LOD)
collisions()
for ob,name in canonical:ob.name=name
scene.frame_set(1)
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'source/SK-19.blend'),compress=True)
Path('qa/build.json').write_text(json.dumps(stats,indent=2))
print('TRIANGLES',[(k,v['triangles']) for k,v in stats.items()])

