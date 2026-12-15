"""Off-engine product and fit views. Nothing from this stage ships as mesh."""
import bpy,os,sys,math,bmesh
from mathutils import Vector as V
from pathlib import Path
here=Path(__file__).resolve().parents[1];os.chdir(here)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
views=sys.argv[sys.argv.index('--')+1:]
sc.render.fps=30
def read(path):
    old=set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    return [o for o in sc.objects if o not in old]
both='pair' in views
od='Motion' if any(v in views for v in ('turn','wear','pair','fit')) else 'LOD0'
def one(stem):return read(here/'exports'/(stem+'_'+od+'.glb'))
rud=one('SHP-08') if both or 'blade' in views or 'fit' in views else []
bag=one('GLD-10') if both or 'pack' in views or 'wear' in views else []
root=lambda objs:next(o for o in objs if not o.parent)
if both:root(bag).location=V((.64,.36,.13))
sc.frame_set(1);bpy.context.view_layer.update()
ship=[o for o in sc.objects if o.type=='MESH']
sc.render.engine='CYCLES'
sc.cycles.samples=int(os.environ.get('SAMPLES','12'))
sc.cycles.max_bounces=4
sc.cycles.sample_clamp_indirect=2.6
sc.cycles.sample_clamp_direct=12.
sc.cycles.max_bounces=3
sc.cycles.diffuse_bounces=1
sc.cycles.glossy_bounces=2
sc.cycles.use_denoising=False
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.04
sc.render.resolution_percentage=int(os.environ.get('PCT','100'))
sc.render.image_settings.file_format='PNG'
sc.view_settings.exposure=-1.23;sc.view_settings.look='AgX - Medium High Contrast'
world=bpy.data.worlds.new('Atrium');sc.world=world;world.use_nodes=True
env=world.node_tree.nodes['Background'];env.inputs[0].default_value=(.51,.68,.9,1);env.inputs[1].default_value=.62
def vec(a):return V((a[0],-a[2],a[1]))
def aim(o,p,t):
    o.location=vec(p);o.rotation_euler=(vec(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,p,w,c,sz):
    b=bpy.data.lights.new(name,'AREA');o=bpy.data.objects.new(name,b);sc.collection.objects.link(o);aim(o,p,(0,.1,0));b.energy=w;b.color=c;b.shape='DISK';b.size=sz
    return o
lights=[area('Dawn',(4,8,-1),2100,(1,.806,.59),6),area('Glint',(-6,6,3),3200,(1,.705,.411),5),area('Bow',(1.8,4,9),950,(.68,.82,1),5),area('Sheen',(7,2.9,1),370,(.58,.85,1),5),area('Transom',(-2,2,-8),670,(.61,.72,1),5)]
cam=bpy.data.cameras.new('Review');c=bpy.data.objects.new(cam.name,cam);sc.collection.objects.link(c);sc.camera=c
def pr(name,col,rough,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;P=m.node_tree.nodes.get('Principled BSDF');P.inputs[0].default_value=(*col,1);P.inputs['Roughness'].default_value=rough;P.inputs['Metallic'].default_value=metal;return m
def stage():
    bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,-.002))
    g=bpy.context.object;g.data.materials.append(pr('Ground',(.026,.048,.075),.75));return g
g=stage()
def draw(fn,p,t,scale,width,height,tele=0):
    aim(c,p,t);cam.clip_end=2200;cam.type='PERSP' if tele else 'ORTHO';cam.ortho_scale=scale;cam.lens=tele or 52
    sc.render.resolution_x=width;sc.render.resolution_y=height
    sc.render.filepath=str(here/'previews'/(fn+'.png'))
    bpy.ops.render.render(write_still=True)

def wire():
    # Pixel-space wireframe of the exact GLB's triangulated faces.
    mat=pr('Wireframe • LOD0',(.01,.05,.09),.35)
    n=mat.node_tree.nodes;l=mat.node_tree.links
    wi=n.new('ShaderNodeWireframe');wi.use_pixel_size=True;wi.inputs[0].default_value=.52
    mix=n.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.014,.058,.103,1);mix.inputs[2].default_value=(.86,.60,.26,1)
    l.new(wi.outputs[0],mix.inputs[0])
    bb=n.get('Principled BSDF');l.new(mix.outputs[0],bb.inputs['Base Color']);l.new(mix.outputs[0],bb.inputs['Emission Color']);bb.inputs['Emission Strength'].default_value=.58
    for obj in ship:
        obj.data.materials.clear();obj.data.materials.append(mat)
        for p in obj.data.polygons:p.material_index=0
    sc.cycles.max_bounces=1;sc.cycles.samples=10

g.hide_render=True
if 'pair' in views:
    draw('Sets',(-2.72,1.15,-4.14),(.19,.0,-.535),2.82,1211,906,59)
if 'blade' in views:
    t=(0,0,-.535)
    draw('RudderPerspective',(3.20,1.31,-2.22),t,2.5,831,1088,55)
    for nm,p in [('Front',(4,0,-.55)),('Side',(0,0,-4)),('Rear',(-4,0,-.55))]:
        draw('Rudder'+nm,p,t,2.262,714 if nm!='Side' else 325,1070)
    draw('RudderDetail',(1.472,.03,-1.04),(0,-.482,-.65),1.41,866,750,40)
    wire();draw('RudderWire',(4,.775,-1.73),t,2.382,742,1070)
if 'pack' in views:
    t=(0,0,-.150)
    draw('PackPerspective',(.822,.414,-1.586),t,1.15,919,1055,57)
    for nm,p in [('Front',(0,0,-4)),('Side',(4,0,-.150)),('Rear',(0,0,4))]:
        draw('Pack'+nm,p,t,.968,644 if nm!='Side' else 498,1044)
    draw('PackDetail',(.476,.798,-.735),(0,.296,-.155),.63,876,720,57)
    wire();draw('PackWire',(.69,.401,-1.651),t,1.02,830,1070)
if 'fit' in views:
    boat=read(Path(views[1]).resolve()/'SK-01_LOD0.glb')
    lamp=read(Path(views[2]).resolve()/'SHP-12_LOD0.glb')
    st=root(lamp);st.parent=root(boat);st.location=vec((.160,1.433,-5.359))
    root(rud).parent=next(o for o in boat if o.name=='SKT_Rudder')
    area('Stern brass',(1.83,1.11,-6.82),197,(1,.69,.36),1.50)
    area('Ice bounce',(-1.87,-.71,-7.29),126,(.48,.61,.95),1.71)
    area('Rim',(1.85,-.3,-4.16),202,(.66,.83,1),1.7)
    for f in [1,16,46]:
        sc.frame_set(f)
        draw('Stern'+str(f),(1.462,1.254,-8.244),(0,.52,-5.725),2.83,1070,979,36)
    if 'scale' not in views or 'carrier' in views:
        sc.frame_set(1)
        draw('Carrier',(.659,1.027,-6.004),(0,1.108,-5.602),1.56,975,863,29)
if 'wear' in views or 'scale' in views:
    def tube(a,b,r,m):
        u,v=vec(a),vec(b)
        bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=(v-u).length,location=(u+v)*.5)
        o=bpy.context.object;o.rotation_euler=(v-u).to_track_quat('Z','Y').to_euler();o.data.materials.append(m);return o
    def joint(p,s,m):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1,location=vec(p))
        o=bpy.context.object;o.scale=(s[0],s[2],s[1]);o.data.materials.append(m)
        for f in o.data.polygons:f.use_smooth=True
        return o
    def gauge(x,z,show_reach=False):
        # Anonymous 1.8 m scale gauge; not an exported character or rig.
        cloak=pr('Scale • 1800 mm',(.087,.330,.364),.52)
        metal=pr('Gauge points',(.953,.690,.311),.29,.40)
        ivory=pr('Upper marker',(.834,.737,.585),.54)
        joint((x,2.340,z),(.124,.16,.118),ivory)
        tube((x,2.135,z),(x,2.24,z),.058,metal)
        joint((x,1.913,z),(.196,.291,.129),cloak)
        joint((x,1.652,z),(.159,.143,.119),cloak)
        for sign in [-1,1]:
            hip=(x+sign*.090,1.65,z);knee=(x+sign*.104,1.16,z+.027);foot=(x+sign*.116,.787,z)
            tube(hip,knee,.075,cloak);joint(knee,(.069,.066,.070),metal);tube(knee,foot,.055,cloak)
            joint((x+sign*.116,.748,z+.033),(.063,.048,.128),cloak)
            s=(x+sign*.15,2.11,z)
            joint(s,(.061,.061,.061),metal)
            if sign==1 and show_reach:
                elbow=(x+.197,1.777,z+.185);p=(x,1.571,1.751)
            else:elbow=(x+sign*.240,1.79,z+.027);p=(x+sign*.216,1.515,z+.161)
            joint(elbow,(.044,.044,.044),metal);joint(p,(.040,.041,.050),ivory)
            tube(s,elbow,.049,cloak);tube(elbow,p,.036,ivory)
    if 'wear' in views:
        g.hide_render=False;g.location.z=.70
        root(bag).location=vec((0,1.902,-.145))
        gauge(0,0)
        shim=pr('Scale gauge / contact',(.24,.292,.312),.71)
        # Soft reference garment contacts and loops (illustrative only, not exported).
        for sign in [-1,1]:
            for y in [1.691,2.123]:
                joint((sign*.112,y,-.099),(.042,.047,.046),shim)
            rope=[(sign*.106,1.697,-.119),(sign*.134,1.775,-.019),(sign*.115,1.838,.104),(sign*.095,2.028,.102),(sign*.108,2.150,.065),(sign*.105,2.172,-.037),(sign*.109,2.123,-.126)]
            for p,q in zip(rope,rope[1:]):
                tube(p,q,.018,shim);joint(p,(.018,.018,.018),shim)
        tube((-.105,1.955,.133),(.105,1.955,.133),.013,shim)
        joint((0,1.955,.143),(.025,.019,.012),pr('Test clasp',(.77,.38,.09),.35,.7))
        for f in [1,16,31]:
            sc.frame_set(f)
            draw('Harness'+str(f),(1.34,2.03,-3.27),(0,1.613,-.141),2.0,823,1062,56)
        sc.frame_set(1)
        draw('HarnessSide',(2.33,1.968,.39),(0,1.686,-.16),2.07,692,1086)
    if 'scale' in views:
        sc.frame_set(1)
        gauge(-.36,-3.81)
        draw('Afterdeck',(4.445,2.52,-7.53),(0,.981,-4.991),3.9,1124,979,35)

