"""SK-07 • Finn • Blender 4.3.2. Execute with blender -b -t 2 -P source/build.py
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
    K={'oak':7,'teal':11,'brass':42,'slate':4}[name]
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
        im=grain(kind,round(tile*512),c,{'oak':.142,'teal':.077,'brass':.056,'slate':.068}[kind])
        tex=ma.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;tex.location=(-340,220)
        ma.node_tree.links.new(tex.outputs[0],P.inputs['Base Color'])
    if emiss:
        P.inputs['Emission Color'].default_value=(*color(emiss),1);P.inputs['Emission Strength'].default_value=2
    M[key]=ma;tiles[key]=tile
mat('t','MAT-11 • Marine teal','146665',0,.55,'teal')
mat('o','MAT-05 • Oak','925633',0,.28,'oak',2.)
mat('g','MAT-04 • Brushed brass','ce973f',1,.66,'brass',.4)
mat('b','MAT-08 • Bronze','886136',1,.44)
mat('d','MAT-05 • Keel tar','2B191D',0,.48)
mat('l','MAT-03 • Lapis enamel','244788',0,.68,'slate',1.5)
mat('r','MAT-05 • Burnished rim','663419',0,.46)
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


# SHP-10 • B5 • 3 leaves, two alternating hinge axes, stow scene 1, deploy 61.
# Local X across, +Z outboard, Y from the underside on the berth plane.
breaks=[0.,1.007,1.993,3.]
base_pts=[(0,0,0),(0,.010,breaks[1]),(0,.110,breaks[2])]
STOP=radians(89.3)
def grade(z):
    return .010+.095*min(1,z/.47,(3-z)/.47)
def height(z):
    return .010+.110*min(1,z/.47,(3-z)/.47)
def outline(z,i):
    if i==0:return .619
    return .75-.131*clamp((1.34-z)/.34)
def finish(GLBs,name,animated=False):
    bpy.ops.object.select_all(action='DESELECT')
    for o in GLBs:o.select_set(True)
    bpy.context.view_layer.objects.active=GLBs[0]
    bpy.ops.export_scene.gltf(filepath=str(HERE/'exports'/(name+'.glb')),export_format='GLB',export_yup=True,export_texcoords=True,export_tangents=True,export_extras=True,use_selection=True,export_cameras=False,export_lights=False,export_animations=animated,export_animation_mode='SCENE',export_anim_scene_split_object=False,export_force_sampling=True,export_frame_range=True)
def panel(i):
    F=Build('SHP-10_Leaf'+str(i+1)+'_LOD'+str(LOD));R=F.rod; B=F.box
    a=breaks[i]+(.003 if i==0 else .014);b=breaks[i+1]-(.003 if i==2 else .014)
    cuts=sorted(set([a,b]+[z for z in [.47,1.34,2.53] if a<z<b]))
    def rib(z,h0,h1,w):
        return [(x,y,z) for x,y in rect(0,(h0+h1)*.5,2*w,h1-h0,.002 if LOD==0 else 0)]
    # Continuous dark backing below caulked oak treads.
    F.sweep([rib(z,.0001,height(z)*.70,outline(z,i)-.010) for z in cuts],'d',True)
    count=lvl(9,9,5)
    for k in range(count):
        def tread(z):
            half=outline(z,i)-.083
            width=2*half/count-.004; x=(k-(count-1)*.5)*2*half/count
            return [(p,y,z) for p,y in rect(x,height(z)*.793,width,height(z)*.357,.004 if LOD==0 else 0)]
        start=len(F.uv)
        F.sweep([tread(z) for z in cuts],'o',True)
        # Adjacent oak timbers use independent parts of the same grain map.
        for face in range(start,len(F.uv)):
            F.uv[face]=[(u+.19*i+.32*k,v+.23*k+.37*i) for u,v in F.uv[face]]
    # Flush radiused ferrules, dark teal margins and two-directional gold warning lines.
    for side in [-1,1]:
        for j,(delta,w,mat) in enumerate([(.042,.082,'t'),(.066,.013,'g'),(.011,.014,'r')]):
            if LOD==2 and j>0:continue
            def edge(z):
                h=height(z); lo=0 if j==0 else .56*h
                hi=(.978 if j==0 and LOD<2 else 1)*h
                return [(p,y,z) for p,y in rect(side*(outline(z,i)-delta),(lo+hi)*.5,w,hi-lo,.004 if LOD==0 else 0)]
            F.sweep([edge(z) for z in cuts],mat,True)
        if LOD<2:
            for z in line(a+.080,b-.080,6):
                x=side*(outline(z,i)-.037)
                R((x,height(z)*.78,z),(x,height(z),z),.0125,'g',lvl(10,7,5))
            for z in (a+.08,b-.08):
                x=side*(outline(z,i)-.104)
                R((x,height(z)*.68,z),(x,height(z)*.996,z),.0145,'b',8)
    # Piano-style joint shells nested inside the prescribed bounding volume. Pitch lines remain
    # at the plate surfaces; no rigid knuckle crosses the neighbour's swept half-space.
    for end in [-1,1]:
        z=breaks[i+(1 if end>0 else 0)]
        if z in (0,3):
            direction=1 if z==0 else -1
            F.sweep([rib(Z,0,height(Z),outline(Z,i)) for Z in (z,z+direction*.046)],'g',True)
            if not LOD:
                for x in line(-.51,.51,8):
                    Z=z+direction*.023
                    R((x,.004,Z),(x,height(Z),Z),.009,'b',8)
            continue
        zc=z-end*.045
        width=2*outline(z,i)-.136
        B((0,.050,zc),(width,.063,.079),'r')
        for side in [-1,1]:
            X=side*.413
            B((X,.065,z-end*.107),(.175,.103,.188),'b',.009 if not LOD else 0)
            B((X,.110,z-end*.113),(.112,.016,.177),'g',.005 if not LOD else 0)
            if LOD<2:
                for off in [.086,.170]:
                    R((X,.108,z-end*off),(X,.120,z-end*off),.016,'d',lvl(12,6,5))
        # Twin recessed bronze wear bands across each pivot.
        for offset,shade in [(.034,'g'),(.068,'b')]:
            B((0,.110,z-end*offset),(width,.018,.022),shade,.003 if not LOD else 0)
    # Contact wear battens: aligned to pitch on each sloped section.
    for z in line(i+.211,i+.789,lvl(5,4,2)):
        for sign in [-1,1]:
            x1=sign*.064;x2=sign*(outline(z,i)-.143)
            if i==1 and abs(z-1.50)<.20:
                x1=sign*.208
            F.sweep([[(x,y,Z) for x,y in rect((x1+x2)/2,height(Z)*.960,abs(x1-x2),height(Z)*.08,.002 if not LOD else 0)] for Z in (z-.014,z+.014)],'r',True)
    if i==1:
        # Split sun arrival inlay flush with the tread, no collision relief.
        R((0,.10,1.5),(0,.1180,1.5),.185,'g',lvl(36,24,10))
        R((0,.117,1.5),(0,.1189,1.5),.154,'l',lvl(36,24,10))
        for s in [-1,1]:
            F.sweep([[(s*(.012+.107*cos(t)),y,1.5+.122*sin(t)) for t in line(-pi/2,pi/2,lvl(18,10,5))] for y in [.1179,.12]],'g',True)
        if LOD<2:
            for z in [1.239,1.761]:B((0,.108,z),(.024,.024,.113),'g')
    # Leave a 10 mm bearing shoulder around the actual turning axes. Foot lands flush.
    for v in F.v:
        u=min(1,max(0,v.z/.47),max(0,(3-v.z)/.47))
        v.y=.015*u+(grade(v.z)-.015*u)*(v.y/height(v.z))
    # The outward face in stow is the underside of leaf 3. A segmented oak shield
    # and directional braces distribute the pin load; edges thin out at the bronze shoe.
    if i==2:
        def strap(x1,z1,x2,z2,w,y0,y1,key):
            d=hypot(z2-z1,x2-x1);dx=.5*w*(z2-z1)/d;dz=.5*w*(x1-x2)/d
            def pt(x,Z,y):
                return (x,y*min(1,max(.04,(3-Z)/.47)),Z)
            def ring(x,Z):
                return [pt(x+dx*u,Z+dz*u,y) for u,y in [(-1,y0),(1,y0),(1,y1),(-1,y1)]]
            ts=[0,1]
            if min(z1,z2)<2.53<max(z1,z2):ts=[0,(2.53-z1)/(z2-z1),1]
            F.sweep([ring(x1+(x2-x1)*t,z1+(z2-z1)*t) for t in ts],key,True)
        for n in line(-.594,.594,lvl(8,8,4)):
            strap(n,2.021,n,2.950,lvl(.142,.142,.26),.011,.021,'o')
        for s in [-1,1]:
            strap(s*.612,2.020,s*.612,2.939,.087,.006,.020,'t')
            if LOD!=2:strap(s*.561,2.043,s*.561,2.931,.016,.007,.017,'g')
            for zb in [2.076,2.883]:
                strap(s*.581,zb,s*.094,2.467,.072,.006,.022,'b')
                if LOD!=2:
                    strap(s*.581,zb,s*.094,2.467,.024,.004,.022,'g')
            if LOD<2:
                for Z in line(2.07,2.893,5):
                    ratio=min(1,(3-Z)/.47)
                    R((s*.614,.014*ratio,Z),(s*.614,.003*ratio,Z),.014,'g',lvl(12,8,6))
        if LOD<2:
            R((0,.021,2.436),(0,.005,2.436),.175,'b',lvl(36,24,8))
            R((0,.014,2.436),(0,.003,2.436),.146,'g',lvl(36,24,8))
            R((0,.010,2.436),(0,.002,2.436),.128,'l',lvl(36,24,8))
            for s in [-1,1]:
                F.sweep([[(s*(.009+.084*cos(t)),y,2.436+.094*sin(t)) for t in line(-pi/2,pi/2,lvl(16,8,5))] for y in [.001,.004]],'g',True)
    # Alternating hollow hinge knuckles with through-pins. Axial gaps 2 mm, 0.6 mm radial clearance.
    for end in [-1,1]:
        z=breaks[i+(1 if end>0 else 0)]
        if z in (0,3):continue
        low=z==breaks[1];axis=.010 if low else .110;sign=1 if low else -1
        for side in [-1,1]:
            mid=side*.413
            if end==1:
                R((mid-.121,axis,z),(mid+.121,axis,z),.004,'b',lvl(12,8,6))
                if LOD!=2:
                    for s in [-1,1]:
                        R((mid+s*.120,axis,z),(mid+s*.126,axis,z),.009,'g',lvl(12,8,6))
            for seg in [-2,-1,0,1,2]:
                if (seg%2==0)!=(end==1):continue
                x=mid+seg*.048
                loops=[]
                for t in line(0,tau,lvl(12,8,8))[:-1]:
                    loops.append([(x+dx,axis+r*cos(t),z+r*sin(t)) for dx,r in ((-.023,.0046),(-.023,.010),(.023,.010),(.023,.0046))])
                F.sweep(loops,'g' if end==1 else 'b',True,False,True)
                B((x,axis+sign*.006,z-end*.019),(.036,.008,.026),'b')
                if not LOD:
                    B((x,axis+sign*.007,z-end*.038),(.027,.009,.035),'g',.002)
    return F.finish(None,base_pts[i])
def group():
    global LOD
    root=node('SHP-10_Attach');root['consumer']='Cutter_WL / SKT_Board_STBD'
    root['units']='m';root['rightHandedLocal']='X transverse; Y up; Z deployed span'
    pivots=[];p0=(0,0,0)
    for j,p in enumerate(base_pts):
        pt=node(['A_Seat','B_Lower','C_Upper'][j],V(p)-V(p0),root if not pivots else pivots[-1]);pivots.append(pt);p0=p
    obs=[]
    for i,pt in enumerate(pivots):
        ob=panel(i);ob.parent=pt;ob.location=(0,0,0);obs.append(ob)
    return [root,*pivots,*obs]
def pose(pivots,theta):
    for ob,ratio in zip(pivots,[-1,2,-2]):ob.rotation_euler.x=theta*ratio
    bpy.context.view_layer.update()
def motion(obs):
    pivots=obs[1:4]
    scene.frame_start=1;scene.frame_end=61;scene.render.fps=30
    for frame in range(1,62):
        t=(frame-1)/60
        pose(pivots,STOP*(1-t*t*(3-2*t)))
        for ob in pivots:ob.keyframe_insert(data_path='rotation_euler',frame=frame)
    scene.frame_set(61)
def colliders():
    root=node('UCX_SHP-10_DeployOnly')
    obs=[root]
    for j,(a,b,w) in enumerate([(0,.47,.619),(.47,breaks[1],.619),(breaks[1],1.34,.619),(1.34,2.53,.75),(2.53,3,.75)]):
        F=Build('UCX_SHP-10_'+str(j))
        F.sweep([[(x,y,z) for x,y in rect(0,grade(z)/2,2*w,grade(z))] for z in (a,b)],'x',True)
        obs.append(F.finish(root,coll=True))
    finish(obs,'SHP-10_Collision')
    for obj in obs:obj.hide_set(True)
    # Two convex guards. Keep the inboard part inside the actual gate width.
    root=node('UCX_SHP-10_StowedOnly');obs=[root]
    for index,(width,z1,z2) in enumerate([(1.204,-.094,.071),(1.484,.071,.232)]):
        F=Build('UCX_SHP-10_Guard_'+str(index));F.box((0,.516,(z1+z2)/2),(width,1.012,z2-z1),'x')
        obs.append(F.finish(root,coll=True))
    finish(obs,'SHP-10_StowedCollision')
    for obj in obs:obj.hide_set(True)
for LOD in [0,1,2]:
    pieces=group();pose(pieces[1:4],0)
    finish(pieces,'SHP-10_LOD'+str(LOD))
    if LOD==0:
        main=pieces;pose(main[1:4],STOP);finish(main,'SHP-10_Stowed')
        motion(main);finish(main,'SHP-10_Motion',True)
    else:
        for p in pieces:p.hide_set(True);p.hide_render=True
colliders()
scene.frame_set(61)
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'source/SHP-10.blend'),compress=True)
Path('qa/build.json').write_text(json.dumps(stats,indent=2))
print('TRIANGLES',[(k,v['triangles']) for k,v in stats.items()])

