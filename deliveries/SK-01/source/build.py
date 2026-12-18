"""S-K 01 • Finn • Blender 4.3.2. Execute with blender -b -t 2 -P source/build.py -- hull|all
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
    # Float image, then encode to sRGB PNG once and use the file that travels in GLB.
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
mat('w','MAT-09 • Lit amber glass','FDB25D',0,.89,emiss='ff9f39')
mat('i','MAT-10 • Inlay','ead8ae',0,.30)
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
def stations(lo,hi,steps):
    return sorted(set(round(z,5) for z in [lo,hi]+line(lo,hi,steps)+[-3.0,-1.,0.,.2,1.6,2.0,3.0] if lo-.000001<=z<=hi+.000001))
def beam(z):
    q=max(0,abs(z)-1.65)/(3.77 if z>=0 else 3.73)
    return 2.-(1.91 if z>=0 else 1.47)*q**(1.95 if z>=0 else 2.45)
def sheer(z):
    return .70+(.64 if z>=0 else .44)*(abs(z)/5.42)**4
def base(z):
    return -.655+(.76 if z>=0 else .50)*(abs(z)/5.42)**3
def keel(z):
    return base(z)-.125
def curve(z,y):
    # Rational tumblehome from keel to timber ledge.
    h=(y-base(z))/(sheer(z)-base(z))
    return min(beam(z)-.065, max(.04,(beam(z)-.065)*sqrt(max(.0,1-(1-clamp(h))**2.6))+.035))
def chine(z,f,off=0):
    h=(1-cos(f*pi*.5))
    y=base(z)+(sheer(z)-base(z))*h
    w=.058+(beam(z)-.123)*sin(f*pi*.5)
    return w+off,y


def hull():
    F=Build('SHP-01_LOD'+str(LOD)); B=F.box;R=F.rod
    zz=stations(-5.38,5.42,lvl(27,15,9))
    # Full-width hull: raised strakes over the dark seam caulking, with return under the deck.
    count=lvl(6,6,5)
    def hull_section(z):
        side=[(max(.016,w-.028),y,z) for w,y in [chine(z,f) for f in line(0,1,count)]]
        inside=max(.010,min(side[-1][0]-.017,max(.018,beam(z)-.125)))
        seat=.435
        return side+[(inside,seat,z),(-inside,seat,z)]+[(-x,y,z) for x,y,z in reversed(side)]
    F.sweep([hull_section(z) for z in zz],lambda k,j: 'd' if LOD==0 else ('t' if j not in [0,2*count+2,2*count+3,count] else 'd'),True)
    for s in (-1,1):
        if LOD<2:
            for i in range(count):
                f=i/count;g=(i+1)/count
                def plank(z):
                    p=[(f+.006,.004),(f+.012,.022),(g-.008,.037),(g-.004,.001)] if LOD==0 else [(f+.005,.004),(f+.010,.026),(g-.005,.038),(g-.003,.002)]
                    return [(s*w,y,z) for w,y in (chine(z,t,d) for t,d in p)]
                F.sweep([plank(z) for z in zz],('t' if i>0 else 'd'),True)
        # continuous sacrificial guard and polished contact lip
        for m,dy,dep,height,outer in [('g',-.121,.105,.176,0),('g',-.188,.03,.038,.001),('r',-.045,.046,.046,.002)]:
            if LOD==2 and m=='g' and dy<-.15:continue
            def band(z):
                bot=sheer(z)+dy
                return [(s*w,y,z) for w,y in rect(beam(z)-dep/2-outer,bot,dep,height,.009 if LOD==0 else 0)]
            F.sweep([band(z) for z in zz],m,True)
        for lo,hi in ([(-5.34,.20),(1.60,5.34)] if s>0 else [(-5.34,5.34)]):
            n=max(3,round((hi-lo)*lvl(2.3,1.45,.82)))
            deck=line(lo,hi,n)
            def rail(z,dy):
                return (beam(z)-.094,sheer(z)+dy-.315*abs(z/5.42)**3)
            profiles=[('t',.110,.110,.255),('r',.576,.158,.106),('g',.516,.132,.028)]
            if LOD==0:profiles.extend([('o',.323,.063,.054),('g',.242,.125,.035)])
            for m,dy,w,h in profiles:
                if LOD==2 and m=='g':continue
                def section(z):
                    x,y=rail(z,dy)
                    return [(s*a,b,z) for a,b in rect(x,y,w,h,.014 if LOD==0 else 0)]
                F.sweep([section(z) for z in deck],m,True)
            for z in line(lo+.054,hi-.054,max(1,round((hi-lo)/lvl(.92,1.23,2.4)))):
                x,y=rail(z,.33)
                B((s*x,y,z),(.113,.469,.093),'o',.012 if LOD==0 else 0)
                if LOD==0:
                    for dy in [-.064,.17]:B((s*x,y+dy,z),(.132,.044,.11),'g',.008)
                    R((s*(x+.052),y-.18,z),(s*(x+.083),y-.18,z),.029,'g',8)
        if LOD<2:
            for z in [-4.7,-3.8,-2.78,-1.6,-.48,.56,1.58,2.65,3.53,4.25]:
                y=sheer(z)-.335; x=min(1.929,chine(z,acos(1-(y-base(z))/(sheer(z)-base(z)))*2/pi)[0])
                R((s*(x-.037),y,z),(s*(x+.054),y,z),.053,'b',lvl(12,6,5))
                if LOD==0:R((s*(x+.054),y,z),(s*(x+.065),y,z),.036,'g',10,.027)
        # Rounded bronze wing attachment fittings; wing geometry itself is not in this order.
        if LOD<2:
            for z in [-2.40,2.38]:
                x=min(1.864,beam(z)-.10);y=sheer(z)+.035
                R((s*x,y,z),(s*(x+.091),y,z),.120,'b',14)
                R((s*(x+.091),y,z),(s*(x+.127),y,z),.092,'g',14,.080)
                R((s*(x+.127),y,z),(s*(x+.135),y,z),.053,'d',10)
    # keel, curved forefoot and rising brass-capped stem
    tail=[(z,keel(z)) for z in zz]
    path=[(-5.445,1.34),(-5.445,.49),(-5.425,.058)]+tail+[(5.447,.51),(5.449,1.372),(5.402,1.605)]
    for mat,w,off,h in [('r',.205,0,.12),('g',.133,.002,.039)]:
        looprows=[]
        for i,(z,y) in enumerate(path):
            prev=path[max(i-1,0)];nxt=path[min(i+1,len(path)-1)];ny=nxt[0]-prev[0];nz=prev[1]-nxt[1];sc=hypot(ny,nz)
            looprows.append([(x,y+(d+off)*ny/sc,z+(d+off)*nz/sc) for x,d in rect(0,h*.5,w,h,.008 if LOD==0 else 0)])
        if mat=='g':
            # slim metal protective edge clears outer keel by eight mm, except at datum
            looprows=[[(x,max(-.780,y-.006),z) for x,y,z in row] for row in looprows]
        F.sweep(looprows,mat,True)
    # Hand-fitted raised stem cheeks close the angle where the gunwale meets the forward stem.
    for side in (-1,1):
        def return_row(z):
            x=max(.0,beam(z)-.025)
            return [(side*a,b,z) for a,b in rect(x-.097,sheer(z)+.064,.166,.412,.027 if LOD==0 else 0)]
        F.sweep([return_row(z) for z in line(4.92,5.365,lvl(7,4,2))],'o',True)
        if LOD<2:
            # Tapered brass cap and shoulder bolsters on the raised cheeks.
            for z in [5.00,5.19,5.322]:
                w=beam(z);y=sheer(z)+.092
                R((side*(w-.068),y,z),(side*w,y,z),.056,'g',lvl(10,7,6),.046)
    # Sealed inner deadwood: overlap between the rabbet and garboard strake without altering datum.
    F.sweep([[(x,y,z) for x,y in rect(0,keel(z)+.139,.160,.137)] for z in zz],'d',True)
    B((0,.503,-5.412),(.135,1.251,.116),'r')
    B((0,.596,5.397),(.137,1.147,.115),'r')
    # threshold set into +X bulwark. End grain warning on sill, no rail across it.
    B((1.918,.65,.90),(.164,.099,1.40),'o',.007 if LOD==0 else 0)
    B((1.977,.6925,.90),(.033,.015,1.4),'g')
    # Through bolt at the stem and port/starboard tapered cheek sleeves.
    R((0,1.38,5.385),(0,1.634,5.385),.115,'b',lvl(24,16,8),.096)
    R((0,1.634,5.385),(0,1.695,5.385),.115,'g',lvl(24,16,8),.103)
    R((0,1.695,5.385),(0,1.720,5.385),.092,'g',lvl(24,16,8),.052)
    # aft cross-rail returns and upper transom
    for mat,y,h,sz in [('o',1.12,.32,.135),('t',1.275,.27,.104),('r',1.393,.08,.141)]:
        B((0,y,-5.385),(1.04,h,sz),mat,.015 if LOD==0 else 0)
    B((0,1.296,-5.456),(.181,.234,.088),'g',.014 if LOD==0 else 0)
    if LOD<2:
        R((0,1.296,-5.497),(0,1.296,-5.5),.061,'b',12)
        for s in [-1,1]:
            R((s*.072,1.531,5.35),(s*.125,1.531,5.35),.065,'g',12,.05)
        # sprung knee pads above stern & bow, shaped to the lifted sheer
    # deck fillers beyond the deck cassette, under the raised returns
    for j,section in enumerate([line(-5.34,-4.47,lvl(7,4,2)),line(4.47,5.34,lvl(7,4,2))]):
        F.sweep([[(w,y,z) for w,y in rect(0,sheer(z)+.006,2*max(.07,beam(z)-.099),.036)] for z in section],'o',True)
        # Return face closing the gap to the short raised fore and aft deck ends.
        z=4.476 if j else -4.476
        w=beam(z)-.105
        hh=sheer(z)-.671
        B((0,.674+hh/2,z),(2*w,hh,.057),'r',.012 if LOD==0 else 0)
        if LOD<2:
            B((0,.677+hh,z),(2*w,.025,.072),'g')
            for x in [-.62*w,.62*w]:
                B((x,.675+hh/2,z),(.043,hh,.072),'g')
    # Brass forefoot and the raised, lapis-set socket strike. An inset split sun marks centreline.
    if LOD<2:
        R((0,1.244,5.325),(0,1.244,5.475),.184,'g',lvl(24,12,8),.163)
        R((0,1.244,5.475),(0,1.244,5.487),.138,'l',lvl(24,12,8))
        for sign in [-1,1]:
            cap=[(sign*(.011+.096*cos(t)),1.244+.104*sin(t)) for t in line(-pi/2,pi/2,lvl(12,6,4))]
            F.sweep([[(x,y,z) for x,y in cap] for z in [5.485,5.497]],'g',True)
        for s in [-1,1]:
            # Long bronze cheek plate along the curved stem and exposed stop on the transom.
            for z in [5.278,-5.277]:
                x=beam(z)-.093
                B((s*x,sheer(z)+.17,z),(.097,.399,.089),'b',.012 if LOD==0 else 0)
            for z in [-4.763,-2.90,-1.12,2.62,4.225]:
                x=beam(z)-.109
                y=sheer(z)+.580-.315*abs(z/5.42)**3
                B((s*x,y,z),(.187,.124,.082),'g',.011 if LOD==0 else 0)
                if LOD==0:
                    B((s*x,y+.064,z),(.132,.021,.052),'b',.004)
    # Transom strakes and curved shoulder framing, mechanically tied into the rudder shoe.
    if LOD<2:
        z=-5.38
        for i in range(5):
            w=chine(z,(i+1)/6)[0]
            y0=chine(z,i/6)[1];y1=chine(z,(i+1)/6)[1]
            if i==0:continue
            p=chine(z,i/6)[0]
            F.sweep([[(-p,y0+.006,Z),(p,y0+.006,Z),(w,y1-.006,Z),(-w,y1-.006,Z)] for Z in (-5.374,-5.409)],'t',True)
        B((0,.982,-5.409),(1.05,.109,.076),'g',.011)
        for side in (-1,1):
            B((side*.492,1.244,-5.431),(.068,.383,.094),'r',.011)
            B((side*.492,1.394,-5.431),(.087,.058,.11),'g',.012)
            B((side*.492,1.078,-5.431),(.087,.054,.11),'g',.012)
            for y in [.29,.76,1.222]:
                B((side*.083,y,-5.441),(.060,.085,.10),'g',.012)
        # Stem rubbing shoe: brass cap follows keel without expanding the 11 m envelope.
        B((0,.764,5.456),(.134,.784,.052),'g',.012)
        B((0,.72,-5.483),(.130,1.099,.027),'b',.008)
    else:
        B((0,.652,-5.382),(.76,.517,.041),'t')
    return F.finish(root)
def make_root():
    rt=node('Cutter_WL');rt['upAxis']='+Y';rt['bowAxis']='+Z';rt['units']='m'; rt['revision']='SK-01 v001'
    for key,pt in {'Board_STBD':(2,.70,.90),'Fin_Hinge_R':(1.93,.745,2.38),'Fin_Hinge_L':(-1.93,.745,2.38),'Bow':(0,1.72,5.385),'Rudder':(0,.44,-5.450),'MastFoot':(0,.70,2.61),'Helm':(.41,.70,1.61)}.items():node('SKT_'+key,pt,rt)
    return rt
def writeglb(filename,obs):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in obs:obj.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    bpy.ops.export_scene.gltf(filepath=str(HERE/'exports'/(filename+'.glb')),export_format='GLB',export_yup=True,export_texcoords=True,export_tangents=True,export_extras=True,use_selection=True,export_cameras=False,export_lights=False)
root=make_root()


def dk(z):return min(1.85,beam(z)-.131)
def deck():
    F=Build('SHP-03_LOD'+str(LOD));B=F.box;R=F.rod
    zz=stations(-4.5,4.5,lvl(30,18,10))
    # One recessed sprung cassette, caulking visible between individual fore-aft planks.
    F.sweep([[(x,y,z) for x,y in rect(0,.5695,2*dk(z),.239,.012 if LOD==0 else 0)] for z in zz],'d',True)
    if LOD==2:
        F.sweep([[(x,y,z) for x,y in rect(0,.689,2*dk(z),.02)] for z in zz],'o',True)
    else:
        for s in [-1,1]:
            for j in range(11):
                X=j*.1575+.003; U=X+.151
                # Rectangular boards at varying stations, coped to inside perimeter strakes
                def cut(z):return min(U,dk(z)-.110)
                run=[z for z in zz if cut(z)-X>.011]
                def last(ok,bad):
                    for _ in range(14):
                        m=(ok+bad)*.5
                        if cut(m)-X>.011:ok=m
                        else:bad=m
                    return ok
                if run[0]>-4.5: run.insert(0,last(run[0],-4.50))
                if run[-1]<4.5:run.append(last(run[-1],4.50))
                head=run[0];foot=run[-1]
                splits=[head]+[t for t in [-2.74+.66*(j%4),.65+.73*(j%4)] if head+.40<t<foot-.40]+[foot]
                for a,b in zip(splits,splits[1:]):
                    s0=a+.003;s1=b-.003
                    edges=[s0]+[z for z in run if s0+.005<z<s1-.005]+[s1]
                    rows=[]
                    for z in edges:
                        w=cut(z)-X
                        rows.append([(x,y,z) for x,y in rect(s*(X+.5*w),.685,w,.028,.004 if LOD==0 else 0)])
                    F.sweep(rows,'o',True)
                    if LOD==0:
                        for z in [s0+.066,s1-.066]:
                            if cut(z)>X+.110:R((s*(X+.075),.697,z),(s*(X+.075),.700,z),.012,'b',7)
            for m,d,w,ht in [('o',.056,.105,.04),('g',.091,.014,.042)]:
                F.sweep([[(x,y,z) for x,y in rect(s*(dk(z)-d),.699-ht/2,w,ht,.003 if LOD==0 else 0)] for z in zz],m,True)
    # Two circular, flush socket reinforcement doublers and cut-in keyways, no external gear.
    for x,z,r in [(0,2.61,.262),(.41,1.61,.175)]:
        for a,b,k in [(.76,1.,'g'),(.28,.76,'b'),(.135,.28,'g')]:
            ring=[]
            for i in range(lvl(32,16,8)):
                t=tau*i/lvl(32,16,8)
                ring.append([(x+d*r*cos(t),y,z+d*r*sin(t)) for d,y in [(a,.686),(b,.686),(b,.700),(a,.700)]])
            F.sweep(ring,k,True,loop=True)
    if LOD==0:
        # Flush cleat sockets integral to edge trim. Metal fasteners on well-used outer planks.
        for s in [-1,1]:
            for z in line(-4.1,4.1,18):R((s*(dk(z)-.045),.695,z),(s*(dk(z)-.045),.700,z),.018,'g',8)
    # Two laid-in service hatches at the exposed ends of the deck, inset ring pulls and keyed mitres.
    if LOD<2:
        for z0 in [-3.492,3.577]:
            W=1.211; D=.720
            for s in [-1,1]:
                B((s*.5*W,.691,z0),(.042,.018,D+.026),'r')
                B((0,.691,z0+s*D*.5),(W-.042,.018,.042),'r')
                B((s*(W*.5-.037),.691,z0),(.014,.018,D-.040),'g')
                B((0,.691,z0+s*(.5*D-.037)),(W-.086,.018,.014),'g')
                for k in [-1,1]:
                    B((s*.517,.692,z0+k*.287),(.085,.016,.048),'b')
                if LOD==0:
                    for side in [-1,1]:
                        R((s*.491,.693,z0+side*.231),(s*.491,.700,z0+side*.231),.023,'b',10)
            B((0,.694,z0),(.077,.012,.169),'d')
            R((0,.692,z0),(0,.700,z0),.037,'g',lvl(16,8,6))
        for z in [-3.050,3.077]:
            for x in [-.925,.925]:
                B((x,.690,z),(.036,.020,.565),'r')
                B((x,.691,z-.321),(.082,.018,.071),'g')
    return F.finish(root)


CZ=-.78
def cabin():
    F=Build('SHP-02_LOD'+str(LOD));B=F.box; R=F.rod
    # Lower wall 1.80 x 3.02 m, forward opening, eaves extend over the passage.
    # Position in a wall frame: horizontal U, outward projection D, Y vertical.
    for long in (True,False):
        for s in (-1,1):
            W=3.02 if long else 1.80
            front=not long and s==1
            def pt(u,y,d):return (s*(.9+d),y,CZ+u) if long else (u,y,CZ+s*(1.51+d))
            def bay(x,y,p,w,h,deep,m,r=0):
                B(pt(x,y,p),(deep,h,w) if long else (w,h,deep),m,r if LOD==0 else 0)
            if front:
                for j in (-1,1):bay(j*.685,1.73,-.056,.43,2.06,.112,'t',.009)
            else:bay(0,1.73,-.056,W,2.06,.112,'t',.009)
            base=[(-.686,.428),(.686,.428)] if front else [(0,W)]
            for ctr,w in base:
                bay(ctr,.796,.010,w,.166,.056,'o',.009)
                if LOD<2:
                    for y,h,m in [(.895,.028,'g'),(1.206,.056,'o'),(1.25,.023,'g')]:
                        bay(ctr,y,.032,w,h,.055,m,.003)
                    n=round(w/.146)
                    for k in range(n):
                        u=ctr-w/2+(k+.5)*w/n
                        bay(u,1.046,.006,w/n-.010,.277,.041,'o' if not front else 't',.005)
                        if LOD==0:bay(u,1.985,.001,w/n-.010,1.41,.021,'t',.004)
                bay(ctr,2.64,.0,w,.105,.085,'o',.008)
            bay(0,2.729,-.012,W+.13,.103,.119,'o',.017)
            bay(0,2.668,.041,W+.13,.035,.046,'g',.004)
            pillars=[-1.464,-.49,.49,1.464] if long else ([-.845,-.512,.512,.845] if front else [-.845,0,.845])
            for u in pillars:
                bay(u,1.701,.036,.117,1.998,.111,'r',.014)
                if LOD<2:
                    for y,h,d,m in [(.88,.141,.133,'b'),(1.,.038,.144,'g'),(2.57,.114,.139,'b'),(2.495,.036,.141,'g')]:
                        bay(u,y,.044,d,h,.129,m,.007)
                    if LOD==0:
                        bay(u,1.773,.095,.018,1.40,.014,'g',.002)
                        for y in (.873,2.564):R(pt(u,y,.104),pt(u,y,.12),.022,'g',8,.016)
            def arch(cx,rad,sy,rise,projection,w,thick,mat):
                ring=[]
                for t in line(0,pi,lvl(12,8,5)):
                    ring.append([pt(cx+(rad+d)*cos(t),sy+(rise+d)*sin(t),projection+j) for j,d in rect(0,0,thick,w,.004 if LOD==0 else 0)])
                F.sweep(ring,mat,True)
            if front:
                # Genuine open entry and an inset threshold. No door leaf in this commission.
                bay(0,2.724,-.05,.965,.073,.10,'o')
                if LOD<2:
                    for j in [-1,1]:
                        R(pt(j*.685,1.836,.014),pt(j*.685,1.836,.062),.113,'g',14,.106)
                        R(pt(j*.685,1.836,.061),pt(j*.685,1.836,.079),.085,'l',14)
                        bay(j*.685,1.836,.082,.021,.147,.014,'g')
                continue
            N=3 if long else 2
            for cx in ([-.984,0,.984] if long else [-.423,.423]):
                a=.318 if long else .260
                sh=2.124;rise=.279;low=1.344
                # The smoked amber glazing is thick, with a solid recessed return.
                fill=[(cx-a,low),(cx+a,low)]+[(cx+a*cos(t),sh+rise*sin(t)) for t in line(0,pi,lvl(12,8,5))]
                F.sweep([[pt(u,y,d) for u,y in fill] for d in [.013,.033]],'w',True)
                arch(cx,a+.022,sh,rise+.020,.042,.075,.097,'r')
                for j in [-1,1]:bay(cx+j*(a+.022),(low+sh)/2,.043,.074,sh-low+.003,.094,'r',.008)
                bay(cx,low,.045,a*2+.147,.085,.106,'o',.009)
                if LOD<2:
                    arch(cx,a-.013,sh,rise-.014,.058,.019,.043,'g')
                    for j in [-1,1]:bay(cx+j*(a-.013),(low+sh)/2,.058,.019,sh-low,.045,'g')
                    bay(cx,sh,.052,2*a,.047,.044,'o',.004)
                    bay(cx,(sh+rise+low)/2,.053,.042,sh+rise-low,.059,'o',.005)
                    bay(cx,.5*(sh+low),.046,2*a,.031,.045,'o',.005)
                    bay(cx,low-.041,.074,2*a+.176,.029,.078,'g',.005)
                    if LOD==0:
                        for j in [-1,1]:R(pt(cx,sh,.052),pt(cx+j*a*.70,sh+rise*.72,.052),.012,'g',6)
                        bay(cx,sh+rise+.061,.071,.082,.127,.078,'g',.012)
                        R(pt(cx,sh+rise+.055,.103),pt(cx,sh+rise+.055,.122),.024,'b',8)
    # Copper barrel roof and rolled brass standing seams above deep overhang.
    def crown(x,z):
        return 2.78+.209*(1-(abs(x)/1.50)**1.92)+.042*(1-(abs(z)/2)**2)
    xs=line(-1.5,1.5,lvl(20,12,8)); zs=line(-2,2,lvl(12,8,4))
    def crown_row(z):
        return [(x,crown(x,z),CZ+z) for x in xs]+[(x,crown(x,z)-.111,CZ+z) for x in reversed(xs)]
    F.sweep([crown_row(z) for z in zs],lambda k,j:'l' if j<len(xs)-1 else 'o',True)
    # Wide rounded fascia follows the same crown.
    for side in [-1,1]:
        for depth,thick,height,m in [(-.051,.081,.141,'g'),(-.108,.047,.058,'o')]:
            if LOD==2 and m=='o':continue
            F.sweep([[(x,y,CZ+side*z) for z,y in rect(2-thick/2,crown(x,2)+depth,thick,height,.016 if LOD==0 else 0)] for x in xs],m,True)
            F.sweep([[(side*x,y,CZ+z) for x,y in rect(1.5-thick/2,crown(1.5,z)+depth,thick,height,.016 if LOD==0 else 0)] for z in zs],m,True)
        if LOD<2:
            for z in (-1.34,-.52,.52,1.34):
                # Underslung oak struts kept above the player head envelope.
                R((side*.93,2.589,CZ+z),(side*1.36,2.719,CZ+z),.041,'o',8,.053)
    if LOD<2:
        for z in line(-1.46,1.46,lvl(6,4,2)):
            F.sweep([[(x,y,CZ+t) for t,y in rect(z,crown(x,z)+.005,.032,.028,.005 if LOD==0 else 0)] for x in xs],'b',True)
        for x in [-1.27,0,1.27]:
            F.sweep([[(t,y,CZ+z) for t,y in rect(x,crown(x,z)+.014,.029,.034,.005 if LOD==0 else 0)] for z in zs],'g',True)
    # Round ventilator, aft of centre to keep solar glare out of the helm.
    for y0,y1,r0,r1,m in [(2.988,3.036,.241,.197,'b'),(3.036,3.073,.168,.17,'d'),(3.073,3.10,.242,.202,'g')]:
        R((0,y0,CZ-1.075),(0,y1,CZ-1.075),r0,m,lvl(24,14,8),r1)
    if LOD==0:
        for t in line(0,tau*11/12,11):
            x=.174*cos(t);z=CZ-1.075+.174*sin(t)
            R((x,3.034,z),(x,3.077,z),.010,'g',6)
    # Secondary decorative brass plate with set lapis glass above the entry, and two knees.
    if LOD<2:
        for sign in (-1,1):
            z=CZ+1.56
            R((sign*.914,2.61,z),(sign*1.279,2.765,z),.053,'r',8,.064)
            B((sign*.985,2.63,z),(.062,.126,.145),'g',.012 if LOD==0 else 0)
            if LOD==0:
                for z in [CZ+1.88,CZ-1.88]:
                    R((sign*1.391,crown(1.391,z-CZ)-.021,z),(sign*1.391,crown(1.391,z-CZ)+.018,z),.041,'g',10,.031)
        R((0,2.849,CZ+1.879),(0,2.849,CZ+1.982),.126,'b',16,.122)
        R((0,2.849,CZ+1.982),(0,2.849,CZ+1.996),.102,'g',16)
        R((0,2.849,CZ+1.996),(0,2.849,CZ+2.0),.067,'l',16)
    # Natural light behind the aft glass, timber rebates on the inside rather than an empty black volume.
    if LOD<2:
        for x in [-.418,.418]:
            B((x,1.880,CZ-1.386),(.537,.952,.039),'w',.018)
            B((x,1.885,CZ-1.356),(.028,1.0,.036),'r')
            B((x,1.86,CZ-1.356),(.54,.044,.037),'r')
            for side in [-1,1]:
                B((x+.278*side,1.866,CZ-1.369),(.069,1.05,.08),'r')
                B((x,1.866+side*.496,CZ-1.369),(.573,.055,.08),'r')
        for s in [-1,1]:
            for zz in [-.98,0,.98]:
                B((s*.782,1.854,CZ+zz),(.047,.957,.633),'w',.008)
                B((s*.741,1.854,CZ+zz),(.037,.991,.023),'r')
                B((s*.741,1.854,CZ+zz),(.037,.031,.673),'r')
    return F.finish(root)


def collision():
    hullct=[]
    def save(b):
        obj=b.finish(root,coll=True)
        hullct.append(obj)
    def box(name,c,s):
        b=Build(name);b.box(c,s,'x');save(b)
    B=Build('UCX_SHP-03_Deck')
    B.sweep([[(x,y,z) for x,y in rect(0,.608,2*dk(z),.184)] for z in line(-4.50,4.50,16)],'x',True)
    save(B)
    box('UCX_SHP-01_Sill',(1.92,.65,.9),(.16,.1,1.40))
    for s in [-1,1]:
        box('UCX_SHP-02_Wall'+str(s),(s*.896,1.68,CZ),(.212,1.96,3.20))
        box('UCX_SHP-02_Pier'+str(s),(s*.658,1.68,CZ+1.486),(.412,1.96,.23))
        ranges=([(-4.5,.20),(1.6,4.5)] if s>0 else [(-4.5,4.5)])
        for i,(a,b) in enumerate(ranges):
            zz=line(a,b,ceil((b-a)/.75))
            for k,(z1,z2) in enumerate(zip(zz,zz[1:])):
                c=Build('UCX_SHP-01_Rail_%d_%d_%02d'%(s,i,k))
                c.sweep([[(x,y,z) for x,y in rect(s*(beam(z)-.100),1.02,.16,.68)] for z in (z1,z2)],'x',True)
                save(c)
        box('UCX_SHP-01_Stop%d'%s,(0,1.05,s*4.49),(dk(s*4.5)*2,.72,.08))
    box('UCX_SHP-02_Aft',(0,1.68,CZ-1.50),(1.80,1.96,.21))
    box('UCX_SHP-02_Roof',(0,2.87,CZ),(3,.44,4))
    # Simplified structural body, broad dynamic collision; top never above the walk surface.
    for idx,(a,b) in enumerate(zip([-5.42,-3.1,1.65,3.98],[-3.1,1.65,3.98,5.42])):
        c=Build('UCX_SHP-01_Hull_%d'%idx)
        c.sweep([[(x,y,z) for x,y in [(-beam(z),.59),(beam(z),.59),(beam(z)*.81,0),(.075,keel(z)),(-.075,keel(z)),(-beam(z)*.81,0)]] for z in [a,b]],'x',True)
        save(c)
    writeglb('SK-01_Collision',[root,*hullct])
    for o in hullct:o.hide_set(True)


first='hull' in sys.argv
masters=[]
for LOD in range(3):
    obs=[hull()]
    if not first:obs.extend([deck(),cabin()])
    for obj in obs:writeglb(obj.name,[root,*[o for o in root.children if o.type=='EMPTY'],obj])
    if not first:writeglb('SK-01_LOD'+str(LOD),[root,*[o for o in root.children if o.type=='EMPTY'],*obs])
    if LOD>0:
        for o in obs:o.hide_render=True;o.hide_set(True)
    else:masters=obs
if not first:collision()
with open('qa/generator.json','w') as f:json.dump(stats,f,indent=2)
print('STATS',json.dumps(stats))
bpy.ops.object.select_all(action='DESELECT')
for ob in masters:ob.select_set(True)
bpy.context.view_layer.objects.active=masters[0]
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/('source/SK-01.blend' if not first else 'source/keel.blend')),compress=True)

