"""Bellwake • B5 • SK-46
Run: blender -b --factory-startup -t 1 --python-exit-code 1 -P build.py -- QUA-05
Author XYZ_Zup, GLB(X, Z, -Y), units metres, +Z to lake. Root always at datum Y=0.
"""
import bpy, bmesh, sys, random, math, json
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,tau,hypot
from hashlib import sha1
ROOT=Path(__file__).resolve().parent.parent
KEY=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
def asset_mat(part):
    m=bpy.data.materials.new("MAT-05."+part)
    m.use_nodes=True;m.use_backface_culling=True
    n=m.node_tree.nodes;link=m.node_tree.links.new
    b=n.get('Principled BSDF')
    b.inputs['Roughness'].default_value=.72
    b.inputs['Metallic'].default_value=0
    def tex(mtyp,loc):
        t=n.new('ShaderNodeTexImage');t.location=loc
        t.image=bpy.data.images.load(str(ROOT/'maps'/f'MAT-05_{part}_{mtyp}.png'))
        if mtyp=='normal':t.image.colorspace_settings.name='Non-Color'
        t.image.pack()
        return t
    t=tex('color',(-950,410));c=n.new('ShaderNodeVertexColor');c.location=(-900,80);c.layer_name='Wear'
    mix=n.new('ShaderNodeMixRGB');mix.location=(-420,410);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
    link(t.outputs['Color'],mix.inputs[1]);link(c.outputs['Color'],mix.inputs[2]);link(mix.outputs[0],b.inputs['Base Color'])
    nr=tex('normal',(-950,-200));nm=n.new('ShaderNodeNormalMap');nm.location=(-360,-160);nm.inputs['Strength'].default_value=.69
    link(nr.outputs['Color'],nm.inputs['Color']);link(nm.outputs[0],b.inputs['Normal'])
    m['catalogue']='MAT-05';m['smoothness']=.28;m['swatch']='#925633'
    return m
mats=[asset_mat(k) for k in ['Long','End']]
def newparent(name,p=None):
    o=bpy.data.objects.new(name,None);scene.collection.objects.link(o)
    o.empty_display_type='PLAIN_AXES';o.empty_display_size=.08;o.parent=p
    return o
root=newparent(KEY);root['units']='m';root['YUP_lake_m']=364.;root['interface']='B5';root['catalogue_site']='B1'
def socket(name,pt):
    o=newparent('SOCKET_'+name,root);o.location=pt;o['type']='attachment'
def box(name,mid,dim):
    bpy.ops.mesh.primitive_cube_add(size=1,location=mid)
    o=bpy.context.object;o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.name='UCX_'+KEY+'_'+name;o.data.name=o.name;o.display_type='WIRE';o.hide_render=True;o.parent=collision
    o['purpose']='BoxCollider only; disable its renderer'
def rng(label):return random.Random(int(sha1(label.encode()).hexdigest()[:9],16))
def profile(w,h,b):
    x,y=w*.5,h*.5
    if not b:return [(-x,-y),(x,-y),(x,y),(-x,y)]
    return [(-x+b,-y),(x-b,-y),(x,-y+b),(x,y-b),(x-b,y),(-x+b,y),(-x,y-b),(-x,-y+b)]
def timber(label,start,finish,w,h,bevel=.009,tone=1,shape=None,stations=None,wear=0,vertical=False,kind="wood"):
    """Swept timbers: lengthwise strip, centre-matched crosscut caps and waxed end bevels."""
    A=V(start);B=V(finish);length=(B-A).length;F=(B-A).normalized()
    side=(V((0,0,1)) if abs(F.z)<.98 else V((0,-1,0))).cross(F).normalized()
    top=F.cross(side)
    r=rng(label)
    if shape is None:shape=profile(w,h,bevel if lod<2 else 0)
    if stations is None:
        if lod==0 and bevel>0:
            c=min(bevel,length*.08)
            stations=[(0,c), (c,0),(length-c,0),(length,c)] if c>0 else [(0,0),(length,0)]
        else:stations=[(0,0),(length,0)]
    n=len(shape); verts=[];uv=[];faces=[];idx=[]; tint=[]
    u0,v0=r.random(),r.random()
    capx=.5+r.uniform(-.07,.07);capy=.5+r.uniform(-.07,.07)
    run=[0]
    for j,(x,y) in enumerate(shape):
        a,b=shape[(j+1)%n];run.append(run[-1]+hypot(x-a,y-b))
    for k,(t,inset) in enumerate(stations):
        for j,(x,y) in enumerate(shape):
            xf,yf=x*(1-2*inset/w),y*(1-2*inset/h)
            p=A+F*t+side*xf+top*yf
            verts.append(tuple(p))
    def face(ii,coords,material,bright,shade=False):
        faces.append(ii);uv.extend(coords);idx.append(material)
        for ix in ii:
            h0=verts[ix][2]
            v=tone*bright
            # Baked splash zone; subtle bleaching on the footpath.
            damp=min(1,max(0,(.17-h0)/.26)) if vertical else 0.
            abrasion=wear*(.6+.4*math.cos(1.8*verts[ix][1]))*max(0,min(1,(h0-.63)/.06))
            patina=1+abrasion*.07
            a=v*(1-.57*damp)*patina
            tint.append(tuple(min(1,x) for x in (a*(1-.18*damp),a*(1+.1*damp+.19*abrasion),a*(1+.33*damp+.36*abrasion),1.)))
    for k in range(len(stations)-1):
        for j in range(n):
            j2=(j+1)%n
            ii=[k*n+j,k*n+j2,(k+1)*n+j2,(k+1)*n+j]
            x0=stations[k][0];x1=stations[k+1][0]
            t0=u0+x0*.5; t1=u0+x1*.5
            b0=v0+.5*run[j];b1=v0+.5*run[j+1]
            edge=(n==8 and j%2!=0 and bevel>0)
            e=1 if not edge else 1.19
            if (stations[k][1]!=stations[k+1][1]):e=1.22
            if max(verts[i][2] for i in ii)<.40 and not vertical:e*=.86
            if label=='Mooring stave':
                # Follow the decreasing radius on both strip edges. The gland remains centred.
                swing=run[-1]*.5
                l1=(1-2*stations[k][1]/w)*.5;l2=(1-2*stations[k+1][1]/w)*.5
                face(ii,[(t0,v0+(run[j]-swing)*l1),(t0,v0+(run[j+1]-swing)*l1),
                         (t1,v0+(run[j+1]-swing)*l2),(t1,v0+(run[j]-swing)*l2)],0,e)
            else:face(ii,[(t0,b0),(t0,b1),(t1,b1),(t1,b0)],0,e)
    for m in [0,len(stations)-1]:
        si=stations[m][1]
        ixs=list(range(n)) if m!=0 else list(range(n-1,-1,-1))
        face([m*n+j for j in ixs],[(capx+shape[j][0]*(1-2*si/w),capy+shape[j][1]*(1-2*si/h)) for j in ixs],1,.84)
    mesh=bpy.data.meshes.new(label);mesh.from_pydata(verts,[],faces);mesh.update()
    if mesh.validate():raise ValueError('Invalid mesh: '+label)
    for a in mats:mesh.materials.append(a)
    for f,k in zip(mesh.polygons,idx):f.material_index=k if kind=="wood" else {"bronze":2,"hemp":3,"patina":4}[kind]
    layer=mesh.uv_layers.new(name='Trim512')
    for lp,coord in zip(layer.data,uv):lp.uv=coord
    layer=mesh.color_attributes.new(name='Wear',type='FLOAT_COLOR',domain='CORNER')
    for lp,c in zip(layer.data,tint):lp.color=c
    bm=bmesh.new();bm.from_mesh(mesh)
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,label
    bm.free()
    obj=bpy.data.objects.new(label,mesh);scene.collection.objects.link(obj);obj.parent=piece
    return obj
def peg(name,a,b,r,tone=.39,N=8):
    shape=[(r*cos(tau*i/N),r*sin(tau*i/N)) for i in range(N)]
    return timber(name,a,b,r*2,r*2,r*.18,tone,shape)
def solid(label,rgb,rough,metal):
    m=bpy.data.materials.new(label);m.use_nodes=True;m.use_backface_culling=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    return m
mats.extend([solid('MAT-04.Honey bronze',(.70,.382,.104),.37,.78),
             solid('Cordage.Raw flax',(.627,.412,.200),.83,0),
             solid('Metal.Weathered collar',(.055,.118,.125),.49,.609)])
crane=KEY=='QUA-05';assert KEY in ['QUA-05','QUA-10']
def coord(q):return V((q[0],-q[2],q[1]))
def beam(n,a,b,w,h=None,t=.87,edge=.018,kind='wood',ring=None,stations=None):
    if h is None:h=w
    edge=min(edge,w*.18,h*.18)
    if lod>0 and ring is None:edge=0.
    shape=profile(w,h,edge)if ring is None else [(w*.50*cos(tau*i/ring),h*.50*sin(tau*i/ring)) for i in range(ring)]
    return timber(n,coord(a),coord(b),w,h,edge,t,shape=shape,stations=stations,kind=kind)
def bar(k,a,b,r,t=.921,kind='bronze',sides=None,bevel=0.):
    return beam(k,a,b,2*r,2*r,t,bevel,kind,sides or [12,8,6][lod])
def hoop(name,start,axis,outer,inner,depth,kind='bronze',count=None):
    # Four loops, annular section with a genuinely open hub.
    C=V(start);U=V((0,1,0)) if axis=='X' else V((1,0,0));W=V((0,0,1)) if axis!='Z' else V((0,1,0))
    A=U.cross(W);n=count or [20,12,8][lod]
    points=[]
    for along,r in [(-depth*.5,outer),(depth*.5,outer),(depth*.5,inner),(-depth*.5,inner)]:
        for j in range(n):
            d=j*tau/n
            points.append(coord(C+A*along+(U*cos(d)+W*sin(d))*r))
    polys=[]
    for k in range(4):
        for j in range(n):
            h=(k+1)%4;q=(j+1)%n
            polys.append([k*n+j,k*n+q,h*n+q,h*n+j])
    return bespoke(name,points,polys,kind)
def bespoke(n,points,faces,kind):
    mesh=bpy.data.meshes.new(n);mesh.from_pydata(points,[],faces);mesh.update()
    assert not mesh.validate()
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1e-9,n
    bm.to_mesh(mesh);bm.free();mesh.update()
    for a in mats:mesh.materials.append(a)
    uv=mesh.uv_layers.new(name='Trim512');tint=mesh.color_attributes.new(name='Wear',type='FLOAT_COLOR',domain='CORNER')
    uv=mesh.uv_layers.active
    for f in mesh.polygons:
        f.material_index={'bronze':2,'hemp':3,'patina':4}[kind]
        a,b=map(lambda t:mesh.vertices[t].co,f.vertices[:2]);u=(b-a).normalized();v=f.normal.cross(u)
        for idx in f.loop_indices:
            p=mesh.vertices[mesh.loops[idx].vertex_index].co-a
            uv.data[idx].uv=(p.dot(u)*.5,p.dot(v)*.5);tint.data[idx].color=(.924,.924,.924,1)
    o=bpy.data.objects.new(n,mesh);scene.collection.objects.link(o);o.parent=piece
    return o
def rope(name,vertices,r=.025,kind='hemp',sides=6):
    # Parallel-transport section makes a single editable piece, including bent returns.
    vs=[V(v)for v in vertices];points=[];faces=[]
    tangents=[(b-a).normalized()for a,b in zip(vs,vs[1:])]
    prev=V((1,0,0)) if abs(tangents[0].x)<.87 else V((0,0,1))
    for k,c in enumerate(vs):
        u=(tangents[min(k,len(tangents)-1)]+tangents[max(k-1,0)]).normalized()
        i=(prev-u*prev.dot(u)).normalized();j=u.cross(i);prev=i
        for step in range(sides):
            q=tau*step/sides;points.append(coord(c+(i*cos(q)+j*sin(q))*r))
            if k:
                a=(k-1)*sides+step;b=(k-1)*sides+(step+1)%sides
                faces.append([a,b,b+sides]);faces.append([a,b+sides,a+sides])
    faces.extend([list(range(sides)),list(range(len(points)-sides,len(points)))])
    return bespoke(name,points,faces,kind)
def sock(label,pos,parent=None):
    o=newparent('SOCKET_'+label,parent or root);o.location=coord(pos);return o
def legframe():
    # End-grain cross sleepers align to the quay X axis.
    for s in (-1,1):
        z=s*1.18
        beam('Transverse oak bearer',(-2.5,.88,z),(2.5,.88,z),.44,.36,.632,.029)
        beam('Gate tie',(-1.25,3.52,s*.637),(1.25,3.52,s*.637),.39,.314,.855,.022)
        for t in (-1,1):
            x=2.025*t
            beam('Trestle upright',(x,.96,z),(t*.781,3.618,s*.636),.322,.399,.861,.028)
            if lod<2:
                beam('Boot strap',(x,.897,z),(x,1.222,z),.437,.436,.83,.028,'patina')
                beam('Heel chock',(x-.31,1.079,z),(x+.31,1.079,z),.434,.084,.952,.009,'bronze')
                beam('Upper keeper',(.782*t,3.296,.637*s),(.782*t,3.62,.637*s),.43,.408,.78,.023,'patina')
                beam('Through key',(t*.682,3.62,s*.636),(t*1.039,3.62,s*.636),.438,.114,.812,.012,'bronze')
                if not lod:
                    bar('Stay pin',(x,.97,z-.212),(x,.97,z+.212),.065,.95,'bronze',10,.009)
                    bar('Scarf pin',(t*.82,3.511,s*.60),(t*.82,3.511,s*.879),.084,.845)
                    for i in [-1,1]:
                        bar('Plug',(x+i*.259,.927,z),(x+i*.259,1.139,z),.028,.84,'patina',8)
        # Grounded X-frame, offset one brace in depth to keep crossing joints legible.
        for i in (-1,1):
            if lod==2 and i<0:continue
            beam('Gate diagonal',(1.782*i,1.03,z-i*.084),(-.737*i,3.452,s*.644-i*.078),.159,.177,.688+.108*i,.012)
    for s in [-1,1]:
        beam('Rafter heel return',(s*2.018,.946,-1.22),(s*2.018,.946,1.22),.292,.212,.784,.021)
        beam('Turntable crib',(s*.763,3.704,-.997),(s*.763,3.704,.997),.34,.261,.735,.016)
        if lod<2:
            for t in [-1,1]:beam('Wing brace',(s*1.94,1.111,t*1.14),(s*.89,3.485,-t*.627),.167,.181,.698,.014)
    bar('Fixed timber crown',(0,3.777,0),(0,3.987,0),1.039,.643,'wood',[24,12,8][lod])
    bar('Bearing face',(0,3.917,0),(0,4.017,0),1.057,.84,'patina',[24,12,8][lod])
    if not lod:
        for i in range(12):
            d=tau*i/12
            bar('Crown bolt',(.99*sin(d),3.845,.99*cos(d)),(1.063*sin(d),3.845,1.063*cos(d)),.037,.802,'bronze',8)
def deckhouse():
    bar('Sliding cap',(0,4.013,0),(0,4.114,0),1.017,.914,'bronze',[24,12,8][lod])
    bar('Rotating head',(0,4.098,0),(0,4.303,0),.954,.868,'wood',[24,12,8][lod])
    for s in (-1,1):
        x=s*.507
        beam('Winch bed',(x,4.311,-1.19),(x,4.311,1.11),.239,.285,.83,.018)
        beam('Rear tower',(x,4.352,-.943),(x,5.482,-.815),.251,.273,.869,.018)
        beam('Windlass cheek',(x,4.36,-.155),(x,5.411,-.828),.187,.205,.651,.016)
        beam('Boom',(x,5.32,-.82),(s*.207,7.354,2.338),.218,.298,.913,.018)
        beam('Lower strut',(x,4.363,.685),(s*.215,7.296,2.264),.222,.213,.803,.021)
        if lod<2:
            beam('Jib tie',(x,4.412,-.227),(s*.292,6.476,1.063),.145,.150,.804,.012)
            beam('Knee splice',(s*.429,5.895,.038),(s*.363,5.257,1.173),.125,.124,.684,.010)
            beam('Sheave cheek',(s*.212,7.048,2.13),(s*.212,7.407,2.356),.157,.298,.87,.015,'patina')
            beam('Bed shoe',(x,4.282,-1.113),(x,4.282,-.824),.28,.349,.801,.017,'patina')
            if not lod:
                for i,(y,z,r) in enumerate([(4.313,-1.,.071),(4.33,.671,.069),(5.412,-.828,.13)]):
                    bar('Brass nut',(s*.564,y,z),(s*.695,y,z),r,.846,'bronze',10,.01)
                for t in range(4):
                    v=.218+.205*t
                    x0=.507-.3*v
                    bar('Jib trenail',(s*x0,5.32+2.034*v,-.82+3.158*v),(s*(x0+.129),5.32+2.034*v,-.82+3.158*v),.034,.673,'patina',8)
    beam('Heel girt',(-.67,4.35,.71),(.67,4.35,.71),.215,.272,.67,.016)
    beam('Shoulder girt',(-.622,5.378,-.722),(.622,5.378,-.722),.186,.194,.86,.019)
    if lod<2:
        beam('Jib girt',(-.352,6.87,1.587),(.352,6.87,1.587),.156,.171,.765,.012)
    # Head centre Y7.36 / Z2.26: 340 mm cheek rims set both the 7.7 cap and the 2.6 reach.
    bar('Jib axle',(-.376,7.36,2.26),(.376,7.36,2.26),.087,.914,'bronze',12)
    bar('Jib roller',(-.116,7.36,2.26),(.116,7.36,2.26),.268,.63,'wood',[20,10,8][lod])
    for s in (-1,1):
        bar('Crown flange',(.070*s,7.36,2.26),(.131*s,7.36,2.26),.34,.888,'bronze',[20,12,8][lod])
        if not lod:
            hoop('Boss ring',(.325*s,7.36,2.26),'X',.128,.070,.047,'bronze',12)
            bar('Jib lock',(.357*s,7.36,2.26),(.392*s,7.36,2.26),.059,.774,'patina',8)
    # Fixed drum on the rear shoulders, a real helical wrap and open handwheel.
    c=5.376;d=-.817
    bar('Windlass',(-.574,c,d),(.574,c,d),.276,.583,'wood',[20,12,6][lod])
    for s in (-1,1):
        bar('Winch flange',(.306*s,c,d),(.385*s,c,d),.412,.716,'bronze',[20,12,8][lod])
    if lod<2:
        bar('Handwheel axle',(.356,c,d),(.882,c,d),.092,.89,'patina',12)
        hoop('Hand rim',(.806,c,d),'X',.501,.438,.089,'bronze',20 if not lod else 12)
        for j in range(4 if not lod else 3):
            k=math.pi*j/(4 if not lod else 3)
            a=.469*cos(k);b=.469*sin(k)
            beam('Wheel spoke',(.806,c-a,d-b),(.806,c+a,d+b),.059,.055,.856,0,'wood')
        bar('Winding handle',(.789,c+.458,d),(1.086,c+.458,d),.044,.834,'patina')
    if not lod:
        turns=9;steps=turns*10
        helix=[(-.272+.548*j/steps,c+.305*cos(tau*j/10),d+.305*sin(tau*j/10))for j in range(steps+1)]
        rope('Laid flax',helix,.032,'hemp',5)
    else:bar('Laid flax sleeve',(-.326,c,d),(.326,c,d),.331,.936,'hemp',10)
    # The fixed-length fall travels with the rigid slew. Its lower eye carries a separate parcel in the test only.
    path=[(0,c+.276,d-.022),(0,7.598,2.090)]
    for k in range(1,8 if not lod else 4):
        a=-.536+2.107*k/(7 if not lod else 3)
        path.append((0,7.36+.290*cos(a),2.26+.290*sin(a)))
    path.append((0,4.643,2.550))
    if lod<2:rope('Standing fall',path,.030,'hemp',8 if not lod else 5)
    else:
        bar('Jib line',path[0],(0,7.617,2.296),.03,.94,'hemp',4)
        bar('Drop',(0,7.46,2.55),path[-1],.03,.94,'hemp',4)
    # Sleeve and swivel stay inside the 2.60 m rest extent.
    bar('Fall socket',(0,4.53,2.55),(0,4.75,2.55),.049,.94,'bronze',8)
    beam('Bight neck',(0,4.62,2.548),(0,4.503,2.431),.083,.086,.90,0,'bronze')
    for s in [-1,1]:
        beam('Tackle cheek',(s*.081,4.225,2.406),(s*.081,4.538,2.431),.073,.144,.82,.012,'wood')
    bar('Top tackle cross-pin',(-.133,4.505,2.43),(.133,4.505,2.43),.048,.984,'bronze',8)
    bar('Tackle drum',(-.091,4.361,2.406),(.091,4.361,2.406),.120,.843,'patina',12)
    bar('Swivel shaft',(-.157,4.361,2.406),(.157,4.361,2.406),.05,.94,'bronze',8)
    bar('Lower ferrule',(0,4.102,2.406),(0,4.307,2.406),.064,.926,'bronze',8)
    hoop('Cargo eye',(0,3.983,2.406),'Z',.172,.115,.084,'bronze',16 if not lod else 8)
def mast():
    # Splayed timber knees bearing on a square bed and an octagonal tapered spar.
    beam('Oak heel',(-.50,.820,0),(.50,.820,0),1.0,.24,.729,.031)
    beam('Anchor slab',(-.477,.943,0),(.477,.943,0),.959,.094,.872,.012,'patina')
    n=12 if not lod else 8
    shaft=beam('Mooring stave',(0,.956,0),(0,8.195,0),.493,.493,.858,0,'wood',n,[(0,0),(1.6,.012),(5.76,.077),(7.239,.091)])
    for k in range(4):
        x=cos(k*tau/4);z=sin(k*tau/4)
        beam('Knee',(.392*x,.958,.392*z),(.156*x,2.118,.156*z),.172,.152,.74+.05*k,.012)
        if lod<2:
            bar('Knee pin',(.214*x,1.426,.214*z),(.424*x,1.426,.424*z),.034,.92,'bronze',8,.004)
    for i,(y,h,r) in enumerate([(1.023,.091,.333),(1.968,.116,.288),(2.302,.064,.267),(2.78,.129,.252),(5.63,.128,.215),(7.604,.126,.202),(8.046,.17,.228)]):
        if lod==2 and i not in (1,3,6):continue
        bar('Tinned collar',(0,y,0),(0,y+h,0),r,.865,'patina'if i%2 else 'bronze',[16,8,6][lod])
        if not lod:
            for yn in [y+.008,y+h-.008]:
                bar('Seam bead',(0,yn-.012,0),(0,yn+.012,0),r+.008,.732,'bronze',16)
    # Main breast pin at a 1.59 m hand level. Two bounded horns, projecting between the knees.
    beam('Cross-bitt',(-.473,2.291,0),(.473,2.291,0),.162,.174,.863,.018)
    for s in [-1,1]:
        beam('Horn',(s*.392,2.216,0),(s*.437,2.436,0),.139,.104,.815,.014,'bronze')
        if lod<2:
            bar('Shoe bolt',(s*.36,.90,.34),(s*.36,1.014,.34),.054,.831,'bronze',8)
            bar('Shoe bolt',(s*.36,.90,-.34),(s*.36,1.014,-.34),.054,.831,'bronze',8)
            bar('Cheek pin',(s*.328,2.291,-.093),(s*.328,2.291,.093),.033,.712,'patina',10)
    # Guide from lower collar to a bound high line, offset to the water face.
    bar('Guide bracket',(0,2.822,.13),(0,2.822,.374),.049,.783,'bronze',8)
    bar('Throat bracket',(0,7.669,.124),(0,7.669,.369),.049,.729,'bronze',8)
    bar('Messenger',(0,2.831,.345),(0,7.674,.345),.022,.84,'hemp',8 if not lod else 4)
    if lod<2:
        hoop('Pendant eye',(0,7.33,.345),'Z',.119,.077,.073,'bronze',16 if not lod else 8)
        for h in [2.892,3.073,6.33,7.517]:
            bar('Whipping',(0,h,.345),(0,h+.072,.345),.040,.933,'hemp',9)
        beam('Daymark strip',(0,7.70,-.166),(0,8.08,-.166),.127,.045,.89,.005,'patina')
    if not lod:
        line=[(.239*cos(tau*i/12),2.428+.0535*i/12,.239*sin(tau*i/12))for i in range(6*12+1)]
        rope('Service winding',line,.027,'hemp',6)
        for y in [2.136,4.043,5.13,6.751]:
            r= .206 if y<4.2 else .167
            bar('Scarf head',(-r-.06,y,0),(r+.06,y,0),.037,.871,'bronze',9,.004)
    # Bellwake brass crown with a sky opening aligned to the rail.
    bar('Head plate',(0,8.130,0),(0,8.255,0),.197,.826,'bronze',12)
    hoop('High mooring eye',(0,8.451,0),'Z',.249,.168,.144,'bronze',24 if not lod else 12)
    if not lod:
        hoop('High liner',(0,8.451,0),'Z',.188,.149,.151,'patina',24)
# Visual geometry is grouped into authoritative rigid parts. Slew origin: vertical Y axis through datum.
collision=newparent('COLLISION_'+KEY,root)
def guard(name,mid,dim):
    box(name,coord(mid),(dim[0],dim[2],dim[1]))
if crane:
    guard('Trestle',(0,2.292,0),(5.,3.184,2.80))
    guard('Cap',(0,4.092,0),(2.34,.416,2.34))
    sock('DECK',(0,.70,0));sock('BEARING',(0,4.015,0))
    for s in (-1,1):
        for t in (-1,1):sock('HEEL_'+('E' if s>0 else 'W')+('S'if t>0 else 'N'),(2.025*s,.7,t*1.18))
else:
    guard('Seat',(0,1.645,0),(1.,1.89,1.))
    guard('Stave',(0,5.645,0),(.57,6.11,.80))
    sock('DECK',(0,.70,0));sock('EYE',(0,8.451,0));sock('BITT',(0,2.291,.107))
tiers=[]
for lod in range(3):
    parent=newparent(KEY+'_LOD'+str(lod),root);tiers.append(parent)
    piece=newparent('Support_'+str(lod),parent)
    if crane:
        legframe()
        piece=newparent('Slew_'+str(lod),parent);deckhouse()
    else:mast()
    ntri=sum(len(f.vertices)-2 for o in parent.children_recursive if o.type=='MESH' for f in o.data.polygons)
    print('COUNT',KEY,lod,len(parent.children_recursive),ntri,flush=True)
    if crane:
        sock('LOAD_'+str(lod),(0,3.983,2.406),piece)
        sock('SHEAVE_'+str(lod),(0,7.36,2.26),piece)
        for frm,angle in [(1,0),(49,-26),(97,0),(145,26),(193,0)]:
            piece.rotation_euler.z=math.radians(angle)
            piece.keyframe_insert('rotation_euler',index=2,frame=frm)
        for curve in piece.animation_data.action.fcurves:
            for k in curve.keyframe_points:k.interpolation='LINEAR'
scene.frame_start=1;scene.frame_end=193;scene.render.fps=24;scene.frame_set(1)
for t in tiers[1:]:
    for obj in t.children_recursive:
        obj.hide_set(True);obj.hide_render=True
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'source'/f'{KEY}.blend'),compress=True)
def emit(suffix,children):
    scene.frame_set(1);bpy.ops.object.select_all(action='DESELECT')
    for o in [root]+children:o.hide_set(False);o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'models'/(KEY+suffix+'.glb')),export_format='GLB',use_selection=True,
        export_texcoords=True,export_normals=True,export_tangents=True,export_image_format='AUTO',export_vertex_color='ACTIVE',export_extras=True,
        export_yup=True,export_animations=crane and suffix!='_Collision',export_animation_mode='SCENE',export_anim_scene_split_object=False,export_force_sampling=True,export_frame_range=True,
        export_copyright='Skykeeper Refresh | Kai | SK-46')
for i,t in enumerate(tiers):
    for group in t.children:
        bpy.ops.object.select_all(action='DESELECT')
        members=[o for o in group.children if o.type=='MESH']
        for o in members:o.hide_set(False);o.hide_render=False;o.select_set(True)
        bpy.context.view_layer.objects.active=members[0];bpy.ops.object.join()
        o=bpy.context.object;o.name=group.name+'_mesh'
        mod=o.modifiers.new('TRIANGULATE','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=mod.name)
    emit(''if i==0 else '_LOD'+str(i),[t]+list(t.children_recursive)+[o for o in root.children if o.name.startswith('SOCKET_')])
emit('_Collision',[collision]+list(collision.children_recursive))
