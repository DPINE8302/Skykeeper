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
sc.view_settings.look='AgX - High Contrast';sc.view_settings.exposure=-1.05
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
    light((-4.3,-4,6.7),(1,.77,.52),1250,4.5)
    light((4.3,-1.8,3.6),(.63,.8,1),480,4.4)
    light((0,4.6,4.4),(1,.69,.38),1220,3.5)
    light((-3,1,5),(1,.8,.6),1.9,typ='SUN')
def wire(obj):
    m=bpy.data.materials.new('Triangles');m.use_nodes=True;t=m.node_tree
    p=t.nodes.get('Principled BSDF');w=t.nodes.new('ShaderNodeWireframe')
    w.use_pixel_size=True;w.inputs[0].default_value=.65
    mix=t.nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value=(.26,.55,.57,1);mix.inputs[2].default_value=(.006,.014,.032,1)
    t.links.new(w.outputs[0],mix.inputs[0]);t.links.new(mix.outputs[0],p.inputs[0])
    obj.data.materials.clear();obj.data.materials.append(m)
    for poly in obj.data.polygons:poly.material_index=0
ivory=material("Limestone",(.61,.57,.51))
import os
if key=='QUA-04':
    master=source(key);mesh=next(o for o in master.children_recursive if o.type=='MESH')
    c=(0,2,.745)
    studio()
    if mode in ('front','rear','side','under','top'):
        sky.inputs[0].default_value=(1.25,1.15,1.07,1)
    else:plane(.531,ivory)
    if mode=='wire':wire(mesh)
    if mode=='front':view((0,-14,.745),c,2.55)
    elif mode=='rear':view((0,14,.745),c,2.55)
    elif mode=='side':view((14,2,.745),c,4.6)
    elif mode=='under':
        light((-2,3,-3),(1,.75,.53),470,4)
        view((5,-2,-4.7),c,5.48)
    elif mode=='top':view((0,1.999,11),c,7.4)
    elif mode=='detail':view((1.65,-.56,1.55),(.44,.67,.705),None,54)
    elif mode=='hero':view((5.55,-1.46,5.12),c,None,48)
    else:view((5,-1.25,4.8),c,5.45)
if key=='B5':
    def kit(k):
        bpy.ops.import_scene.gltf(filepath=str(Path(os.environ['KAI_DECK'])/f'{k}.glb'))
        return bpy.data.objects[k]
    def assembly():
        A=kit('QUA-01');P=kit('QUA-02');R=kit('QUA-03')
        for x in [-3,3]:
            at(A,(x,0,0));at(R,(x,0,0))
        for x in [-3.75,-1.5,1.5,3.75]:
            for y in [-.75,.75]:at(P,(x,y,0))
        bpy.data.objects.remove(next(o for o in P.children_recursive if o.type=='MESH'),do_unlink=True)
        ramp=source('QUA-04');ramp.location=(0,1.50,0)
    def lake():
        m=material('STUDY_Lake',(.02,.11,.18),.19,.32)
        n=m.node_tree.nodes;L=m.node_tree.links.new;p=n.get('Principled BSDF')
        co=n.new('ShaderNodeTexCoord');s=n.new('ShaderNodeVectorMath');s.operation='MULTIPLY'
        s.inputs[1].default_value=(1.32,4.78,.1);L(co.outputs['Object'],s.inputs[0])
        g=n.new('ShaderNodeTexNoise');L(s.outputs[0],g.inputs[0])
        g.inputs['Scale'].default_value=1.25;g.inputs['Detail'].default_value=2;g.inputs['Roughness'].default_value=.5
        r=n.new('ShaderNodeValToRGB')
        e=r.color_ramp.elements
        e[0].position=.08;e[0].color=(.009,.044,.086,1);e[1].position=.90;e[1].color=(.165,.5,.51,1)
        e.new(.45).color=(.012,.154,.225,1);e.new(.64).color=(.013,.213,.26,1)
        L(g.outputs[0],r.inputs[0]);L(r.outputs[0],p.inputs['Base Color'])
        b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.37;b.inputs['Distance'].default_value=.092
        L(g.outputs[0],b.inputs['Height']);L(b.outputs[0],p.inputs['Normal']);plane(0,m)
        light((-6.8,5.4,5),(1,.64,.28),4.2,typ='SUN')
        light((-2.2,5.3,4.8),(1,.78,.43),1600,5.2)
        light((4,-5,5),(.73,.86,1),635,6.0)
        sky.inputs[0].default_value=(.55,.76,1,1);sky.inputs[1].default_value=.66
        sc.view_settings.exposure=-.65
    assembly();lake()
    if mode=='context':
        view((6.3,10.0,6.8),(.12,1.84,.74),None,40)
    elif mode=='step':
        view((1.64,3.20,1.93),(.18,1.53,.74),None,42)
    elif mode=='eye':
        view((0,4.87,2.54),(0,.05,.73),None,29)
    else:raise ValueError(mode)
bpy.ops.render.render(write_still=True)
