"""Cloud EEVEE product and transparent fit studies from reimported production glTFs."""
from pathlib import Path
import bpy,math,sys
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parent.parent
key,mode,ww,samples=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE_NEXT';sc.eevee.taa_render_samples=int(samples)
sc.cycles.samples=int(samples);sc.cycles.use_denoising=False
sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=3
sc.render.resolution_x=int(ww);sc.render.resolution_y=round(int(ww)*.625);sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - High Contrast';sc.view_settings.exposure=-.57
sc.render.filepath=str(ROOT/'renders'/f'{key}-{mode}.png')
world=bpy.data.worlds.new('Haze');sc.world=world;world.use_nodes=True
sky=world.node_tree.nodes.get('Background')
sky.inputs[0].default_value=(.45,.65,1,1);sky.inputs[1].default_value=.73
def material(name,col,rough=.72,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
    return m
def plane(z,mat):
    bpy.ops.mesh.primitive_plane_add(size=450,location=(0,0,z));o=bpy.context.object;o.data.materials.append(mat);return o
def source(k):
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'models'/f'{k}.glb'))
    return bpy.data.objects[k]
def at(root,pt):
    # Identical instances. Reuse the same geometry unchanged.
    o=next(o for o in root.children_recursive if o.type=='MESH')
    dup=o.copy();dup.parent=None;sc.collection.objects.link(dup);dup.location=pt;return dup
def aim(obj,pt):obj.rotation_euler=(V(pt)-obj.location).to_track_quat('-Z','Y').to_euler()
def view(pos,pt,width=None,focal=52):
    bpy.ops.object.camera_add(location=pos);cam=bpy.context.object;sc.camera=cam;aim(cam,pt)
    if width:cam.data.type='ORTHO';cam.data.ortho_scale=width
    else:cam.data.lens=focal
def light(pos,color,energy,size=5,typ='AREA'):
    bpy.ops.object.light_add(type=typ,location=pos);o=bpy.context.object;aim(o,(0,0,0));o.data.energy=energy;o.data.color=color
    if typ=='AREA':o.data.shape='DISK';o.data.size=size
    else:o.data.angle=.14
def studio():
    r=2.65
    light((-3*r,-4*r,5*r),(1,.78,.55),975*r*r,4*r)
    light((5*r,-1*r,3.8*r),(.64,.82,1),405*r*r,4*r)
    light((1*r,4.6*r,4*r),(1,.73,.47),970*r*r,4*r)
    light((-4,-3,6),(1,.8,.60),2.7,typ='SUN')
def wire(obj):
    m=bpy.data.materials.new('Triangles');m.use_nodes=True;t=m.node_tree
    p=t.nodes.get('Principled BSDF');w=t.nodes.new('ShaderNodeWireframe')
    w.use_pixel_size=True;w.inputs[0].default_value=.65
    mix=t.nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value=(.275,.425,.482,1);mix.inputs[2].default_value=(.006,.014,.032,1)
    t.links.new(w.outputs[0],mix.inputs[0]);t.links.new(mix.outputs[0],p.inputs[0])
    obj.data.materials.clear();obj.data.materials.append(m)
    for poly in obj.data.polygons:poly.material_index=0
ivory=material("Limestone",(.294,.352,.383))
from random import Random
rng=Random(1207)
master=source(key)
def cuboid(name,p,d,mat,b=.016):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name='STUDY_'+name;o.dimensions=d
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    if b:
        mod=o.modifiers.new('arris','BEVEL');mod.width=b;mod.segments=2
    return o
import json
fit=json.loads((ROOT/'qa'/'Fit.json').read_text())
post=source('QUA-10');post.location=(4.10,-.78,0)
sc.render.fps=24;sc.frame_set(1)
master_name='Slew_0';moving=bpy.data.objects[master_name]
def wet(x,y,z):return V((x,-z,y))
shade=material('Quay graphite',(.186,.236,.233))
line=material('Quay line',(.86,.59,.21))
metal=material('Binding',(.085,.126,.118),.54,.38)
rope=material('Cargo cord',(.554,.439,.252))
wood=[material('Pale end',(.591,.343,.118)),material('Dark end',(.425,.242,.091))]
# These are test blocks only. None are exported.
plane(-.201,material('Workshop jade',(.076,.171,.194)))
cuboid('Quay',(0,1.60,.168),(10.80,6.20,1.01),shade,.022)
for k in range(22):
    z=-4.7+(k+.5)*6.2/22.
    cuboid('Service slab',(0,-z,.682),(10.80,6.2/22.-.002,.036),shade,.001)
for z in (-1.87,-3.875):
    cuboid('Marked lane',(0,-z,.701),(10.7,.04,.001),line,0)
for j in range(12):
    cuboid('Station',(-4.95+j*.9,2.85,.701),(.36,.027,.001),line,0)
for x in [-4.8,-3.7,3.05]:
    cuboid('Route',(x,.54,.701),(.026,2.70,.001),line,0)
# A neutral visual parcel and its harness: 1.02 x .50 x .65 m envelope.
for k in range(2):
    for j in range(3):
        o=cuboid('Trial timbers',wet(0.,2.708+.244*k,2.406+(j-1)*.211),(1.02,.204,.239),wood[(j+k)%2],.013);o.parent=moving
def rod(a,b,w):
    d=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=w,depth=d.length,location=(a+b)/2.)
    p=bpy.context.object;p.name='STUDY_Sling';p.rotation_mode='QUATERNION'
    p.rotation_quaternion=d.to_track_quat('Z','Y');p.data.materials.append(rope);p.parent=moving
for s in [-1,1]:
    x=s*.355
    for dz in [-.319,.319]:
        o=cuboid('Cargo lashing',wet(x,2.83,2.406+dz),(.066,.012,.498),metal,.003);o.parent=moving
        rod(wet(x,3.055,2.406+dz),wet(0,3.86,2.406),.013)
    for h in [2.586,3.074]:
        o=cuboid('Cargo wrap',wet(x,h,2.406),(.066,.648,.012),metal,.003);o.parent=moving
studio();sc.view_settings.exposure=-.552
for pose in mode.split(','):
    f={'context':49,'hand':49,'mast':97,'load':49,'top':145}[pose]
    sc.frame_set(f);point=bpy.data.objects['SOCKET_LOAD_0'].matrix_world.translation
    assert (point-wet(*fit['motion'][f-1]['load'])).length<.00002
    if pose=='context':view((14.4,-13.9,9.21),(.83,-.319,3.655),None,38)
    elif pose=='hand':view((1.69,3.4,2.30),(0,.54,4.617),None,24)
    elif pose=='mast':view((3.05,-.88,2.3),(4.1,-.78,2.304),None,22)
    elif pose=='load':view((-3.057,-5.07,3.819),(-1.013,-2.126,3.498),None,32)
    elif pose=='top':view((.001,1.12,18),(0,1.125,.55),14.48)
    sc.render.filepath=str(ROOT/'renders'/f'Cargo-{pose}.png')
    bpy.ops.render.render(write_still=True)
