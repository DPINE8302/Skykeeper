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
od='Motion' if both else 'LOD0'
def one(stem):return read(here/'exports'/(stem+'_'+od+'.glb'))
mast=one('SHP-04') if both or 'mast' in views else []
sail=one('SHP-05') if both or 'sail' in views else []
root=lambda objs:next(o for o in objs if not o.parent)
if both:root(sail).parent=next(o for o in mast if o.name=='SKT_Sail')
elif sail:root(sail).location.z=.354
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

for light in lights:
    aim(light,(light.location.x*1.65,light.location.z*1.32+3,-light.location.y*1.52),(0,5,0));light.data.energy*=2.7
area('Softbox',(5,9,6),830,(1,.750,.535),5.0)
env.inputs[1].default_value=.81
sc.view_settings.exposure=-.93
g.hide_render=True
if 'mast' in views:
    # Show the complete mast as well as enlarged register and halyard.
    draw('MastPerspective',(1.48,1.554,-1.64),(0,1.076,0),2.65,679,1110,31)
    for nm,p in [('Front',(0,5,-10)),('Rear',(0,5,10)),('Side',(10,5,0))]:
        draw('Mast'+nm,p,(0,5,0),10.52,220,1460)
    draw("MastFull",(7.82,7.14,14.9),(0,4.96,0),11.58,430,1532,52)
    wire();draw('MastWire',(1.28,1.354,-1.284),(0,1.076,0),2.49,696,1112)
if 'sail' in views:
    tgt=(1.76,4.00,0)
    draw('SailPerspective',(8.04,5.69,14.81),tgt,9.61,927,1080,60)
    for nm,p in [('Front',(1.76,4,10)),('Rear',(1.76,4,-10)),('Side',(11,4,0))]:
        draw('Sail'+nm,p,tgt,8.897,751 if nm!='Side' else 249,917)
    wire();draw('SailWire',(5.29,6.377,13.22),tgt,9.134,895,1082)
if 'pair' in views:
    for frame in [1,31,61]:
        sc.frame_set(frame)
        draw('Reef'+str(frame),(18,8.28,5.7),(0,5.16,-1.62),11.41,921,1158,57)
if 'fit' in views:
    boat=read(Path(views[1]).resolve()/'SK-01_LOD0.glb')
    helm=read(Path(views[2]).resolve()/'SHP-09_LOD0.glb')
    root(helm).parent=next(o for o in boat if o.name=='SKT_Helm')
    root(mast).parent=next(o for o in boat if o.name=='SKT_MastFoot')
    g.hide_render=False;g.data.materials.clear()
    g.data.materials.append(pr('Review pool',(.034,.142,.195),.27,.12));g.location.z=.001
    area('Foot key',(2.11,2.683,2.54),117,(1,.72,.38),2.41)
    highlight=area('Sky',(-2,15,-7),2210,(.71,.84,1),10)
    sc.frame_set(1)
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
        before=set(sc.objects)
        gauge(.41,1.324,True)
        draw('BridgeScale',(2.41,2.72,3.85),(.175,1.69,1.92),3.62,1085,790,31)
        draw('RigScale',(11.46,3.24,-.78),(0,5.43,.09),12.95,1160,1140,30)
        for obj in set(sc.objects)-before:obj.hide_render=True
    if 'water' in views:
        for f in [1,61]:
            sc.frame_set(f)
            draw('Bellwake'+str(f),(17.55,8.03,9.6),(0,4.88,.07),13.41,1311,1152,48)
    if 'cam' in views:
        sc.frame_set(1)
        draw('Eye',(.41,2.34,1.324),(.41,2.23,5.5),1,1116,689,19)

