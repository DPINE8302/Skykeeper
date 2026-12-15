"""SK-31 • Finn • Blender 4.3.2. Execute with blender -b -t 2 -P source/build.py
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
    K={'pine':26,'leather':481,'canvas':9,'oak':7,'teal':11,'brass':42,'slate':4}[name]
    rng=np.random.default_rng(K)
    x,z=np.meshgrid(np.arange(n,dtype='f')/n,np.arange(n,dtype='f')/n)
    t=z+.013*np.sin(2*pi*x+.75*np.sin(8*pi*z))+.003*np.sin(6*pi*x-4*pi*z)
    for a,b in [(0.34,.22),(.72,.70)]:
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
        im=grain(kind,round(tile*512),c,{'pine':.095,'leather':.109,'canvas':.048,'oak':.142,'teal':.077,'brass':.056,'slate':.068}[kind])
        tex=ma.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;tex.location=(-340,220)
        ma.node_tree.links.new(tex.outputs[0],P.inputs['Base Color'])
    if emiss:
        P.inputs['Emission Color'].default_value=(*color(emiss),1);P.inputs['Emission Strength'].default_value=2
    M[key]=ma;tiles[key]=tile
mat('p','MAT-07 • Pine','bd8c57',0,.26,'pine',1.5)
mat('g','MAT-04 • Brushed brass','ce973f',1,.66,'brass',.4)
mat('b','MAT-08 • Bronze','886136',1,.44)
mat('d','MAT-07 • End grain','79685b',0,.25)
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
def glider(k):
    A='GLD-01' if k==0 else 'GLD-02'
    dims=(.676,.683,.742) if k==0 else (.517,.518,.564)
    far=(0,.626,1.258) if k==0 else (0,.469,.936)
    near=(0,.030,.057)
    root=node(A+'_Origin');root['harness']='GLD-10 dry external clearance fixture only';root['neutral']='full service extension'
    root['paired']='Use two positive-scale instances' if k else 'Central spine'
    pivot=node('SKT_'+A+'_Heel',(0,0,.03),root)
    groups=[root]+[node(A+u,(0,0,far[i]),root) for i,u in [(1,'_Reach'),(2,'_Tongue')]]
    for i in [1,2]:
        groups[i]['guidance']='axial key, no scale';groups[i]['foldedZ']=near[i]
    tip=node('SKT_'+A+'_Tip',(0,0,dims[2]),groups[2])
    mark=node('SKT_'+A+'_Mid',(0,0,dims[1]-.02),groups[1])
    obs=[root,*groups[1:],pivot,tip,mark]
    n=lvl(24,16,8)
    def pt(a,x,y,h):
        s=sin(a);c=cos(a)
        if not k:
            c=copysign(abs(c)**.67,c);s=copysign(abs(s)**.67,s)
        else:
            c=copysign(abs(c)**.88,c);s=copysign(abs(s)**1.08,s)
        return x*c,y*s,h
    def sweep(rows,m,loop=True,N=None):
        if N==None:N=n
        def matid(l,j):
            if callable(m):return m(l,j,N)
            if isinstance(m,str):return m
            return m[l%len(m)]
        F.sweep([[pt(tau*j/N,x,y,h) for j in range(N)] for h,x,y in rows],matid,True,not loop,loop,ends='d' if not loop else None)
    def stripe(z,w,x,y,m,inner=.0023):
        v=min(.0015,.21*w,.52*inner)
        rows=[(z-w/2,x-v,y-v),(z-w/2+v,x,y),(z+w/2-v,x,y),(z+w/2,x-v,y-v),(z+w/2,x-inner,y-inner),(z-w/2,x-inner,y-inner)]
        if LOD>0:rows=[(z-w/2,x,y),(z+w/2,x,y)]+rows[-2:]
        sweep(rows,m)
    def keyhole(z,depth,diameter,s):
        # Machined centre on each face. No flight component or active controller.
        y=s*depth;p=(0,y,z)
        F.rod((0,y-.003*s,z),(0,y+.001*s,z),diameter,'b',lvl(16,10,6))
        F.rod((0,y,z),(0,y+.0023*s,z),diameter*.71,'g',lvl(16,8,6))
        if LOD==0:
            F.rod((-.44*diameter,y+s*.0023,z),(.44*diameter,y+s*.0023,z),.00086,'b',6)
    for j in range(3):
        D=dims[j];name=('Foot','Reach','Tongue')[j]
        F=Build(A+'_'+name+'Body_'+sy(LOD))
        X=(.0305,.020,.0105)[j];Y=X if not k else (.038,.025,.014)[j]
        if j<2:
            W=(.0231,.01395)[j];H=W if not k else (.0283,.0173)[j]
            profile0=[(.002,X-.001,Y-.001),(.004,X,Y),(D-.004,X,Y),(D-.002,X-.001,Y-.001),(D-.002,W,H),(.002,W,H)]
            if LOD==2:profile0=[(.002,X,Y),(D-.002,X,Y),(D-.002,W,H),(.002,W,H)]
            def pine(l,i,m):
                if l>=len(profile0)-2:return 'd'
                if l==len(profile0)-3:return 'g'
                if i in [0,m//2] and k and not LOD:return 'i'
                return 'p'
            sweep(profile0,pine)
            # The bores remain open even on LOD2. A ferrule lip is part of the sleeve.
            rimx=.039 if not j else .0285;rimy=(.046 if not j else .034) if k else rimx
            rimlen=.035 if j==0 else .026
            edge=D-rimlen
            fp=[(edge,X-.001,Y-.001),(edge,X+.002,Y+.002),(edge+.004,rimx-.003,rimy-.003),(D-.015,rimx-.003,rimy-.003),(D-.013,rimx,rimy),(D-.002,rimx,rimy),(D,rimx-.002,rimy-.002),(D,W,H),(D-.002,W,H),(D-.003,X-.001,Y-.001)]
            if LOD==1:fp=[fp[i] for i in (0,2,3,4,5,7,8,9)]
            if LOD==2:fp=[(edge,X-.001,Y-.001),(edge,rimx,rimy),(D,rimx,rimy),(D,W,H),(D-.003,X-.001,Y-.001)]
            sweep(fp,lambda l,i,m:'b' if l==2 and LOD<2 else 'g')
            if LOD==0:
                for sign in [-1,1]:keyhole(D-.022,rimy-.003,.0047,sign)
            if j==1:
                # Fine exposed registration marks clear the stationary bore.
                if LOD<2:
                    for i in range(lvl(7,3,0)):
                        stripe(D-.084-.044*i,.0035,.0211,.0261 if k else .0211,'b',.0016)
                if not LOD:
                    for sign in [-1,1]:
                        F.box((0,(Y+.00035)*sign,.288 if k else .359),(.0043,.0011,.367 if k else .381),'g',.00037)
            else:
                # Brass, lapis and contrasting pine shoulders at the heel.
                end=.05 if k else .04
                sweep([(0,.032,end-.009),(.004,.039,end-.002),(.009,.038,end),(.047,.038,end),(.057,.036,end-.003),(.062,.033,end-.006),(.062,X-.001,Y-.001),(.018,X-.001,Y-.001),(.018,.002,.002),(0,.002,.002)],['g','g','b','g','b','g','b','b','b','g'])
                # Accent inset and stamped seat on either side of the receiver.
                for s in [-1,1]:
                    if LOD<=2:
                        F.rod((.037*s,0,.030),(.039*s,0,.030),.013,'b',lvl(16,10,6))
                        F.rod((.039*s,0,.030),(.040*s,0,.030),.008,'l',lvl(14,8,6))
                    if LOD==0:
                        F.rod((0,s*(Y-.002),.117),(0,s*(Y+.005),.117),.018,'g',16)
                        F.rod((0,s*(Y+.004),.117),(0,s*(Y+.006),.117),.015,'l',16)
                        disc(F,(0,s*(Y+.0068),.117),.011,1)
                # Short leather stop and bound shoulder.
                stripe(.117,.083,.0344,.042 if k else .0344,'h' if not k else 'l',.006)
                if LOD<2:
                    for z in [.078,.155]:stripe(z,.006,.036,.0435 if k else .036,'g',.004)
                    for i in range(lvl(6,3,0)):
                        stripe(.190+i*lvl(.0062,.0124,.0248),lvl(.0057,.0112,.022),X+.0023,Y+.0023,'i' if k else 'h',.0030)
                if not k:
                    # Recessed two-tone slide rule indicating exposed length only.
                    for s in [-1,1]:
                        F.box((0,s*Y,.417),(.010,.0023,.349),'b',.0007)
                        if LOD<2:
                            F.box((0,s*(Y+.0011),.417),(.0046,.001,.339),'l',.0002)
                            for i in range(lvl(13,5,3)):
                                z=.269+i*lvl(.025,.075,.10)
                                F.box((.0062,s*(Y+.0004),z),(.007 if i%4 else .012,.0018,.0018),'g')
                else:
                    if LOD<2:
                        for t in [.252,.357,.401]:
                            stripe(t,.011,.032,.040,'i',.0022)
                            stripe(t-.007,.003,.0323,.0403,'b',.0029)
                        for sign in [-1,1]:
                            F.box((X*sign,.0,.317),(.0028,.006,.210),'s',.00084)
        else:
            # Slender solid tip and removable burnished shoe; no gap between rails in any state.
            sweep([(0,X-.001,Y-.001),(.005,X,Y),(D-.053,X,Y),(D-.040,X*.96,Y*.96)],'p',False)
            if LOD<2:
                for i in range(lvl(4,2,1)):
                    stripe(.17+.094*i,.0029,X+.00115,Y+.00115,'b',.0017)
            if k:
                fp=[(D-.045,.010,.013),(D-.039,.018,.020),(D-.031,.018,.020),(D-.023,.014,.016),(D-.009,.014,.016),(D,.009,.010)]
            else:fp=[(D-.048,.012,.012),(D-.035,.019,.019),(D-.027,.019,.019),(D-.023,.017,.017),(D-.007,.015,.015),(D,.008,.008)]
            sweep(fp,['g','b','g','l','g'],False)
            if LOD<2:
                for sign in [1,-1]:keyhole(D-.015,.015,.0051,sign)
        obs.append(F.finish(groups[j]))
    return obs,far,near
def proxies(k):
    A='GLD-01' if k==0 else 'GLD-02';root=node('UCX_'+A+'_Roll')
    pieces=[root]
    dims=(.676,.683,.742) if not k else (.517,.518,.564)
    far=(0,.626,1.258) if not k else (0,.469,.936)
    for j in range(3):
        m=root
        if j:
            m=node(A+('_Reach','_Tongue')[j-1],(0,0,far[j]),root);pieces.append(m)
        G=Build('UCX_'+A+'_'+str(j));G.box((0,0,dims[j]/2),((.08,.058,.04)[j],((.1,.069,.042) if k else (.08,.058,.04))[j],dims[j]),'x',.006)
        pieces.append(G.finish(m,coll=True))
    finish(pieces,A+'_Collision');hide(pieces)
    for o in pieces:
        if o.type=='EMPTY':o.name+='_UCX'
def clip(obs,far,near):
    for q in range(61):
        t=smooth(q/60)
        for j in [1,2]:
            o=obs[j];o.location=ship((0,0,far[j]*(1-t)+near[j]*t));o.keyframe_insert(data_path='location',frame=q+1)
    scene.frame_set(1)
canon=[]
for LOD in range(3):
    for k in [0,1]:
        scene.frame_set(1);A=('GLD-01','GLD-02')[k]
        obs,far,near=glider(k)
        finish(obs,A+'_LOD'+str(LOD));clip(obs,far,near)
        if not LOD:
            finish(obs,A+'_Motion',True);obs[0].location.x=(-.104,.104)[k]
        else:hide(obs)
        for o in obs:
            if o.type=='EMPTY':
                if not LOD:canon.append((o,o.name))
                o.name+='_Author'+str(LOD)
for k in range(2):proxies(k)
for ob,name in canon:ob.name=name
scene.frame_set(1)
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'source/SK-31.blend'),compress=True)
Path('qa/build.json').write_text(json.dumps(stats,indent=2))
print('TRIANGLES',[(k,v['triangles']) for k,v in stats.items()])


