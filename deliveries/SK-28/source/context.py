"""Neutral dry bank fixture; blue measurement plane only. Cloud EEVEE product and transparent fit studies from reimported production glTFs."""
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
sc.view_settings.look='AgX - High Contrast';sc.view_settings.exposure=-1.03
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
    r=1.9 if key=='BRG-02' else 1.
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
assert key=='BRG-02'
fit=json.loads((ROOT/'qa/Fit.json').read_text())
bridge=source("BRG-06")
for i,(x,y,z) in enumerate(fit['deck_origins']):
    if i==1:bridge.location=(x,-z,y)
    else:at(bridge,(x,-z,y))
stock=material('Test bank',(.32,.378,.391))
lip=material('Test cap',(.697,.604,.411))
stripe=material('Measured line',(.26,.531,.498))
for sign in [-1,1]:
    cuboid('bench',(5.89*sign,0,1.513),(2.78,3.66,3.276),stock,.024)
    cuboid('rim',(5.89*sign,0,3.167),(2.78,3.71,.069),stripe,.008)
    cuboid('landing',(5.89*sign,0,3.3),(2.78,3.86,.20),lip,.004)
    for side in [-1,1]:
        cuboid('Scribe',(5.89*sign,1.155*side,3.401),(2.61,.021,.002),stripe,.0004)
    for j in range(2):
        cuboid('Bench register',(sign*(4.5+.5*(1+j)),0,3.401),(.011,3.8,.002),stripe,.0003)
datum=material('Depth plane',(.036,.323,.365),.34,.20)
n=datum.node_tree.nodes;wire=datum.node_tree.links.new;bs=n.get('Principled BSDF')
tex=n.new('ShaderNodeTexCoord');mul=n.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(1.9,1.24,.5)
wire(tex.outputs['Object'],mul.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=2.1;noise.inputs['Detail'].default_value=3.3
wire(mul.outputs[0],noise.inputs[0]);ramp=n.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.23;ramp.color_ramp.elements[0].color=(.029,.19,.219,1)
ramp.color_ramp.elements[1].position=.71;ramp.color_ramp.elements[1].color=(.072,.491,.482,1)
wire(noise.outputs['Fac'],ramp.inputs[0]);wire(ramp.outputs[0],bs.inputs['Base Color'])
bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.28;bump.inputs['Distance'].default_value=.011
wire(noise.outputs['Fac'],bump.inputs['Height']);wire(bump.outputs[0],bs.inputs['Normal'])
plane(.130,datum)
studio()
sc.view_settings.exposure=-.93
sky.inputs[0].default_value=(.55,.84,1.2,1);sky.inputs[1].default_value=.86
for pose in mode.split(','):
    if pose=='context':view((6.71,-13.68,7.61),(.45,0,1.86),None,49)
    if pose=='visitor':view((-6.,.028,5.),(-1.98,-.062,3.49),None,28)
    if pose=='bay':view((1.41,-5.91,.75),(.03,.03,1.86),None,34)
    if pose=='top':view((2.53,-7.85,10.74),(.03,.03,3.41),None,37)
    sc.render.filepath=str(ROOT/'renders'/f'Span-{pose}.png')
    bpy.ops.render.render(write_still=True)
