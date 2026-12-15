"""Off-engine product and fit views. Nothing from this stage ships as mesh."""
import bpy,os,sys,math,bmesh
from mathutils import Vector as V
from pathlib import Path
here=Path(__file__).resolve().parents[1];os.chdir(here)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
views=sys.argv[sys.argv.index('--')+1:]
hull='keel' in views
bpy.ops.import_scene.gltf(filepath=str(here/'exports'/('SHP-01_LOD0.glb' if hull else 'SK-01_LOD0.glb')))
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
sc.view_settings.exposure=-.73;sc.view_settings.look='AgX - Medium High Contrast'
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
    bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,-.785))
    g=bpy.context.object;g.data.materials.append(pr('Ground',(.046,.085,.135),.75));return g
g=stage()
def draw(fn,p,t,scale,width,height,tele=0):
    aim(c,p,t);cam.clip_end=2200;cam.type='PERSP' if tele else 'ORTHO';cam.ortho_scale=scale;cam.lens=tele or 52
    sc.render.resolution_x=width;sc.render.resolution_y=height
    sc.render.filepath=str(here/'previews'/(fn+'.png'))
    bpy.ops.render.render(write_still=True)
if hull:draw('Keel_WIP',(10,4.7,6.2),(0,.32,.32),12.6,1320,800)
if 'show' in views:draw('Showcase',(10,5.3,7.7),(0,.86,.2),12.5,1920,1200)
if 'aft' in views:draw('Stern',(-3.6,4.0,-12.1),(0,1,-.2),8.3,1360,980,42)
if 'side' in views:draw('Side',(10,.995,0),(0,.995,0),12.85,1664,720)
if 'bow' in views:draw('Bow',(0,1.22,11.8),(0,1.12,0),5.96,1080,900)
if 'top' in views:draw('Overhead',(0,12,-.001),(0,0,0),12.5,750,1450)
if 'rear' in views:draw('Rear',(0,1.16,-11.8),(0,1.14,0),5.96,1080,900)
if 'wire' in views:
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
    draw('Wireframe',(9,6,-6),(0,.90,-.05),12.5,1600,1040)

if 'water' in views:
    # Dawn on a sheltered lake. Lookdev only, no extra assets in delivery exports.
    for lamp in lights:lamp.hide_render=True
    sc.view_settings.exposure=-.64
    g.hide_render=True
    env.inputs[0].default_value=(.26,.44,.67,1);env.inputs[1].default_value=.68
    key=area('Cloud gap',(-7,7,-9),4860,(1,.625,.29),3.6)
    key.data.shape='DISK'
    area('Lake fill',(7,7,4),1180,(.48,.73,1),7)
    area('Bow rim',(-5,3,6),1800,(1,.74,.43),3)
    area('Deck bounce',(8,2,-4),520,(1,.69,.4),5)
    area('Glow',(0,2.13,.20),28,(1,.46,.16),.60)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=360,y_subdivisions=360,size=36)
    lake=bpy.context.object
    for v in lake.data.vertices:
        x,y=v.co.x,v.co.y
        v.co.z=.011*math.sin(x*5.3+y*3.2+math.sin(y*1.3)*.62)+.016*math.sin(x*1.86-y*4.23)+.004*math.sin(y*9.813-x*6.7)
    for f in lake.data.polygons:f.use_smooth=True
    surf=pr('Lake • lighting only',(.018,.126,.17),.138,.32)
    graph=surf.node_tree
    shader=graph.nodes.get('Principled BSDF')
    shader.inputs['IOR'].default_value=1.335
    tex=graph.nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value=145;tex.inputs['Detail'].default_value=2.5
    bump=graph.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.038;bump.inputs['Strength'].default_value=.25
    graph.links.new(tex.outputs['Fac'],bump.inputs['Height']);graph.links.new(bump.outputs[0],shader.inputs['Normal'])
    lake.data.materials.append(surf)
    draw('Lake',(13.6,6.9,8.9),(0,1.15,.10),13.85,1860,1120)

