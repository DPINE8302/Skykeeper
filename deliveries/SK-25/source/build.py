"""SK-25 • Finn • Blender 4.3.2. Execute with blender -b -t 2 -P source/build.py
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
    K={'leather':481,'canvas':9,'oak':7,'teal':11,'brass':42,'slate':4}[name]
    rng=np.random.default_rng(K)
    x,z=np.meshgrid(np.arange(n,dtype='f')/n,np.arange(n,dtype='f')/n)
    t=z+.013*np.sin(2*pi*x+.75*np.sin(8*pi*z))+.003*np.sin(6*pi*x-4*pi*z)
    for a,b in [(0.34,.22),(.73,.67),(.14,.87)]:
        m=np.sin(pi*(x-a))**2*.25+np.sin(pi*(z-b))**2*2
        t+=.2*np.sin(2*pi*(z-b))*np.exp(-m*15)
    f=np.sin(2*pi*t*37+np.sin(t*107)*3.6)+.57*np.sin(2*pi*t*91+np.sin(10*pi*x))
    f+=.9*np.sin(2*pi*t*11+.3*np.sin(6*pi*x))+.28*rng.normal(size=x.shape)
    f+=.4*np.sin(2*pi*t*150+np.sin(2*pi*z*16)*1.5)
    if name=='brass':f=1.4*np.sin(2*pi*z*72)+.52*rng.normal(size=x.shape)
    if name=='slate':f=.72*np.sin(x*16*pi)*np.sin(z*16*pi)+.27*rng.normal(size=x.shape)
    f+=.4*np.cos(2*pi*t*7)+.14*np.sin(2*pi*(t*421+x*4))
    if name=='canvas':f=.74*np.cos(2*pi*(155*x+2*z))+.46*np.sin(2*pi*(149*z+x))+.28*np.cos(2*pi*(z*8-x))+.29*rng.normal(size=x.shape)
    if name=='leather':
        f=rng.normal(size=x.shape)
        for k,l,w in [(5,4,.42),(22,16,.29),(63,106,.14),(19,2,.103)]:
            f+=w*np.cos(2*pi*(k*x+l*z)+.67*np.sin(2*pi*(4*x-z))+.4*np.sin(14*pi*z))
        f=.56*f+.25*np.roll(f,1,0)+.25*np.roll(f,-1,1)
        f+=.39*np.sin(6*pi*x+np.sin(8*pi*z))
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
        im=grain(kind,round(tile*512),c,{'leather':.109,'canvas':.048,'oak':.142,'teal':.077,'brass':.056,'slate':.068}[kind])
        tex=ma.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;tex.location=(-340,220)
        ma.node_tree.links.new(tex.outputs[0],P.inputs['Base Color'])
    if emiss:
        P.inputs['Emission Color'].default_value=(*color(emiss),1);P.inputs['Emission Strength'].default_value=2
    M[key]=ma;tiles[key]=tile
mat('o','MAT-05 • Oak','925633',0,.28,'oak',2.)
mat('g','MAT-04 • Brushed brass','ce973f',1,.66,'brass',.4)
mat('b','MAT-08 • Bronze','886136',1,.44)
mat('d','MAT-05 • End grain','442523',0,.38)
mat('l','MAT-03 • Lapis enamel','244788',0,.68)
mat('h','MAT-23 • Saddle','643e29',0,.32,'leather',.50)
mat('s','MAT-23 • Burnish','ab6538',0,.48)
mat('i','MAT-26 • Cotton','f3dfb0',0,.18,'canvas',.50)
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
def seal(F,c,r,thick=.002):
    x,y,z=c
    for s in [-1,1]:
        outline=[(x+s*(.078*r+.83*r*cos(t)),y+.96*r*sin(t)) for t in line(-pi/2,pi/2,lvl(13,8,4))]
        F.sweep([[(x0,y0,Z) for x0,y0 in outline] for Z in [z,z+thick]],'g',True)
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
def loose(F,parent,at):
    o=F.finish(None,at);o.parent=parent;o.location=(0,0,0);return o
def disc(F,c,r,axis=2):
    # split-sun emblem in raised alloy on enamel.
    p=V(c)
    for s in [-1,1]:
        pts=[((.092+.80*cos(t))*s*r,sin(t)*r*.92) for t in line(-pi/2,pi/2,lvl(13,7,4))]
        def point(a,b,d):
            v=list(c);v[axis]+=d;v[(axis+1)%3]+=a;v[(axis+2)%3]+=b
            return v
        F.sweep([[point(a,b,d) for a,b in pts] for d in [-.0017,.0017]],'g',True)
def bezel(F,a,p,rx,ry,inner,h,m,n=None):
    if n is None:n=lvl(32,20,12)
    def point(t,x,y,z):
        q=list(p);q[a]+=z;q[(a+1)%3]+=x*cos(t);q[(a+2)%3]+=y*sin(t);return q
    rows=[(rx,ry,-h/2),(rx,ry,h/3),(rx-.002,ry-.002,h/2),(rx*inner,ry*inner,h/2),(rx*inner,ry*inner,-h/2)]
    if LOD==2:rows.pop(1)
    F.sweep([[point(tau*i/n,x,y,z) for x,y,z in rows] for i in range(n)],m,True,False,True)
def sy(x):return 'L%d'%x
RZ=-.232
def rudder():
    root=node('SHP-08_Heel');root['mount']='SKT_Rudder';root['units']='m';root['bow']='+Z'
    pivot=(0,0,RZ);move=node('Rudder_Bearing',pivot,root);move['limits_deg']=[-37,37]
    T=Build('SHP-08_Carrier_'+sy(LOD));n=lvl(24,14,8)
    # Fixed cheeks and two bushed bearings. Only the upper shoe touches the brass transom cap.
    T.box((0,.846,-.073),(.148,.178,.046),'b',lvl(.008,.006,0))
    T.box((0,.846,-.089),(.156,.162,.024),'g',lvl(.006,.004,0))
    T.box((0,.517,-.102),(.084,.690,.052),'b',lvl(.008,.006,0))
    for h in [.218,.846]:
        prof=profile([(-.058,.050),(-.058,.087),(-.051,.092),(-.039,.092),(-.031,.084),(.031,.084),(.039,.092),(.051,.092),(.058,.087),(.058,.050)],[(-.058,.050),(-.058,.089),(.058,.089),(.058,.050)],[(-.055,.05),(-.055,.088),(.055,.088),(.055,.05)])
        annulus(T,1,(0,h,RZ),prof,lambda k,i:'b' if i==4 else 'g',n)
        T.box((0,h,-.125),(.102,.082,.09),'b',.010 if not LOD else 0)
        if LOD<2:
            for s in [-1,1]:
                T.rod((.081*s,h,RZ),(.100*s,h,RZ),.023,'g',8)
                T.rod((.047*s,h,-.123),(.062*s,h,-.123),.018,'g',8)
                if h>.30:
                    for v in [-.058,.058]:
                        T.rod((.053*s,h+v,-.099),(.053*s,h+v,-.112),.012,'b',6)
    if LOD==2:T.rod((-.10,.846,RZ),(-.078,.846,RZ),.026,'g',8);T.rod((.10,.846,RZ),(.078,.846,RZ),.026,'g',8)
    T.rod((0,.816,-.110),(0,.301,-.131),.020,'g',lvl(12,8,6))
    T.rod((0,.299,-.131),(0,.216,-.152),.020,'g',lvl(12,8,6))
    # Wheel-driven oak post, spinning below the bushed shoulders.
    F=Build('SHP-08_Skeg_'+sy(LOD))
    turn(F,1,pivot,[(-.87,.032),(-.796,.047),(.095,.046),(.134,.043),(.938,.043),(.968,.031)] if LOD<2 else [(-.87,.037),(.95,.043)],'o',n)
    for v in [.121,.314,.747,.933]:
        prof=profile([(-.023,.044),(-.018,.059),(-.012,.062),(.012,.062),(.018,.059),(.023,.044)],[(-.021,.061),(.021,.061)],[(-.018,.058),(.018,.058)])
        turn(F,1,(0,v,RZ),prof,'g',n)
    turn(F,1,(0,.0,RZ),[(.942,.037),(.956,.053),(.972,.053),(.997,.028),(1,.018)] if LOD<2 else [(.933,.036),(1,.026)],'g',n)
    if LOD<2:
        for k in range(5):
            y=.364+.025*k
            turn(F,1,(0,y,RZ),[(-.009,.044),(.009,.046)],'d' if k%2 else 'b',lvl(16,10,8))
    # The control face and its border share a curved, asymmetric oak outline.
    def section(t):
        w=.228+t*.822
        hi=.056-.083*t-.247*t**2.6-.035*sin(pi*t)
        lo=-.873-.122*sin(pi*t)-.019*t+.052*t**5
        return -w,hi,max(-1.,lo)
    def C(t,alpha,th):
        z,u,l=section(t)
        return (th,l+(u-l)*alpha,z)
    # A tapered cheek below a thin iron substrate. Strakes have their own long grain.
    steps=lvl(24,12,6)
    def ribbon(t0,t1,v0,v1,x0,x1,m,n):
        rows=[[C(t,j,x) for j,x in [(v0,x0),(v1,x0),(v1,x1),(v0,x1)]] for t in line(t0,t1,n)]
        F.sweep(rows,m,True)
    ribbon(.00,1,0,1,-.039,.039,'d',steps)
    for s in [-1,1]:
        count=lvl(6,4,1)
        for k in range(count):
            a=.071+k*.86/count;b=.071+(k+1)*.86/count
            ribbon(.047,.943,a+.0015,b-.0015,s*.037,s*(.052+.001*(k%2)),'o',lvl(14,7,4))
        for v in [0,1]:
            cut=.064*v
            a=v*.932
            ribbon(.0,1,a,a+.068,.038*s,.065*s,'b',steps)
            if LOD<2:ribbon(.005,.999,a+.012,a+.052,.063*s,.069*s,'g',steps)
        ribbon(.924,1,.043,.951,.038*s,.066*s,'b',lvl(4,2,1))
        if LOD<2:ribbon(.941,.984,.048,.946,.065*s,.070*s,'g',2)
        ribbon(.020,.066,.042,.966,.038*s,.066*s,'b',2)
        for h in [.865,.235]:
            if LOD<2:
                ribbon(.01,.245,h-.024,h+.024,.052*s,.067*s,'b',3)
                for t in [.139,.218]:
                    F.rod(C(t,h,.064*s),C(t,h,.076*s),.012,'g',8)
        if LOD<2:
            for t in line(.088,.89,lvl(5,2,1)):
                for h in [.030,.97]:
                    F.rod(C(t,h,.066*s),C(t,h,.074*s),.009,'b',8)
        # Lapis verification seal on each face, outer keyline and a recessed bronze lip.
        P=(s*.055,-.505,-.682)
        F.rod((s*.049,P[1],P[2]),(s*.059,P[1],P[2]),.144,'l',lvl(32,16,10))
        if LOD<2:
            bezel(F,0,(.061*s,P[1],P[2]),.153,.153,.89,.014,'g',lvl(32,20,12))
            for sign in [-1,1]:
                pts=[(-.505+.105*sin(t),-.682+sign*(.009+.096*cos(t))) for t in line(-pi/2,pi/2,lvl(12,7,4))]
                F.sweep([[(X,y,z) for y,z in pts] for X in [.058*s,.063*s]],'g',True)
        elif LOD==2:
            disc(F,(.059*s,P[1],P[2]),.106,0)
    # A low sacrificial shoe sets the exact 2 m overall height.
    F.box((0,-.991,-.637),(.124,.018,.162),'b',.006)
    F.rod((0,-.775,RZ),(0,-.897,RZ),.056,'g',lvl(16,10,6))
    F.rod((0,-.887,RZ),(0,-.941,-.322),.039,'g',lvl(12,8,6))
    return [root,move,T.finish(root),loose(F,move,pivot)]
HY=-.366
HZ=-.175
HX=.098
def caddy():
    root=node('GLD-10_Harness');root['datum']='center back contact, forward +Z';root['consumer']='S5 • S-11 • separate object, not Cutter_WL'
    piv=[node('Fan_'+('L' if s<0 else 'R'),(s*HX,HY,HZ),root) for s in [-1,1]]
    S=Build('GLD-10_Saddle_'+sy(LOD))
    # Hand-cut harness backing, relieved at the waist for the wing pivot.
    rings=[(-.416,.107),(-.393,.143),(-.332,.147),(-.285,.131),(-.064,.143),(.125,.163),(.241,.174),(.327,.143),(.358,.103)]
    if LOD==2:rings=[rings[k] for k in [0,2,6,8]]
    S.sweep([[(x,y,z) for x,z in rect(0,-.045,w*2,.034,.011 if LOD<2 else .0)] for y,w in rings],'h',True)
    for s in [-1,1]:
        if LOD<2:
            strap=[(.078*s,-.342,-.039),(.112*s,-.129,-.029),(.118*s,.086,-.029),(.128*s,.253,-.029),(.097*s,.334,-.039)]
            S.sweep([[(x+dx,y,z+dz) for dx,dz in rect(0,0,.063,.045,.008)] for x,y,z in strap],'h',True)
            for y in [.258,-.204]:
                S.box((.105*s,y,-.010),(.062,.057,.016),'s',.004)
                S.box((.106*s,y,-.004),(.041,.040,.008),'h',.002)
            # Hinged brass D-tabs for optional straps; stay inside opaque backing silhouette.
            for y in [.303,-.283]:
                c=(.128*s,y,-.012)
                annulus(S,2,c,[(-.009,.017),(-.009,.024),(.009,.024),(.009,.017)],'g',lvl(14,8,6))
                S.rod((.117*s,y,-.071),(.117*s,y,-.011),.008,'b',8)
            if LOD==0:
                for start,end in zip(strap,strap[1:]):
                    # Outer stitch line on the raised roll pad.
                    a=V(start)+V((s*.017,0,.0225));b=V(end)+V((s*.017,0,.0225))
                    count=ceil((b-a).length/.033)
                    for j in range(count):
                        S.rod(a.lerp(b,(j+.23)/count),a.lerp(b,(j+.70)/count),.0015,'s',5)
        else:S.box((.093*s,.111,-.015),(.092,.282,.030),'h')
        # Standoff centers end just short of the moving sleeves, leaving a machined bearing gap.
        S.rod((s*HX,HY,-.037),(s*HX,HY,-.077),.043,'b',lvl(24,14,8))
        S.rod((s*HX,HY,-.065),(s*HX,HY,-.100),.025,'g',lvl(18,10,6))
    S.box((0,.068,-.022),(.065,.455,.041),'h',.008)
    if LOD<2:
        for y in [-.120,.25]:
            S.box((0,y,-.00625),(.068,.042,.011),'s',.003)
            S.rod((0,y,-.012),(0,y,0),.011,'b',10)
        S.box((0,-.364,-.066),(.156,.036,.018),'g',.004)
        for s in [-1,1]:
            S.rod((s*.052,-.364,-.063),(s*.052,-.364,-.081),.010,'b',8)
        # Reinforce the exposed spine. Crease rails behind the paired pressure flaps.
        S.box((0,.039,-.064),(.064,.526,.009),'s',.002)
        S.box((0,.042,-.069),(.044,.517,.006),'h',.001)
        for Y in [.266,.225,-.164,-.194]:
            S.rod((0,Y,-.068),(0,Y,-.075),.012,'b',8)
        for U in [-.093,.093]:
            S.rod((0,.179,-.065),(U,.316,-.064),.005,'s',6)
            S.rod((0,-.152,-.065),(U,-.297,-.064),.005,'s',6)
        # Padded carry handle, closed double-lipped ring.
        rows=[]
        for t in line(-pi/2,pi/2,lvl(16,8,4)):
            rows.append([((.087+dx)*sin(t),.323+(.073+dx)*cos(t),-.039+dz) for dx,dz in rect(0,0,.028,.030,.006)])
        S.sweep(rows,'h',True)
    fixed=S.finish(root)
    bodies=[]
    for s,move in zip([-1,1],piv):
        c=(s*HX,HY,HZ);x0=s*HX
        F=Build('GLD-10_'+('Port' if s<0 else 'Starboard')+'_'+sy(LOD));n=lvl(24,14,8)
        # The pivot is visible through the name plate. The fixed stub stops before the rotating hub.
        turn(F,2,c,profile([(-.100,.031),(-.093,.042),(-.078,.047),(-.066,.045),(.053,.041),(.064,.035),(.074,.026)],[(-.100,.039),(.055,.041),(.074,.027)],[(-.100,.040),(.074,.040)]),'b',n)
        annulus(F,2,(x0,HY,-.272),[(-.011,.026),(-.011,.045),(.009,.045),(.009,.026)],'g',lvl(22,12,8))
        F.rod((x0,HY,-.266),(x0,HY,-.292),.021,'b',lvl(14,10,6))
        if not LOD:
            F.rod((x0-.011,HY,-.289),(x0+.011,HY,-.289),.0048,'g',6)
        def oval(profile,m,n):
            F.sweep([[(x0+x*cos(tau*i/n),y,HZ+z*sin(tau*i/n)) for i in range(n)] for y,x,z in profile],m,True)
        # Tightly rolled pressure cloth, slightly flared at its open end.
        oval(profile([(-.332,.044,.056),(-.286,.062,.071),(-.231,.071,.085),(-.1,.069,.087),(.023,.071,.090),(.234,.076,.093),(.334,.076,.094),(.369,.070,.089)],[(-.325,.046,.057),(-.221,.071,.084),(.349,.076,.094),(.366,.071,.089)],[(-.316,.06,.074),(.364,.073,.091)]),'i',n)
        # Seven nested exposed turns of linen around the core, with a brass axis.
        if LOD<2:
            for j in range(lvl(5,3,1)):
                a=.068-j*lvl(.011,.018,.018)
                turn(F,1,(x0,.368+j*.0014,HZ),[(0,a),(.002,a-.001)],'i' if j%2==0 else 's',lvl(24,14,8))
        turn(F,1,(x0,.365,HZ),[(-.012,.019),(.013,.018),(.018,.013),(.043,.012)],'g',lvl(15,10,6))
        # Folding edge spars stored against the raised seams.
        for X,top in [(.083,.425),(-.059,.392)]:
            x=x0+s*X
            z=HZ+(-.016 if X>0 else -.038)
            if X>0:F.rod((x0,HY+.018,z),(x,-.267,z),.016,'b',lvl(10,8,6))
            F.rod((x,-.274,z),(x,top-.025,z),.0128,'o',lvl(14,10,6))
            turn(F,1,(x,top,z),[(-.088,.014),(-.043,.016),(-.036,.019),(-.008,.019),(0,.014)] if LOD<2 else [(-.086,.019),(0,.019)],'g',lvl(16,12,8))
            if LOD<2:
                turn(F,1,(x,.0,z),[(-.264,.017),(-.237,.017)],'g',lvl(12,8,6))
        # Reinforced leather ends, burnished cuffs and paired fastening straps.
        oval([(-.407,.031,.036),(-.378,.054,.061),(-.316,.057,.074),(-.255,.081,.089),(-.218,.083,.090)],'h',n)
        F.box((x0,-.410,HZ),(.056,.030,.074),'b',.009)
        oval([(.233,.079,.095),(.324,.081,.096),(.342,.077,.095)],'h',n)
        for y in [-.225,.233]:
            oval([(y-.034,.082,.097),(y+.034,.082,.097)],'h',n)
            if LOD<2:
                for dx in [-.031,.031]:
                    oval([(y+dx-.003,.083,.098),(y+dx+.003,.083,.098)],'s',n)
                    F.box((x0,y+dx,-.274),(.047,.005,.012),'g',.001)
                # Buckle arched to the strap edges, two tongues, closed end stops.
                for dx in [-.021,.021]:F.box((x0+dx,y,-.275),(.007,.067,.014),'g',.002)
                F.box((x0,y,-.276),(.026,.048,.009),'h',.002)
                F.rod((x0,y-.031,-.283),(x0,y+.006,-.283),.0037,'g',6)
                for sign in [-1,1]:
                    v=y+.011*sign
                    F.rod((x0+.036*s,v,-.253),(x0+.036*s,v,-.271),.0065,'g',8)
        # Raised flaps, twin bronze edging and matching half-discs across the latch seam.
        x=x0-s*.014
        F.box((x,.019,-.248),(.163,.278,.043),'h',.013 if LOD<2 else 0)
        F.box((x,.019,-.269),(.154,.195,.014),'s',.005)
        F.box((x,.019,-.277),(.145,.184,.011),'l',.004)
        if LOD<2:
            for dy in [-.094,.094]:
                F.box((x,.019+dy,-.282),(.147,.005,.005),'g',.001)
            for dy in [-.073,.073]:
                F.rod((x0+s*.037,.019+dy,-.277),(x0+s*.037,.019+dy,-.291),.008,'g',8)
            for i in range(lvl(11,4,2)):
                y=.019-.078+i*lvl(.0155,.044,.055)
                F.rod((s*.023,y,-.283),(s*.023,y+.007,-.283),.00135,'i',4)
        pts=[(s*(.016+.082*cos(t)),.019+.075*sin(t)) for t in line(-pi/2,pi/2,lvl(15,8,4))]
        F.sweep([[(x1,y,z) for x1,y in pts] for z in [-.281,-.287]],'g',True)
        # Latch studs set the 300 mm rear envelope.
        for Y in [-.034,.072]:
            F.rod((x0+s*.036,Y,-.276),(x0+s*.036,Y,-.300),.010,'b',lvl(12,8,6))
        bodies.append(loose(F,move,c))
    return [root,*piv,fixed,*bodies]
def proxies():
    A=node('UCX_SHP-08_Heel')
    P=node('Rudder_Bearing',(0,0,RZ),A)
    G=Build('UCX_SHP-08_Post');G.rod((0,-.88,RZ),(0,.998,RZ),.064,'x',10)
    H=Build('UCX_SHP-08_Blade')
    rows=[(-.244,.06,-.885),(-.61,-.002,-.992),(-1.05,-.275,-.893)]
    H.sweep([[(x,y,z) for x,y in [(-.074,lo),(-.074,hi),(.074,hi),(.074,lo)]] for z,hi,lo in rows],'x',True)
    obs=[A,P,loose(G,P,(0,0,RZ)),loose(H,P,(0,0,RZ))]
    finish(obs,'SHP-08_Collision');hide(obs)
    A=node('UCX_GLD-10_Harness')
    G=Build('UCX_GLD-10_TravelGuard');G.box((0,0,-.150),(.4,.85,.30),'x',.037)
    obs=[A,G.finish(A,coll=True)];finish(obs,'GLD-10_Collision');hide(obs)
def key(obs,stem):
    for t in range(61):
        f=t/60
        if stem=='SHP-08':
            obs[1].rotation_euler.z=radians(37)*sin(f*tau)
            obs[1].keyframe_insert(data_path='rotation_euler',frame=t+1)
        else:
            for s,p in zip([-1,1],obs[1:3]):
                p.rotation_euler.y=s*radians(24)*sin(f*pi)**2
                p.keyframe_insert(data_path='rotation_euler',frame=t+1)
    scene.frame_set(1)
canonical=[];stages=[]
for LOD in range(3):
    for stem,method in [('SHP-08',rudder),('GLD-10',caddy)]:
        scene.frame_set(1);obs=method()
        finish(obs,stem+'_LOD'+str(LOD));key(obs,stem)
        if not LOD:
            finish(obs,stem+'_Motion',True)
            stages.append(obs[0])
        else:hide(obs)
        for o in obs:
            if o.type=='EMPTY':
                if not LOD:canonical.append((o,o.name))
                o.name+='_AuthorLOD'+str(LOD)
proxies()
for ob,name in canonical:
    if bpy.data.objects.get(name):bpy.data.objects[name].name+='_proxy'
    ob.name=name
stages[1].location=(.71,.35,.05)
scene.frame_set(1)
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'source/SK-25.blend'),compress=True)
Path('qa/build.json').write_text(json.dumps(stats,indent=2))
print('TRIANGLES',[(k,v['triangles']) for k,v in stats.items()])

