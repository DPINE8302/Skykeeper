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
sc.cycles.max_bounces=3
sc.cycles.use_denoising=False
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.04
sc.render.resolution_percentage=int(os.environ.get('PCT','100'))
sc.render.image_settings.file_format='PNG'
sc.view_settings.exposure=-.73;sc.view_settings.look='AgX - Medium High Contrast'
world=bpy.data.worlds.new('Atrium');sc.world=world;world.use_nodes=True
env=world.node_tree.nodes['Background'];env.inputs[0].default_value=(.51,.68,.9,1);env.inputs[1].default_value=.55
def vec(a):return V((a[0],-a[2],a[1]))
def aim(o,p,t):
    o.location=vec(p);o.rotation_euler=(vec(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,p,w,c,sz):
    b=bpy.data.lights.new(name,'AREA');o=bpy.data.objects.new(name,b);sc.collection.objects.link(o);aim(o,p,(0,.1,0));b.energy=w;b.color=c;b.shape='DISK';b.size=sz
    return o
lights=[area('Dawn',(4,8,-1),2100,(1,.806,.59),6),area('Glint',(-6,6,3),3200,(1,.705,.411),5),area('Bow',(1.8,4,9),950,(.68,.82,1),5),area('Sheen',(7,.25,1),480,(.37,.69,1),5),area('Transom',(-2,2,-8),670,(.61,.72,1),5)]
cam=bpy.data.cameras.new('Review');c=bpy.data.objects.new(cam.name,cam);sc.collection.objects.link(c);sc.camera=c
def pr(name,col,rough,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;P=m.node_tree.nodes.get('Principled BSDF');P.inputs[0].default_value=(*col,1);P.inputs['Roughness'].default_value=rough;P.inputs['Metallic'].default_value=metal;return m
def stage():
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.785))
    g=bpy.context.object;g.data.materials.append(pr('Ground',(.068,.118,.167),.75));return g
g=stage()
def draw(fn,p,t,scale,width,height,tele=0):
    aim(c,p,t);cam.type='PERSP' if tele else 'ORTHO';cam.ortho_scale=scale;cam.lens=tele or 52
    sc.render.resolution_x=width;sc.render.resolution_y=height
    sc.render.filepath=str(here/'previews'/(fn+'.png'))
    bpy.ops.render.render(write_still=True)
if hull:draw('Keel_WIP',(10,4.7,6.2),(0,.32,.32),12.6,1320,800)
if 'show' in views:draw('Showcase',(10,5.3,7.7),(0,.86,.2),12.5,1920,1200)
if 'aft' in views:draw('Stern',(-3.6,4.0,-12.1),(0,1,-.2),8.3,1360,980,42)
if 'side' in views:draw('Side',(10,.995,0),(0,.995,0),12.85,1664,720)
if 'bow' in views:draw('Bow',(0,1.22,11.8),(0,1.12,0),5.96,1080,900)
if 'top' in views:draw('Overhead',(0,12,.001),(0,0,0),6.5,750,1450)
if 'wire' in views:
    dark=pr('Cerulean',(.037,.093,.13),.64)
    chalk=pr('Chalk',(.89,.794,.55),.49)
    for obj in ship:
        obj.data.materials.clear();obj.data.materials.append(dark);obj.data.materials.append(chalk)
        for p in obj.data.polygons:p.material_index=0
        w=obj.modifiers.new('Edges','WIREFRAME');w.thickness=.005;w.use_replace=False;w.material_offset=1;w.use_even_offset=False;w.use_boundary=True
    draw('Wireframe',(9,6,-6),(0,.90,-.05),12.5,1600,1040)

