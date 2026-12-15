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
both='pair' in views or 'fit' in views
od='Motion' if 'fit' in views else 'LOD0'
def one(stem):return read(here/'exports'/(stem+'_'+od+'.glb'))
kit=one('SHP-09') if both or 'wheel' in views else []
lamp=one('SHP-12') if both or 'lamp' in views else []
root=lambda objs:next(o for o in objs if not o.parent)
if 'pair' in views:root(lamp).location=V((.725,.035,0))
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

if 'pair' in views:
    draw('Pair',(-.40,1.50,-2.85),(.186,.40,.085),2.06,1350,920,53)
if 'wheel' in views or 'lamp' in views:
    helm='wheel' in views;stem='Helm' if helm else 'Lamp'
    tgt=(0,.443,.160) if helm else (0,.248,.0)
    scale=1.143 if helm else .615
    def frame(name,p,l=1.0,tele=0,w=1080,h=1080):
        draw(stem+name,tuple(u+v*scale for u,v in zip(tgt,p)),tgt,scale*l,w,h,tele)
    frame('Perspective',(-.68,.649,-1.70),1,63,w=1010,h=1010)
    g.hide_render=True
    frame('Front',(0,0,-1.4),w=764,h=764)
    frame('Side',(1.4,.0,0),w=764,h=764)
    frame('Rear',(0,0,1.4),w=764,h=764)
    g.hide_render=False
    wire();frame('Wire',(-.68,.65,-1.70),1,63,w=1012,h=1012)

if 'fit' in views:
    vessel=Path(views[1]).resolve()
    boat=read(vessel/'SK-01_LOD0.glb')
    root(kit).parent=next(o for o in boat if o.name=='SKT_Helm')
    anchor=root(lamp);anchor.parent=root(boat);anchor.location=vec((.160,1.433,-5.359))
    sc.frame_set(1)
    g.data.materials.clear()
    g.data.materials.append(pr('Review pool',(.020,.122,.165),.32,.22))
    g.location.z=0
    area('Warm kicker',(-2.4,3.1,-5.8),290,(1,.72,.41),3.0)
    area('Warm bow card',(.1,3.1,.2),110,(1,.83,.58),2)
    if 'states' in views:
        for frame in [1,16,46]:
            sc.frame_set(frame)
            draw('HelmFit'+str(frame),(.08,1.784,.635),(.41,1.148,1.758),1.4,904,610,25)
    if 'lantern' in views:
        for frame in [1,31]:
            sc.frame_set(frame)
            draw('Lantern'+str(frame),(.955,1.92,-6.33),(.16,1.652,-5.359),.8,835,674,53)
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
    if 'scale' in views:
        sc.frame_set(1)
        gauge(.41,1.324,True)
        draw('HelmScale',(2.84,2.43,.582),(.42,1.580,1.569),2.5,1048,843,34)
        gauge(-.35,-3.89,False)
        draw('LampScale',(2.88,2.37,-5.756),(-.02,1.511,-4.51),3.20,1060,800,39)

