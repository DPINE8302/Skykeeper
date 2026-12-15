"""Cloud EEVEE product and transparent fit studies from reimported production glTFs."""
from pathlib import Path
import bpy,math,sys
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parent.parent
key,mode,ww,samples,prev=sys.argv[sys.argv.index('--')+1:]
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
    r=1.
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
assert key=='BRG-11'
import json,hashlib
receipt=json.loads((ROOT/'qa'/'Fit.json').read_text())
master.location=(0,0,.12)
reference=Path(prev)/"BRG-07.glb"
assert hashlib.sha256(reference.read_bytes()).hexdigest()==receipt['levels']['LOD0']['comparison_glb_sha256']
bpy.ops.import_scene.gltf(filepath=str(reference));upstream=bpy.data.objects['BRG-07'];upstream.location=(0,.55,0)
lining=source('BRG-12')
for index,e in enumerate(receipt['lining']):
    x,y,z=e['pivot']
    o=lining if not index else at(lining,(x,-z,y))
    o.location=(x,-z,y);o.rotation_mode='XYZ';o.rotation_euler.z=math.radians(e['degrees_about_Y'])
    bpy.context.view_layer.update()
    mesh=next(q for q in o.children_recursive if q.type=="MESH")if o==lining else o
    points=[mesh.matrix_world@V(co)for co in mesh.bound_box]
    lo=V([min(q[i] for q in points)for i in range(3)])
    hi=V([max(q[i] for q in points)for i in range(3)])
    assert (lo-V((x-.15,-z-1.50,0))).length<1.e-5 and (hi-V((x+.15,-z+1.5,1.5))).length<1.e-5,(lo,hi)
    assert (mesh.matrix_world@V((0,-.15,0))-V((e['side']*1.50,-z,0))).length<1.e-5
    print("LINER",e["side"],"lo",list(lo),"hi",list(hi))
# Matte contrast distinguishes the dry stage from the imported stonework.
keymat=material("Dry contact stand",(.138,.185,.221))
edge=material('Service chalk',(.424,.494,.467))
work=material('Datum strip',(.223,.261,.275))
strip=material('Alignment cuts',(.88,.624,.293))
plane(-.002,material('Workshop',(.097,.145,.177)))
# Sill seat and independent approach surface. No water or animated height.
cuboid('Approach',(0,1.9,.20),(3.,2.2,.40),keymat,.002)
for s in [-1,1]:cuboid('Heel shim',(s*1.19,.065,.06),(.60,.46,.12),keymat,.002)
for j in range(12):
    cuboid('Inspection strip',(2.93,3.025-j*.55,-.015),(2.20,.548,.030),work,.001)
    cuboid('Offset tick',(1.913,3.025-j*.55,.0004),(.136,.021,.0006),edge,0)
for z in [-3.,0.,3.]:
    cuboid('Station',(2.01,-z,.001),(.35,.021,.001),strip,0)
# A 6 m dry bench in angled workshop light. No fabricated contact shadows.
light((-4,3,7),(.98,.77,.49),1050,4.5)
light((5,4,3.8),(.63,.76,1),540,4.0)
light((1,-6,4),(1.,.81,.61),690,4.5)
light((-5,-4.5,6),(1.,.81,.59),3.7,typ='SUN')
sc.view_settings.exposure=-.51
for pose in mode.split(','):
    if pose=='context':view((7.19,-9.46,8.36),(.63,-.11,.59),None,51)
    elif pose=='reader':view((2.335,-1.,1.60),(1.799,-1.,.84),None,26)
    elif pose=='terminal':view((.594,-1.77,1.13),(.12,-.03,.453),None,30)
    elif pose=='top':view((.62,.001,10),(.62,0,.48),11.6)
    elif pose=='side':view((5.60,-1.53,1.53),(1.76,-.32,.817),None,39)
    else:raise ValueError(pose)
    sc.render.filepath=str(ROOT/'renders'/f'Reach-{pose}.png')
    bpy.ops.render.render(write_still=True)
