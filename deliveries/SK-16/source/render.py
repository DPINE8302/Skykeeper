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
def channel():
    mats=[material('Backdrop limestone '+str(i),(r,r*.82,r*.53))for i,r in enumerate((.59,.47,.52,.65,.57))]
    moss=[material('Clover '+str(i),color) for i,color in enumerate([(.24,.39,.044),(.42,.60,.078),(.087,.186,.068),(.6,.56,.107)])]
    soil=material('Grass',(.14,.24,.04))
    water=material('Water',(.016,.27,.35),.16,.16)
    n=water.node_tree.nodes;ln=water.node_tree.links.new;bs=n.get('Principled BSDF')
    tex=n.new('ShaderNodeTexCoord');mul=n.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(3.,14.,.5)
    ln(tex.outputs['Object'],mul.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.9;noise.inputs['Detail'].default_value=3.1
    ln(mul.outputs[0],noise.inputs[0]);ramp=n.new('ShaderNodeValToRGB')
    e=ramp.color_ramp.elements;e[0].color=(.005,.11,.12,1);e[1].color=(.1,.65,.69,1)
    ln(noise.outputs[0],ramp.inputs[0]);ln(ramp.outputs[0],bs.inputs[0])
    bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.031;bump.inputs['Strength'].default_value=.24
    ln(noise.outputs[0],bump.inputs[0]);ln(bump.outputs[0],bs.inputs['Normal'])
    cuboid('channel',(0,0,.213),(1.006,23,.204),water,0)
    for side in [-1,1]:
        cuboid('turf',(side*5.49,0,-.245),(9,23,.476),soil)
        for s in [-1,1]:
            for j in range(13):
                y=s*(.225+.34+j*.68)
                for i in range(2):
                    cuboid('bank',(.75*side,y,.102+i*.205),(.499,.678,.204),rng.choice(mats))
                if side<0:
                    cuboid('coping',(-.675,y,.45),(.65,.675,.084),rng.choice(mats))
                    cuboid('operator path',(-1.70,y,.241),(1.397,.675,.502),rng.choice(mats))
                else:
                    cuboid('coping',(.75,y,.45),(.521,.675,.084),rng.choice(mats))
        if side<0:cuboid('apron',(-1.70,0,.241),(1.397,.452,.502),rng.choice(mats))
        for j in range(38):
            x=rng.uniform(1.04,2.42)*side;y=rng.uniform(-2.9,4.1)
            for i in range(rng.randrange(4,9)):
                t=rng.uniform(.064,.16)
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(x+rng.uniform(-.065,.065),y+rng.uniform(-.064,.064),t*.44))
                o=bpy.context.object;o.name='STUDY_grass';o.scale=(.015,.037,t*.63);o.rotation_euler=(rng.uniform(-.8,.8),rng.uniform(-.8,.8),rng.uniform(0,math.tau))
                o.data.materials.append(rng.choice(moss))
    light((-3,-1,4),(1,.8,.49),5,typ='SUN')
    light((-1.8,-2.9,4.3),(1,.86,.66),480,3)
    light((3.,-.9,2.1),(.64,.78,1),330,3)
    light((.5,2.7,2.8),(1,.73,.22),720,2.6)
def slate():
    light((-3.5,-3.6,4.9),(1,.78,.53),520,3.6)
    light((3.2,-1.7,2.4),(.72,.8,1),330,3.4)
    light((.4,2.1,2.8),(1,.77,.4),430,2.8)
    light((-2,1,5),(1,.89,.72),1.6,typ='SUN')
    light((-.4,-1.8,1.15),(1,.88,.69),34,1.3)
def study(mode):
    c=(0,0,.801)
    f={'raised':121,'detail':58,'partial':58,'context':121,'operator':121,'motion1':1,'motion2':48,'motion3':70,'motion4':96,'motion5':121}.get(mode,1)
    sc.frame_set(f);bpy.context.view_layer.update()
    gate=bpy.data.objects['Shutter_0']
    print('STUDY',mode,f,gate.location[:])
    if f==121:assert abs(gate.location.z-.612)<1e-4
    if mode in ['context','operator']:
        channel()
        if mode=='context':view((2.14,-3.18,2.0),(0,0,.727),None,49)
        else:view((-.70,-.60,2.092),(0,-.01,1.151),None,25)
    else:
        slate()
        if mode in ['front','rear','side']:sky.inputs[0].default_value=(1.3,1.18,1.05,1)
        else:plane(-.003,ivory)
        if mode=='wire':
            for o in master.children_recursive:
                if o.type=='MESH':wire(o)
        if mode=='front':view((0,-6,.80),c,2.98)
        elif mode=='rear':view((0,6,.80),c,2.98)
        elif mode=='side':view((6,0,.80),c,2.98)
        elif mode=='detail':view((.52,-1.02,1.82),(0,-.025,1.28),None,57)
        elif mode.startswith('motion'):view((1.30,-5.1,1.94),c,3.04)
        else:view((2.4,-4.27,2.39),c,None,56)
study(mode)
bpy.ops.render.render(write_still=True)
