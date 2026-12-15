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
    v=np.clip(1.03+f*strength,.65,1.36)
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
        im=grain(kind,round(tile*512),c,{'oak':.094,'teal':.077,'brass':.056,'slate':.068}[kind])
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
    return sorted(set(round(z,5) for z in line(lo,hi,steps)+[-3.0,-1.,0.,.2,1.6,2.0,3.0] if lo<=z<=hi))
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
        side=[(w,y,z) for w,y in [chine(z,f) for f in line(0,1,count)]]
        inside=min(side[-1][0]-.025,max(.018,beam(z)-.119))
        seat=.435
        return side+[(inside,seat,z),(-inside,seat,z)]+[(-x,y,z) for x,y,z in reversed(side)]
    F.sweep([hull_section(z) for z in zz],lambda k,j: 'd' if LOD==0 else ('t' if j not in [0,2*count+2,2*count+3,count] else 'd'),True)
    for s in (-1,1):
        if LOD<2:
            for i in range(count):
                f=i/count;g=(i+1)/count
                def plank(z):
                    p=[(f+.006,.004),(f+.012,.022),(g-.008,.037),(g-.004,.001)] if LOD==0 else [(f+.009,.002),(g-.008,.030)]
                    return [(s*w,y,z) for w,y in (chine(z,t,d) for t,d in p)]
                F.sweep([plank(z) for z in zz],('t' if i>0 else 'd'),LOD==0)
        # continuous sacrificial guard and polished contact lip
        for m,dy,dep,height,outer in [('o',-.121,.105,.176,0),('g',-.188,.03,.038,.001),('g',-.045,.046,.046,.002)]:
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
            profiles=[('t',.110,.110,.255),('o',.576,.158,.106),('g',.516,.132,.028)]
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
    for mat,w,off,h in [('o',.205,0,.12),('g',.133,.002,.039)]:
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
    # threshold set into +X bulwark. End grain warning on sill, no rail across it.
    B((1.918,.65,.90),(.164,.10,1.40),'o',.007 if LOD==0 else 0)
    B((1.977,.6925,.90),(.033,.0151,1.4),'g')
    # Through bolt at the stem and port/starboard tapered cheek sleeves.
    R((0,1.38,5.385),(0,1.634,5.385),.115,'b',lvl(24,16,8),.096)
    R((0,1.634,5.385),(0,1.695,5.385),.115,'g',lvl(24,16,8),.103)
    R((0,1.695,5.385),(0,1.720,5.385),.092,'g',lvl(24,16,8),.052)
    # aft cross-rail returns and upper transom
    for mat,y,h,sz in [('o',1.12,.32,.135),('t',1.275,.27,.104),('o',1.393,.08,.141)]:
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
    return F.finish(root)

first='hull' in sys.argv
masters=[]
for LOD in range(3):
    obs=[hull()]
    if not first:obs.append(deck())
    for obj in obs:writeglb(obj.name,[root,*[o for o in root.children if o.type=='EMPTY'],obj])
    if not first:writeglb('SK-01_LOD'+str(LOD),[root,*[o for o in root.children if o.type=='EMPTY'],*obs])
    if LOD>0:
        for o in obs:o.hide_render=True;o.hide_set(True)
    else:masters=obs
#
with open('qa/generator.json','w') as f:json.dump(stats,f,indent=2)
print('STATS',json.dumps(stats))
bpy.ops.object.select_all(action='DESELECT')
for ob in masters:ob.select_set(True)
bpy.context.view_layer.objects.active=masters[0]
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/('source/SK-01.blend' if not first else 'source/keel.blend')),compress=True)

