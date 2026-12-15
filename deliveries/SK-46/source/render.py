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
def portrait(k,pose):
    crane=k=='QUA-05';c=(0,-.286 if crane else 0,4.188 if crane else 4.70)
    if pose in ['detail','brass']:
        sc.render.resolution_x=int(ww)*6//5;sc.render.resolution_y=int(ww)*4//5
    else:
        sc.render.resolution_x=int(ww)if crane else int(ww)*3//5
        sc.render.resolution_y=int(ww)*5//4
    if pose in ['hero','detail','brass','wire']:floor.hide_render=False
    else:sky.inputs[0].default_value=(.72,1.04,1.11,1)
    if pose=='wire':
        for o in master.children_recursive:
            if o.type=='MESH':wire(o)
    if pose=='front':view((0,-18,c[2]),c,7.89 if crane else 8.81)
    elif pose=='rear':view((0,18,c[2]),c,7.89 if crane else 8.81)
    elif pose=='side':view((18,c[1],c[2]),(0,-.61 if crane else 0,c[2]),7.89 if crane else 8.81)
    elif pose=='detail':
        if crane:view((3.18,2.94,6.58),(.176,.563,5.104),None,54)
        else:view((1.11,-1.97,2.93),(0,0,2.242),None,55)
    elif pose=='brass':
        if crane:view((2.26,-3.16,5.006),(0,-2.409,4.355),None,49)
        else:view((1.173,-1.775,8.479),(0,0,8.00),None,57)
    elif crane:view((11.16,-6.84,7.86),(.29,-.348,3.958),None,54)
    else:view((7.56,-11.44,6.166),(.016,0,4.64),None,54)
studio();floor=plane(.697,ivory)
sc.render.fps=24;sc.frame_set(1)
for pose in mode.split(','):
    sky.inputs[0].default_value=(.45,.65,1,1)
    floor.hide_render=True
    portrait(key,pose)
    sc.render.filepath=str(ROOT/'renders'/f'{key}-{pose}.png')
    bpy.ops.render.render(write_still=True)
