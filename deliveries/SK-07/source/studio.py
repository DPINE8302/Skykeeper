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
kit=read(here/'exports'/('SHP-10_'+('Stowed' if 'stow' in views else 'Motion' if 'B5' in views or 'clip' in views else 'LOD0')+'.glb'))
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
sc.view_settings.exposure=-1.46;sc.view_settings.look='AgX - Medium High Contrast'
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

if 'show' in views:
    draw('Perspective',(2.9,3.5,-1.7),(0,.065,1.46),4.2,1450,1080,47)
if 'show' in views or 'side' in views:
    g.hide_render=True
    draw('Side',(6,.06,1.50),(0,.06,1.5),3.45,1350,300)
    g.hide_render=False
if 'show' in views:
    draw('Front',(0,.52,6),(0,.06,1.5),1.96,1040,428)
    draw('Rear',(0,.52,-3),(0,.06,1.5),1.96,1040,428)
    draw('Oak',(-.76,.90,1.13),(0,.12,1.52),1.2,1140,760,46)
if 'stow' in views:draw('Stowed',(2.8,1.76,-2.2),(0,.49,.06),2.4,1160,810,53)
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
    draw('Wireframe',(2.1,4.21,-.9),(0,.06,1.5),3.96,1480,1170)

if 'B5' in views:
    vessel,pier=map(lambda p:Path(p).resolve(),views[1:3])
    cutter=read(vessel/'SK-01_LOD0.glb')
    origin=next(o for o in kit if not o.parent)
    seat=next(o for o in cutter if o.name=='SKT_Board_STBD')
    assert seat.parent.name=='Cutter_WL'
    origin.parent=seat;origin.rotation_mode='XYZ';origin.rotation_euler.z=math.pi/2
    for what in [1,2,3]:
        templates=read(pier/f'QUA-0{what}.glb')
        plots=[(x,z) for x in [-3.75,-1.50,1.50,3.75] for z in [-.75,.75]] if what==2 else [(x,0) for x in [-3,0,3]]
        src=next(o for o in templates if o.type=='MESH' and 'Surface0' in o.name)
        for x,z in plots:
            inst=src.copy();inst.parent=None;sc.collection.objects.link(inst)
            inst.location=(3.75-z,-.90-x,0);inst.rotation_mode='XYZ';inst.rotation_euler.z=-math.pi/2
        for o in templates:o.hide_render=True
    # Dawn on a sheltered lake. Lookdev only, no extra assets in delivery exports.
    for lamp in lights:lamp.hide_render=True
    sc.view_settings.exposure=-1.20
    g.hide_render=True
    env.inputs[0].default_value=(.26,.44,.67,1);env.inputs[1].default_value=.68
    key=area('Cloud gap',(-7,7,-9),4860,(1,.625,.29),3.6)
    key.data.shape='DISK'
    area('Lake fill',(7,7,4),1180,(.48,.73,1),7)
    area('Bow rim',(-5,3,6),1800,(1,.74,.43),3)
    area('Deck bounce',(7,4,-3),520,(1,.69,.4),5)
    area('Glow',(0,2.13,.20),28,(1,.46,.16),.60)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=210,y_subdivisions=210,size=36)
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
    sc.frame_set(61)
    if 'assembly' in views:
        # Fill the area outside the rippled review pool; no peer geometry in product files.
        bpy.ops.mesh.primitive_plane_add(size=1000,location=(0,0,-.036))
        bpy.context.object.data.materials.append(surf)
        draw('Berth',(8.7,8.1,9.1),(1.17,.62,.1),13.3,1536,1016,29)
    if 'cycle' in views:
        for fr in [1,31,61]:
            sc.frame_set(fr)
            draw('Deploy'+str(fr),(5.83,3.94,4.02),(3.24,.99,.90),5.4,1032,710,36)
    if 'scale' in views:
        sc.frame_set(61)
        # Real dimensions, proxy is for scale only. Two hemispheres and a 1.20 m barrel.
        marker_mat=pr('Gauge • 1800 x 600 mm',(.96,.672,.28),.52,.25)
        for y in [1.105,2.305]:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.3,location=vec((3.55,y,.90)))
            o=bpy.context.object;o.data.materials.append(marker_mat)
            for f in o.data.polygons:f.use_smooth=True
        bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.3,depth=1.20,location=vec((3.55,1.705,.9)))
        o=bpy.context.object;o.data.materials.append(marker_mat)
        for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
        draw('Scale',(4.7,3.47,-3.80),(3.05,1.51,.90),5.30,1170,801,43)

if 'clip' in views:
    for lamp in lights:lamp.data.energy*=.40
    env.inputs[1].default_value=1.2
    (here/'previews/cycle').mkdir(parents=True,exist_ok=True)
    for idx,fr in enumerate(range(1,62,3)):
        sc.frame_set(fr)
        draw('cycle/f%02d'%idx,(-4.70,2.03,3.1),(0,.42,1.44),4.08,510,308)

