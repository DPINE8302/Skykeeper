"""Bellwake • B5 • SK-04
Run: blender -b --factory-startup -t 1 --python-exit-code 1 -P build.py -- QUA-01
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
def timber(label,start,finish,w,h,bevel=.009,tone=1,shape=None,stations=None,wear=0,vertical=False):
    """Swept timbers: lengthwise strip, centre-matched crosscut caps and waxed end bevels."""
    A=V(start);B=V(finish);length=(B-A).length;F=(B-A).normalized()
    side=(V((0,0,1)) if abs(F.z)<.98 else V((0,-1,0))).cross(F).normalized()
    top=F.cross(side)
    r=rng(label)
    if shape is None:shape=profile(w,h,bevel if lod<2 else 0)
    if stations is None:
        if lod==0:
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
            face(ii,[(t0,b0),(t0,b1),(t1,b1),(t1,b0)],0,e)
    for m in [0,len(stations)-1]:
        si=stations[m][1]
        ixs=list(range(n)) if m!=0 else list(range(n-1,-1,-1))
        face([m*n+j for j in ixs],[(capx+shape[j][0]*(1-2*si/w),capy+shape[j][1]*(1-2*si/h)) for j in ixs],1,.84)
    mesh=bpy.data.meshes.new(label);mesh.from_pydata(verts,[],faces);mesh.update()
    if mesh.validate():raise ValueError('Invalid mesh: '+label)
    for a in mats:mesh.materials.append(a)
    for f,k in zip(mesh.polygons,idx):f.material_index=k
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
def deck():
    # 3 m pitch. Final bottom is 0.400; top of deck 0.700 (including proud pegs).
    for j,y in enumerate([-1.385,-.50,.50,1.385]):
        w=.228 if j in [0,3] else .174
        timber('Keel.%02d'%j,(-1.5,y,.51),(1.5,y,.51),w,.22,.011,[.76,.56,.53,.77][j])
    for end in (-1,1):
        for j,(a,b) in enumerate([(-1.27,-.587),(-.413,.413),(.587,1.27)]):
            timber(f'Noggin.{end}.{j}',(1.397*end,a,.51),(1.397*end,b,.51),.177,.22,.009,.73)
    sx=[-1.5,-1.24,-.988,-.752,-.464,-.219,.001,.256,.516,.759,.994,1.235,1.5]
    for j,(a,b) in enumerate(zip(sx,sx[1:])):
        x=.5*(a+b);w=b-a-.004
        r=rng('Deck'+str(j))
        height=.0792 if lod==0 else .0800
        stain=[.75,.94,.85,.89,.72,.93,.8,.87,.95,.7,.91,.77][j]
        c=.006+r.random()*.002
        st=[(0,.006),(.012,0)]
        if lod==0:
            for t in sorted([.15,.32,.70,1.1,1.5,1.85,2.22,2.53,2.87]):
                st.append((t,r.uniform(0,.0005)))
            st+=[(2.988,0),(3,.006)]
        else:st=None
        timber('Tread.%02d'%j,(x,-1.5,.62+height/2),(x,1.5,.62+height/2),w,height,c,stain,stations=st,wear=1)
        if lod==0:
            for v,y in enumerate([-1.384,-.502,.502,1.384]):
                for s in ([-1,1] if v in [0,3] else [(-1)**(v+j)]):
                    u=x+s*w*.225+r.uniform(-.005,.005)
                    dy=y+r.uniform(-.012,.012)
                    peg(f'Treenail.{j}.{v}.{s}',(u,dy,.605),(u,dy,.700),.014 if v in (1,2) else .019,r.uniform(.19,.48))
    if lod<2:
        for y in [-1.5,1.5]:
            for x in [-1.39,1.39]:
                peg(f'Drawbore.{x}.{y}',(x,y*.95,.515),(x,y,.515),.032,.43)
def deck_nodes():
    socket('JOIN_L',(-1.5,0,.70));socket('JOIN_R',(1.5,0,.70))
    socket('RUB',(0,-1.5,.53));socket('WALK',(0,0,.7))
    for s in (-1,1):socket(f'BEARING_{s}',(0,s*.75,.4))
    box('Tread',(0,0,.66),(3,3,.08))
    for i,y in enumerate([-1.385,-.50,.50,1.385]):box('Beam%02d'%i,(0,y,.51),(3,.23 if i in [0,3] else .174,.22))
    for end in (-1,1):
        for j,(a,b) in enumerate([(-1.27,-.587),(-.413,.413),(.587,1.27)]):
            box(f'Noggin{end}.{j}',(1.397*end,.5*(a+b),.51),(.177,b-a,.22))
def piles():
    # The cap runs ACROSS the deck stringers. All four bearing posts share one datum.
    for side in (-1,1):
        g=side*.465
        timber(f'Cap.{side}',(g,-.749,.29),(g,.749,.29),.262,.22,.016,.94)
        timber(f'Binder.{side}',(-.749,g,.076),(.749,g,.076),.25,.208,.014,.82,vertical=True)
        for sign in [-1,1]:
            y=sign*.465
            s=f'{side}.{sign}'
            st=[(0,.047),(.16,.013),(.74,.002),(1.15,.0),(1.62,.001),(2.2,.0035),(3.18,.0),(3.37,.001),(3.48,.0),(3.568,.004),(3.572,.007)] if lod==0 else [(0,.035),(.16,.004),(3.245,.001),(3.572,.0)] if lod==1 else None
            timber('Leg.'+s,(g,y,-3.6),(g,y,-.028),.251,.251,.037,.87,stations=st,vertical=True)
            # Headed drawbores stay visible at all tiers.
            peg('Cap.Pin.'+s,(g,sign*.65,.29),(g,sign*.75,.29),.034,.39)
            peg('Binder.Pin.'+s,(side*.685,y,.08),(side*.75,y,.08),.032,.31)
        # Horizontal rails between uprights as shear ties above and below the brace.
        for n,z in enumerate((-.264,-2.785)):
            if lod==2 and n==0:continue
            timber(f'TieE.{side}.{n}',(g,-.343,z),(g,.343,z),.17,.156,.013,.83,vertical=True)
            timber(f'TieN.{side}.{n}',(-.343,g,z),(.343,g,z),.17,.156,.013,.87,vertical=True)
        # Face-braced clockwise against racking; braces sit in shallow side housings.
        x1=side*.485;x2=-x1
        timber(f'Rake.N.{side}',(x1,side*.629,-2.86),(x2,side*.629,-.163),.096,.172,.012,.91,vertical=True)
        timber(f'Rake.E.{side}',(side*.629,x2,-2.86),(side*.629,x1,-.163),.096,.172,.012,.92,vertical=True)
        if lod<2:
            for j,z in enumerate((-.264,-2.785)):
                x=(-1 if j==0 else 1)*g
                width=.15 if lod==0 else .126
                # Oak keys and dark, hardwood pins compress the braces against the posts.
                for face in [0,1]:
                    def P(d,z):return (x,d*side,z) if face==0 else (d*side,-x,z)
                    keyname=f'Key.{side}.{j}.{face}'
                    timber(keyname,P(.691,z-.114),P(.691,z+.114),width if face==0 else .035,.035 if face==0 else width,.007,.655,vertical=True)
                    peg(keyname+'.Pin',P(.512,z),P(.728,z),.038,.36,N=8 if lod==0 else 6)
                    if lod==0:
                        # A shorter secondary key set into each knot.
                        peg(keyname+'.Pin2',P(.604,z-.064),P(.718,z-.064),.015,.68)
                        peg(keyname+'.Pin3',P(.604,z+.064),P(.718,z+.064),.015,.68)
def pile_nodes():
    # Physical boxes per beam; brace collision follows its own angle, no solid cages.
    for s in (-1,1):
        socket(f'CAP_{s}',(s*.465,0,.4))
        box('Cap'+str(s),(s*.465,0,.29),(.262,1.5,.22))
        box('Binder'+str(s),(0,s*.465,.076),(1.5,.25,.208))
        for j in (-1,1):
            x=s*.465;y=j*.465
            box(f'Leg{s}.{j}',(x,y,-1.814),(.251,.251,3.572))
            socket(f'FOOT_{s}_{j}',(x,y,-3.6))
        for n,z in enumerate((-.264,-2.785)):
            box(f'TieE.{s}.{n}',(s*.465,0,z),(.17,.686,.156))
            box(f'TieN.{s}.{n}',(0,s*.465,z),(.686,.17,.156))
        for k in [0,1]:
            x1=s*.485;x2=-x1
            a,b=(V((x1,s*.629,-2.86)),V((x2,s*.629,-.163))) if k==0 else (V((s*.629,x2,-2.86)),V((s*.629,x1,-.163)))
            box(f'Rake{s}.{k}',(a+b)*.5,(.172,.096,(b-a).length) if k==0 else (.096,.172,(b-a).length))
            # Align with the long axis, maintaining the brace's exterior thickness.
            bpy.context.object.rotation_euler=V((0,0,1)).rotation_difference((b-a).normalized()).to_euler()

def fender():
    # Replaceable broad D-faced sacrificial rails, flat rubbing tangent at h=.53.
    # No projecting bolt heads. Wear course responds to constant cutter contact.
    timber('Spine',(-1.50,-1.542,.575),(1.50,-1.542,.575),.084,.248,.006,.65)
    # Four capped countersunk locking saddles. The central cover marks the 1.4m boarding interval.
    stops=[-1.5,-1.313,-1.197,-.816,-.700,.700,.816,1.197,1.313,1.5]
    for i,(a,b) in enumerate(zip(stops,stops[1:])):
        lock=i in (1,3,5,7)
        c=.5*(a+b)
        if lod==0:
            # From lower bevel round the broad back, up to walk level, down the contact arc.
            shape=[(-.047,-.125),(.072,-.125),(.083,-.114),(.083,.112),(.070,.125),(-.034,.125),(-.055,.120),(-.071,.108),(-.079,.093),(-.083,.063),(-.083,-.062),(-.080,-.082),(-.068,-.108)]
        elif lod==1:
            shape=[(-.047,-.125),(.083,-.125),(.083,.125),(-.043,.125),(-.077,.103),(-.083,.063),(-.083,-.06),(-.074,-.095)]
        else:
            shape=[(-.055,-.125),(.083,-.125),(.083,.125),(-.052,.125),(-.083,.083),(-.083,-.068)]
        t=.27 if lock else [.77,.5,.84,.5,.91,.5,.76,.5,.82][i]
        # Slight recession prevents top keys and pins coplanar flicker.
        y=-1.667
        if lock:
            shape=[(x+(.003 if x<=-.063 else 0),z*.987) for x,z in shape]
        edge=.005 if lock else .007
        timber(('Saddle.' if lock else 'Wear.')+str(i),(a+.0007,y,.575),(b-.0007,y,.575),.166,.25,edge,t,shape)
        if lock and lod<2:
            # Oak locking pin cap sunk in the wear band. Head ends 1 mm behind rubbing face.
            peg(f'Head.{i}',(c,-1.555,.572),(c,-1.749,.572),.036,.87,10 if lod==0 else 6)
            peg(f'Key.{i}',(c,-1.654,.62),(c,-1.654,.6998),.024,.92)
            if lod==0:
                for dz in [-.069,.069]:
                    peg(f'Retainer.{i}.{dz}',(c,-1.612,.572+dz),(c,-1.748,.572+dz),.012,.7)
                # Tenon plug at the back block; leave the entire walk line clear.
                peg(f'Dowel.{i}',(c,-1.542,.602),(c,-1.542,.6994),.022,.3)
def rail_nodes():
    socket('RUB',(0,-1.50,.53));socket('CONTACT',(0,-1.75,.53))
    for d in (-1,1):socket(f'GATE{d}',(.70*d,-1.75,.7))
    box('Rail',(0,-1.625,.575),(3,.25,.25))

makers={'QUA-01':(deck,deck_nodes),'QUA-02':(piles,pile_nodes),'QUA-03':(fender,rail_nodes)}
collision=newparent('COLLISION_'+KEY,root)
tiers=[]
for lod in range(3):
    piece=newparent(KEY+'_LOD'+str(lod),root)
    tiers.append(piece)
    makers[KEY][0]()
    if not lod:makers[KEY][1]()
    tris=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in piece.children)
    print('COUNT',KEY,lod,tris)
    assert tris<=[12000,5000,1000][lod],tris
for t in tiers[1:]:
    for o in t.children:o.hide_set(True);o.hide_render=True
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'source'/f'{KEY}.blend'),compress=True)
# Single editable mesh per LOD in export, original .blend retains named individual planks and fittings.
for i,t in enumerate(tiers):
    bpy.ops.object.select_all(action='DESELECT')
    children=list(t.children)
    for o in children:o.hide_set(False);o.hide_render=False;o.select_set(True)
    bpy.context.view_layer.objects.active=children[0]
    bpy.ops.object.join()
    o=bpy.context.object
    mod=o.modifiers.new('Triangulate exports','TRIANGULATE')
    bpy.ops.object.modifier_apply(modifier=mod.name)
    o.name=KEY+f'_Surface{i}';o.data.name=o.name;o['level']=i
    bpy.ops.object.select_all(action='DESELECT')
# Four sibling GLBs avoid overlapping LODs or visible collider boxes in a generic reader.
def emit(suffix,children):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in [root,*children]:
        obj.select_set(True)
        for q in obj.children if obj!=root else []:
            q.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'models'/f'{KEY}{suffix}.glb'),export_format='GLB',use_selection=True,
    export_image_format='AUTO',export_texcoords=True,export_normals=True,export_tangents=True,
    export_vertex_color='ACTIVE',export_animations=False,export_extras=True,export_yup=True,
    export_copyright='Skykeeper Refresh | Original design | Kai · SK-04')

emit('',[tiers[0],*[e for e in root.children if e.name.startswith('SOCKET_')]])
emit('_LOD1',[tiers[1]])
emit('_LOD2',[tiers[2]])
emit('_Collision',[collision])
