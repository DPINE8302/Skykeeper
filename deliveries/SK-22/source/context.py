"""Cloud EEVEE product and transparent fit studies from reimported production glTFs."""
from pathlib import Path
import bpy,math,sys
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parent.parent
tree,mode,ww,samples=sys.argv[sys.argv.index('--')+1:]
key='AGR-09'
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
# Local, disposable scale jig. Grade and poses duplicate Fit.json; no game scene changes.
import hashlib
from mathutils import Matrix
M=Matrix.Rotation(-math.atan(.02),4,'Y')
def stamp(o,origin):
    m=M@Matrix.Translation(origin);o.matrix_world=m
    return o
lane=source('AGR-10')
for p in (-5.7,-2.7,5.7):
    o=at(master,(0,0,0));stamp(o,(p,0,0))
stamp(master,(2.7,0,0));stamp(lane,(3,-1.72,0))
turf=material('Summer bank',(.23,.34,.047))
def mottled(m,freq,a,b):
    t=m.node_tree;n=t.nodes;wire=t.links.new
    q=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=freq;noise.inputs['Detail'].default_value=5.
    wire(q.outputs['Object'],noise.inputs[0]);r=n.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position=.31;r.color_ramp.elements[1].position=.656
    r.color_ramp.elements[0].color=(*a,1);r.color_ramp.elements[1].color=(*b,1)
    wire(noise.outputs['Fac'],r.inputs[0]);wire(r.outputs[0],n.get('Principled BSDF').inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.41;bump.inputs['Distance'].default_value=.03;wire(noise.outputs['Fac'],bump.inputs['Height']);wire(bump.outputs[0],n.get('Principled BSDF').inputs['Normal'])
mottled(turf,3.2,(.137,.198,.018),(.39,.485,.107))
stamp(plane(-.002,turf),(0,0,-.002))
stones=[]
for i in range(5):
    tint=rng.uniform(.43,.73)
    stone=material('Warm local gravel '+str(i),(tint,.77*tint,.54*tint))
    mottled(stone,8.1,(tint*.77,tint*.61,tint*.42),(tint,tint*.82,tint*.64));stones.append(stone)
def paving(p,sz):return stamp(cuboid('walk',p,sz,rng.choice(stones),.015),p)
for i in range(-10,22):
    y=.62*i
    for j in (-1,0,1):paving((.629*j,y,-.045),(.617,.606,.104))
    for j in (-1,1):paving((1.011*j,y,-.04),(.106,.609,.117))
for i in range(20):
    for j in [-1,1]:
        x=(1.38+.626*i)*j
        for y in [-.699,-3.0]:paving((x,y,-.049),(.612,.558,.109))
        for y in [-2.556,-3.44]:paving((x,y,-.054),(.61,.323,.115))
# Only one optional borrowed visual reference, hash checked. No geometry copied to exports.
if tree!='-':
    assert hashlib.sha256(Path(tree).read_bytes()).hexdigest()=='22c8c306ed6715af321e07dad524a660b8c211338f717b4e8255c30a1bb5d1c7'
    bpy.ops.import_scene.gltf(filepath=tree)
    obj=bpy.data.objects['TRE-02_LOD0']
    for j,y in enumerate([2.12,5.97,9.86,13.64]):
        for i,x in enumerate([-10.5,-6.83,-2.95,2.70,6.63,10.65]):
            q=obj if i+j==0 else obj.copy()
            if i+j!=0:sc.collection.objects.link(q)
            stamp(q,(x+rng.uniform(-.16,.16),y+rng.uniform(-.108,.108),0))
# Rough-edged orchard bed and aggregate in a dry illustrative soak patch, generated in memory.
leafcol=[(.11,.18,.018),(.27,.43,.041),(.47,.64,.086),(.44,.31,.04),(.128,.29,.059)]
mats=[material('Testing clover '+str(i),c)for i,c in enumerate(leafcol)]+stones
v=[];f=[];idx=[]
def folium(x,y,r,angle,h,k):
    a=math.cos(angle);b=math.sin(angle);i=len(v);w=.24*r
    v.extend([(x,y,-.005),(x+a*r*.60-b*w,y+b*r*.6+a*w,h*.51),(x+a*r*.55,y+b*r*.55,h*.73),(x+a*r*.61+b*w,y+b*r*.61-a*w,h*.53),(x+a*r,y+b*r,h)])
    f.extend([(i,i+1,i+2),(i+1,i+4,i+2),(i+2,i+4,i+3),(i+2,i+3,i)])
    idx.extend([k]*4)
for row in range(7):
    for j in range(115):
        x=rng.uniform(-7,7);y=rng.uniform(.21,2.08) if row<5 else rng.choice([-.18,-1.259,-2.31])+rng.uniform(-.072,.072)
        if abs(x)<1.19 or (3.85<x<4.9 and -2.5<y<-.9):continue
        r=rng.uniform(.035,.103);h=rng.uniform(.037,.165) if y>0 else rng.uniform(.025,.088)
        for i in range(4):folium(x,y,r*rng.uniform(.7,1.5),i*math.pi*.5+rng.uniform(-.15,.91),h*rng.uniform(.6,1),rng.randrange(0,5))
for j in range(125):
    x=rng.uniform(4.,4.79);y=rng.uniform(-1.93,-1.51);i=len(v);r=rng.uniform(.022,.079);h=rng.uniform(.013,.053)
    v.append((x,y,h))
    for n in range(6):
        a=n*math.tau/6+.2;v.append((x+r*math.cos(a),y+.83*r*math.sin(a),-.005))
        f.append((i,i+1+n,i+1+(n+1)%6))
    idx.extend([rng.randrange(5,10)]*6)
mesh=bpy.data.meshes.new('Context');mesh.from_pydata(v,[],f);mesh.update()
for m in mats:mesh.materials.append(m)
for face,k in zip(mesh.polygons,idx):face.material_index=k
p=bpy.data.objects.new('Temporary study verge',mesh);sc.collection.objects.link(p);stamp(p,(0,0,0))
sky.inputs[0].default_value=(.62,.92,1.51,1);sky.inputs[1].default_value=1.05
sc.view_settings.exposure=-.55
light((3.4,-5.4,11.1),(1,.766,.438),4.1,typ='SUN')
light((2.,-5.,5.6),(.73,.86,1),620,5)
light((-2.,3.,5.6),(1,.74,.32),930,6)
for pose in mode.split(','):
    if pose=='context':view((6.76,-7.32,3.4),(1.92,-.16,.749),None,46)
    elif pose=='visitor':view((.11,-4.71,1.60),(1.6,.05,.856),None,27)
    elif pose=='detail':view((5.36,-4.52,1.25),(2.95,-1.48,.493),None,54)
    elif pose=='pass':view((-.024,-1.75,1.60),(2.24,.45,.787),None,30)
    sc.render.filepath=str(ROOT/'renders'/f'Lane-{pose}.png')
    bpy.ops.render.render(write_still=True)
