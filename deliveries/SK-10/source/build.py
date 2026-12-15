"""Bellwake • B5 • SK-10
Run: blender -b --factory-startup -t 1 --python-exit-code 1 -P build.py -- QUA-04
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
# Prototype sits at the water under the low endpoint. Blender Y increases
# shoreward (= glTF -Z). Grade is built into the timbers, not the root.
slope=.05
def ramp():
    # Every bearing face is parallel to the deck. Outer side members have a
    # proud walking-edge lip. Their scarf plates visibly bridge the cheek joints.
    for s in (-1,1):
        label=('Left' if s<0 else 'Right')+'.'
        sx=.92*s
        for k,(v,t) in enumerate([(0,.61),(2,.57)]):
            timber(label+'Cheek.'+str(k),(sx,v+(.001 if k else 0),.626),(sx,v+2-(0 if k else .001),.626),.14,.172,.012,t,stations=[(0,0),(1.999,0)])
        # Right and left stop rails: tapered spaces left open to let water out.
        for j,(a,b) in enumerate([(0,.235),(.258,1.822),(1.845,2.155),(2.178,3.742),(3.765,4)]):
            tone=[.38,.85,.43,.78,.34][j]
            timber(label+'Toe.'+str(j),(sx,a,.726),(sx,b,.726),.14,.028,.005,tone,stations=[(0,0),(b-a,0)])
            if j%2==0 and lod<2:
                for dir in [-1,1]:
                    y=.5*(a+b)+dir*.061
                    peg(f'{label}Lock.{j}.{dir}',(s*.92,y,.668),(s*.92,y,.7395),.022,.81,8)
        for j,y in enumerate([.120,2,3.88]):
            timber(label+'Strake.'+str(j),(s*.994,y-.109,.627),(s*.994,y+.109,.627),.012,.119,.003,.31)
            if lod==0:
                for a in (-1,1):
                    peg(f'{label}Drawbore.{j}.{a}',(s*.91,y+a*.061,.627),(s*.9998,y+a*.061,.627),.022,.83)
    # Single-piece runners plus two central bearers. Cross-blocks
    # carry footfall to both cheeks, all four runners and both end sills.
    runners=[-.727,-.244,.244,.727]
    for i,x in enumerate(runners):
        timber('Runner.'+str(i),(x,.126,.589),(x,3.874,.589),.128,.098,.008,.61)
    for j,y in enumerate([.063,3.937]):
        timber('Bearing.'+str(j),(-.85,y,.589),(.85,y,.589),.126,.098,.009,.75)
        if lod<2:
            for x in runners:peg(f'Endpin.{j}.{x}',(x,y,.585),(x,y+(1 if j else -1)*.063,.585),.019,.27)
    if lod<2:
        for j,y in enumerate([1.,2.,3.]):
            for k,(a,b) in enumerate(zip(runners,runners[1:])):
                timber(f'Crossblock.{j}.{k}',(a+.064,y,.589),(b-.064,y,.589),.102,.098,.006,.63)
    # Across-grain tread rhythm and a shallow pair of diagonal grip strips.
    # Set the body just under the inlay tops; keys follow the higher face.
    borders=[0,.223,.491,.734,1.,1.272,1.496,1.756,2.,2.248,2.506,2.732,3.,3.26,3.514,3.781,4.]
    shades=[.51,.89,.78,.97,.80,.94,.75,.91,.82,.92,.77,.95,.86,.96,.76,.56]
    for i,(a,b) in enumerate(zip(borders,borders[1:])):
        state=rng('Ramp'+str(i));w=b-a-.004; y=(a+b)*.5
        h=.061 if lod==0 else .062
        st=[(0,.004),(.007,0),(.24,.0003),(.71,0),(.87,.0002),(1.34,0),(1.690,0),(1.697,.004)] if not lod else None
        timber(f'Plank.{i:02}',(-.8485,y,.638+h/2),(.8485,y,.638+h/2),w,h,.0055,shades[i],stations=st,wear=1)
        if lod==0:
            for j,x in enumerate(runners):
                q=x+state.uniform(-.011,.011);u=y+state.uniform(-.018,.018)
                peg(f'Treenail.{i}.{j}',(q,u,.621),(q,u,.700),.018 if j in [0,3] else .012,state.uniform(.20,.4),8 if j in [0,3] else 6)
            if i in (0,3,7,11,15):
                for s in [-1,1]:
                    timber(f'Grip.{i}.{s}',(s*.021,y+.049,.692),(s*.586,y-.049,.692),.023,.0156,.002,.39 if i in (0,15) else .48)
    # Affine shear gives vertical end planes and an exact 4 m horizontal run.
    for obj in piece.children:
        for vert in obj.data.vertices:vert.co.z+=slope*vert.co.y
        obj.data.update()
def ramp_nodes():
    socket('LOW',(0,0,.7));socket('HIGH',(0,4,.9))
    for s in (-1,1):
        socket('LOW_EDGE_'+str(s),(.85*s,0,.7));socket('HIGH_EDGE_'+str(s),(.85*s,4,.9))
    # Roll a box around Blender X so top edge hits both endpoints exactly.
    # Sides extend just over 7 mm beneath landward end only, below walking top.
    co=(1+slope*slope)**-.5
    for n,x,w,h,z in [('Walk',0,1.70,.16,.70),('Edge.L',-.925,.15,.2,.74),('Edge.R',.925,.15,.2,.74)]:
        d=h*co
        box(n,(x,2+slope*co*d/2,z+.10-co*d/2),(w,4/co,d))
        bpy.context.object.rotation_euler.x=math.atan(slope)
makers={'QUA-04':(ramp,ramp_nodes)}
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
    export_copyright='Skykeeper Refresh | Original design | Kai · SK-10')

emit('',[tiers[0],*[e for e in root.children if e.name.startswith('SOCKET_')]])
emit('_LOD1',[tiers[1]])
emit('_LOD2',[tiers[2]])
emit('_Collision',[collision])
