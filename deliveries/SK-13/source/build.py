"""SK-13 • Finn • Blender 4.3.2. Execute with blender -b -t 2 -P source/build.py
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
mat('l','MAT-03 • Lapis enamel','244788',0,.68,'slate',.5)
mat('w','MAT-09 • Lit amber glass','FDB25D',0,.89,emiss='ff9f39')
mat('i','MAT-10 • Linen','ead8ae',0,.12)
mat('e','MAT-09 • Amber frost','f8b25a',0,.82,emiss='ff8625')
mat('f','MAT-09 • Warm optic','fff0ce',0,.75,emiss='ffda76')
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
def child(F,pt,center):
    obj=F.finish(None,center)
    obj.parent=pt;obj.location=(0,0,0);return obj
def hide(obs):
    for o in obs:o.hide_set(True);o.hide_render=True
def clip(mover,idx,angle,obs,stem):
    scene.frame_start=1;scene.frame_end=61;scene.render.fps=30
    for f in range(61):
        mover.rotation_euler[idx]=angle(f/60)
        mover.keyframe_insert(data_path='rotation_euler',frame=f+1)
    scene.frame_set(1);finish(obs,stem+'_Motion',True)
def empty(stem,center,pivot,label):
    root=node(stem+'_Attach');root['units']='m';root['consumer']='Cutter_WL • '+label;root['prototype']=True
    ctr=node(pivot,center,root)
    return root,ctr
def profile_lo(prof):
    return prof[0] if LOD==0 else prof[1] if LOD==1 else prof[2]


# HELM: local Y=0 on existing deck doubler. Local +Z remains the bow.
wc=(0,.480,.141)
def helm():
    root,W=empty('SHP-09',wc,'Helm_Bearing','SKT_Helm')
    S=Build('SHP-09_Seat_LOD'+str(LOD));T=Build('SHP-09_Wheel_LOD'+str(LOD))
    N=lvl(32,16,8);U=lvl(14,10,6)
    S.box((0,.015,.201),(.90,.030,.131),'b',.006 if not LOD else 0)
    S.box((0,.009,.173),(.31,.018,.25),'g',.006 if not LOD else 0)
    # Fixed plinth and sill brace behind the sweep of the handles.
    S.box((0,.027,.231),(.27,.024,.128),'t',.005 if not LOD else 0)
    S.sweep([[(x,h,z) for x,z in rect(0,.242,w,d,.010 if not LOD else 0)] for h,w,d in
        [( .034,.237,.104),(.086,.160,.085),(.345,.084,.068),(.434,.14,.087)]],'o',True)
    for side in [-1,1]:
        if LOD<2:
            S.box((side*.394,.021,.201),(.081,.031,.124),'g',.007 if LOD==0 else 0)
            S.rod((side*.394,.031,.201),(side*.394,.044,.201),.020,'d',8)
            S.rod((side*.352,.033,.248),(side*.056,.245,.247),.022,'b',10,.014)
            S.rod((side*.352,.025,.248),(side*.352,.047,.248),.026,'g',10)
            S.box((side*.158,.021,.201),(.038,.028,.133),'g',.004)
        if not LOD:
            for z in [.157,.242]:
                S.rod((side*.415,.035,z),(side*.415,.041,z),.008,'b',8)
            S.rod((side*.342,.045,.246),(side*.325,.057,.246),.028,'g',12)
            S.rod((side*.097,.216,.247),(side*.079,.229,.247),.021,'g',12)
    for h,w,d in [(.063,.212,.111),(.097,.168,.100),(.350,.125,.091),(.404,.153,.106)]:
        if LOD==2 and h in [.097,.350]:continue
        S.box((0,h,.242),(w,.020,d),'g',.004 if not LOD else 0)
    turn(S,2,(0,.48,0),[(.194,.061),(.202,.075),(.275,.075),(.292,.050)],'b',N)
    if LOD<2:
        turn(S,2,(0,.48,0),[(.213,.079),(.224,.079)],'g',N)
        turn(S,2,(0,.48,0),[(.255,.079),(.267,.079)],'g',N)
        turn(S,2,(0,.48,0),[(.284,.044),(.294,.040)],'l',N)
    # A steel axle rides inside the journal, represented by a hidden bearing clearance.
    turn(S,2,(0,.480,0),[(.189,.027),(.199,.027)],'d',N)
    # Actual swept wood ring; tangential grain follows the circumference, not the world axes.
    if LOD==0:
        annulus(T,2,wc,[(-.030,.238),(-.036,.246),(-.036,.284),(-.030,.294),(.030,.294),(.036,.284),(.036,.246),(.030,.238)],'o',64)
    else:annulus(T,2,wc,[(-.035,.239),(-.035,.294),(.035,.294),(.035,.239)],'o',lvl(64,40,24))
    for rad in [.244,.289]:
        if LOD==2 and rad==.244:continue
        annulus(T,2,wc,[(-.039,rad-.004),(-.039,rad+.004),(.039,rad+.004),(.039,rad-.004)],'g',lvl(64,40,24))
    for j in range(8):
        angle=j*pi/4;u=V((cos(angle),sin(angle),0));q=V((-sin(angle),cos(angle),0))
        def pt(t,s=0,d=0):return V(wc)+u*t+q*s+V((0,0,d))
        def lathe(profile,key,n):
            T.sweep([[pt(t,rad*cos(i*tau/n),rad*sin(i*tau/n)) for i in range(n)] for t,rad in profile],key,True)
        shaft=profile_lo([[(.080,.021),(.112,.021),(.127,.016),(.143,.0145),(.178,.019),(.214,.0145),(.224,.020),(.255,.020)],
             [(.080,.021),(.140,.015),(.180,.019),(.212,.015),(.255,.020)],[(.080,.018),(.256,.018)]])
        lathe(shaft,'o',U)
        grip=profile_lo([[(.280,.021),(.314,.023),(.330,.018),(.347,.018),(.373,.027),(.390,.031),(.404,.029),(.415,.021),(.420,.012)],
           [(.280,.022),(.347,.018),(.388,.031),(.412,.024),(.420,.012)],[(.280,.021),(.347,.017),(.390,.031),(.420,.016)]])
        lathe(grip,'o',U)
        if LOD<2:
            for a,b,r in [(.098,.112,.025),(.221,.231,.024),(.301,.315,.027)]:
                if LOD==1 and a==.221:continue
                lathe([(a,r),(b,r)],'g',U)
        if not LOD:
            for a in [.121,.210,.325]:lathe([(a,.020),(a+.004,.020)],'b',12)
        # Bronze rim clamps and hand-peened studs.
        T.sweep([[(pt(r,s,d)) for s,d in rect(0,0,.057,.086,.005 if not LOD else 0)] for r in [.231,.300]],'g',True)
        if LOD!=2:
            for face in [-1,1]:
                T.rod(pt(.266,0,.040*face),pt(.266,0,.048*face),.0127,'b',lvl(10,7,5),.009)
        if not LOD:
            for pos in [-.019,.019]:T.rod(pt(.243,pos,-.042),pt(.243,pos,-.046),.0038,'d',6)
    # Hub faces aft. Warm gold split sun and single ivory grip mark wheel orientation.
    turn(T,2,wc,[(-.078,.068),(-.064,.088),(-.045,.101),(.027,.101),(.047,.079)],'b',N)
    turn(T,2,wc,[(-.082,.083),(-.076,.091),(-.066,.091),(-.053,.087)],'g',N)
    turn(T,2,wc,[(-.086,.067),(-.083,.072),(-.078,.072)],'l',N)
    seal(T,(0,.480,.053),.053,.003)
    if LOD<2:
        for j in range(8):
            a=j*pi/4;x=.078*cos(a);y=.480+.078*sin(a)
            T.rod((x,y,.056),(x,y,.063),.005,'d',8)
    T.rod((0,.822,.141),(0,.831,.141),.022,'i',U)
    return [root,W,S.finish(root),child(T,W,wc)]


# RAIL LANTERN: frost glass is an emissive material only, no gameplay or light nodes.
lc=(0,.387,0)
def stern():
    root,P=empty('SHP-12',lc,'Lamp_Bail','provisional transom saddle')
    L=Build('SHP-12_Cage_LOD'+str(LOD));H=Build('SHP-12_Loop_LOD'+str(LOD))
    n=lvl(44,28,16);s=lvl(16,10,6)
    def bowl(pts,k,n=n):turn(L,1,(0,0,0),pts,k,n)
    def pin(x,z,y,r):
        L.rod((x,y,z),(x,y+.008,z),r,'g',8,r*.75)
    L.box((0,.009,0),(.215,.018,.079),'b',.003 if not LOD else 0)
    if LOD<2:
        for sign in [-1,1]:
            pin(sign*.091,0,.016,.009)
    bowl([(.015,.066),(.020,.103),(.031,.112),(.040,.104),(.069,.096),(.077,.107)],'g')
    bowl([(.030,.114),(.038,.114)],'b')
    bowl([(.075,.114),(.083,.114),(.092,.099),(.099,.073)],'b')
    if not LOD:
        bowl([(.069,.102),(.074,.105)],'g')
        for j in range(12):
            t=j*tau/12;x,z=sin(t),cos(t)
            L.rod((x*.099,.055,z*.099),(x*.107,.055,z*.107),.008,'b',10,.006)
    # Frosted shade, warm edge, ivory lens stripe. The caps are separate from the glazing.
    bowl([(.094,.066),(.113,.077),(.228,.077),(.271,.070)],'w')
    if LOD<2:
        for h in [.112,.227]:
            bowl([(h-.005,.0785),(h+.005,.0785)],'e')
        # Warm fluted optical core: unlit details carried by PBR glazing, no light objects.
        for i in range(lvl(7,5,3)):
            h=.124+(.093*i/(lvl(7,5,3)-1))
            bowl([(h-.005,.076),(h,.079),(h+.004,.077)],'f' if i in (2,3) else 'e',lvl(32,16,8))
        if LOD==0:
            for i in range(8):
                t=tau*i/8+pi/8
                x,z=sin(t),cos(t)
                L.rod((.078*x,.115,.078*z),(.078*x,.225,.078*z),.00145,'g',6)
    bowl([(.092,.083),(.104,.086),(.112,.079)],'g')
    bowl([(.234,.082),(.247,.084),(.261,.096)],'b')
    for i in range(4):
        a=pi/4+pi*i/2;x,z=.091*sin(a),.091*cos(a)
        turn(L,1,(x,0,z),[(.087,.010),(.113,.008),(.216,.008),(.263,.011)],'g',s)
        if LOD<2:
            for h in [.110,.225]:turn(L,1,(x,0,z),[(h,.013),(h+.009,.013)],'b',s)
    for sign in [-1,1]:
        # Forged guards on port and starboard sweep into the cap.
        path=[(.099,.080),(.123,.090),(.130,.105),(.131,.215),(.125,.233),(.110,.253)]
        if LOD==2:path=[(.096,.08),(.13,.103),(.13,.226),(.11,.252)]
        L.sweep([[(sign*xx,h,z) for xx,z in rect(x,0,.016,.021,.003 if not LOD else 0)] for x,h in path],'b',True)
        if LOD<2:
            turn(L,1,(sign*.1305,0,0),[(.115,.013),(.167,.012),(.203,.013)],'g',s)
    bowl([(.243,.109),(.254,.138),(.260,.15),(.269,.15),(.276,.135),(.300,.079)],'g')
    bowl([(.256,.144),(.260,.149)],'b')
    if LOD<2:bowl([(.272,.142),(.277,.135)],'b')
    bowl([(.296,.068),(.305,.069),(.337,.064),(.343,.074)],'b')
    if LOD!=2:
        for i in range(lvl(16,10,6)):
            a=tau*i/lvl(16,10,6);u=V((sin(a),0,cos(a)));v=V((cos(a),0,-sin(a)))
            L.sweep([[u*d+v*x+V((0,y,0)) for x,y in rect(0,.319,.013,.019,.004 if LOD==0 else 0)] for d in [.064,.0695]],'d',True)
    bowl([(.336,.075),(.341,.091),(.349,.091),(.366,.047),(.382,.033)],'g')
    bowl([(.371,.031),(.393,.031),(.396,.020)],'b')
    bowl([(.392,.039),(.399,.039),(.407,.026)],'g')
    if not LOD:
        for i in range(8):
            a=tau*i/8;pin(.085*sin(a),.085*cos(a),.291,.0065)
    # Handle opens about a transverse axle, with a gap between rotating and fixed faces.
    for sign in [-1,1]:
        L.rod((sign*.018,.387,0),(sign*.094,.387,0),.009,'g',s)
        L.rod((sign*.078,.387,0),(sign*.092,.387,0),.016,'b',s)
        L.rod((sign*.090,.387,0),(sign*.0966,.387,0),.0053,'g',s)
        H.rod((sign*.097,.387,0),(sign*.114,.387,0),.018,'g',s,.015)
        if not LOD:H.rod((sign*.111,.387,0),(sign*.118,.387,0),.008,'b',10)
    def loop(t,r):
        return [((.105+r*cos(a))*cos(t),.387+(.105+r*cos(a))*sin(t),r*sin(a)) for a in line(0,tau,s)[:-1]]
    H.sweep([loop(t,.008) for t in line(0,pi,lvl(32,20,10))],'g',True)
    if LOD!=2:
        for t in [.408,pi-.408]:
            H.sweep([loop(q,.011) for q in [t-.050,t+.050]],'b',True)
    return [root,P,L.finish(root),child(H,P,lc)]


def collisions(stem):
    root=node('UCX_'+stem+'_Attach');obs=[root]
    def obj():
        return Build('UCX_'+stem+'_'+str(len(obs)))
    if stem=='SHP-09':
        A=obj();A.box((0,.022,.173),(.90,.044,.25),'x');obs.append(A.finish(root,coll=True))
        A=obj();A.box((0,.265,.243),(.16,.445,.108),'x');obs.append(A.finish(root,coll=True))
        A=obj();A.rod((0,.48,.054),(0,.48,.204),.426,'x',20);obs.append(A.finish(root,coll=True))
    else:
        A=obj();A.rod((0,.0,0),(0,.302,0),.146,'x',12);obs.append(A.finish(root,coll=True))
        A=obj();A.rod((0,.301,0),(0,.498,0),.116,'x',12);obs.append(A.finish(root,coll=True))
    finish(obs,stem+'_Collision')
    hide(obs)
for LOD in [0,1,2]:
    for stem,f,axis,angle in [('SHP-09',helm,1,lambda t:-radians(70)*sin(t*tau)),('SHP-12',stern,0,lambda t:radians(55)*sin(t*pi)**2)]:
        parts=f();finish(parts,stem+'_LOD'+str(LOD))
        if not LOD:clip(parts[1],axis,angle,parts,stem)
        else:hide(parts)
for stem in ['SHP-09','SHP-12']:collisions(stem)
scene.frame_set(1)
for o in scene.objects:
    if o.parent==None and o.name=='SHP-12_Attach':o.location.x=.78
# Only the authoring board spaces both items; individual GLBs each start at zero.
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'source/SK-13.blend'),compress=True)
Path('qa/build.json').write_text(json.dumps(stats,indent=2))
print('TRIANGLES',[(k,v['triangles']) for k,v in stats.items()])

