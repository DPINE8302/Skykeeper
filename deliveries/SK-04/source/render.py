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
if key!='B5':
    master=source(key)
    mesh=next(o for o in master.children_recursive if o.type=='MESH')
    z0={'QUA-01':.4,'QUA-02':-3.6,'QUA-03':.45}[key];z1={'QUA-01':.70,'QUA-02':.4,'QUA-03':.70}[key]
    y={'QUA-01':0,'QUA-02':0,'QUA-03':-1.625}[key]
    c=(0,y,(z0+z1)/2)
    studio()
    if mode in ('front','side','rear'):sky.inputs[0].default_value=(1.30,1.2,1.1,1)
    else:plane(z0-.007,ivory)
    if key=='QUA-02':
        light((2.6,-4,-1.7),(1.,.84,.66),530,4)
        light((4,1,-1.35),(.75,.86,1),350,3)
    if mode=='wire':wire(mesh)
    if mode=='snap':
        for x in [-3,3]:at(master,(x,0,0))
        view((4.8,-12,8.4),(0,0,.5),10.9)
    elif mode=='rear':view((0,y+14,c[2]),c,7.5 if key=='QUA-02' else 3.8)
    elif mode=='front':view((0,y-14,c[2]),c,7.5 if key=='QUA-02' else 3.8)
    elif mode=='side':view((14,y,c[2]),c,7.5 if key=='QUA-02' else 3.8)
    elif mode=='detail':view((1.8,-2.1,1.15),(.91,-1.00,.69),None,58)
    elif key=='QUA-01':view((4.2,-6.5,5),(0,0,.52),5.12)
    elif key=='QUA-02':view((4.2,-7,1.6),c,7.9)
    else:view((2.4,-7.2,2.6),c,3.78)
if key=='B5':
    import os
    from mathutils import Matrix
    def assembly(ship=False):
        A=source('QUA-01');P=source('QUA-02');R=source('QUA-03')
        for x in [-3,3]:
            at(A,(x,0,0));at(R,(x,0,0))
        for x in [-3.75,-1.5,1.5,3.75]:
            for y in [-.75,.75]:at(P,(x,y,0))
        bpy.data.objects.remove(next(o for o in P.children_recursive if o.type=='MESH'),do_unlink=True)
        if ship:
            before={o.name for o in bpy.data.objects}
            bpy.ops.import_scene.gltf(filepath=os.environ['FINN_GLB'])
            for o in bpy.data.objects:
                if o.name not in before and o.parent is None:
                    # This is inverse(Kai→Finn) so the cutter is now at the original pier.
                    o.matrix_world=Matrix.Translation((-.9,-3.75,0))@Matrix.Rotation(math.pi/2,4,'Z')@o.matrix_world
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
    assembly(mode in ['dock','boarding','shoulder'])
    if mode=='dry':
        studio();plane(-3.61,ivory)
        light((-2,-5,-1),(1,.72,.47),580,4)
        light((3,-3,-1),(.76,.92,1),470,5)
        view((6,-12,4.5),(0,0,-1.43),11.65)
    else:
        lake()
        if mode=='context':view((7,-10,7.2),(.2,.2,.56),None,48)
        elif mode=='dock':view((8.,10.4,8.3),(-.3,-1.65,.55),None,47)
        elif mode=='boarding':view((2.58,.82,2.08),(-.2,-1.69,.76),None,40)
        elif mode=='shoulder':view((-3.7,.95,2.18),(.19,-2.34,.93),None,35)
        else:view((4.8,-5.2,1.89),(1.2,-1.41,.63),None,48)

bpy.ops.render.render(write_still=True)
