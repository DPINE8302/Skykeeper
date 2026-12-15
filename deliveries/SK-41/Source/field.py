"""Independent neutral proof stand. All non-plant geometry is for scale only."""
from pathlib import Path
import sys,os,math,json
sys.path.insert(0,str(Path.cwd()/'Source'))
from inspect_blender import *
from mount import *
from math import tan,sin,cos
sc=reset();light()
sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=0
for ob in bpy.data.objects:
    if ob.type=='LIGHT' and ob.name=='Afternoon':ob.data.angle=.21
def material(name,color):
    m=D.materials.new('Guide • '+name);m.use_nodes=True
    s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*color,1);s.inputs['Roughness'].default_value=.82
    return m
path=material('path',(.58,.43,.24));chalk=material('chalk',(.98,.87,.65));shade=material('shoulder',(.33,.36,.205))
bank=material('bank',(.295,.32,.175));teal=material('gauge',(.014,.083,.088));metal=material('eye line',(.90,.48,.095))
for m in [path,shade,bank]:
    nt=m.node_tree
    n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=16;n.inputs['Detail'].default_value=3
    s=nt.nodes.get('Principled BSDF')
    r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=tuple(v*.67 for v in s.inputs['Base Color'].default_value[:3])+(1,)
    r.color_ramp.elements[1].color=tuple(v*1.22 for v in s.inputs['Base Color'].default_value[:3])+(1,)
    nt.links.new(n.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],s.inputs['Base Color'])
    n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=400;n.inputs['Detail'].default_value=2
    b=nt.nodes.new('ShaderNodeBump');b.inputs['Distance'].default_value=.008;b.inputs['Strength'].default_value=.26
    nt.links.new(n.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],s.inputs['Normal'])
def slab(loc,sz,m,ang=0):
    me=D.meshes.get('Rig cube '+m.name)
    if me is None:
        me=D.meshes.new('Rig cube '+m.name)
        me.from_pydata([(x-.5,y-.5,z-.5) for z in range(2) for y in range(2) for x in range(2)],[],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)])
        me.update();me.materials.append(m)
    o=D.objects.new('Bench',me);sc.collection.objects.link(o)
    o.location=loc;o.scale=sz;o.rotation_euler[1]=ang
    return o
def pin(a,b,r,m):
    a=Vector(a);b=Vector(b);d=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=r,depth=d.length,location=(a+b)*.5)
    o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
def sphere(loc,size,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18,ring_count=10,radius=1,location=loc);o=bpy.context.object
    o.scale=size;o.data.materials.append(m)
    for f in o.data.polygons:f.use_smooth=True
# 1.8 m scale mannequin. Not a commissioned model.
def scale_study():
    def p(x,y,z):return (x-.18,y-1.92,z)
    for s in (-1,1):
        pin(p(.084*s,0,.87),p(.112*s,.06*s,.51),.079,teal)
        pin(p(.112*s,.06*s,.505),p(.132*s,.155*s,.083),.057,teal)
        sphere(p(.112*s,.06*s,.51),(.073,.073,.071),teal)
        sphere(p(.132*s,.155*s+.04,.056),(.074,.135,.056),teal)
        pin(p(.196*s,0,1.39),p(.252*s,-.103*s,1.133),.062,teal)
        pin(p(.252*s,-.103*s,1.133),p(.267*s,-.19*s+.08,.89),.048,teal)
        sphere(p(.195*s,0,1.39),(.075,.09,.075),teal)
        sphere(p(.267*s,-.19*s+.084,.863),(.049,.066,.084),teal)
    sphere(p(0,0,.92),(.185,.122,.18),teal)
    sphere(p(0,0,1.237),(.209,.129,.309),teal)
    pin(p(0,0,1.44),p(0,0,1.599),.076,teal)
    sphere(p(0,0,1.662),(.106,.121,.138),teal)
    sphere(p(0,.0,1.505),(.14,.105,.045),metal)
    pin(p(-.52,0,0),p(-.52,0,1.80),.009,teal)
    for i in range(10):
        h=.2*i
        pin(p(-.58,0,h),p(-.45,0,h),.008,teal)
    pin(p(-.66,0,1.62),p(-.38,0,1.62),.013,metal)
# Self-contained neutral stand, not a new building.
mortar=material('grout',(.29,.238,.167))
stone=[material('wall',(.58*k,.47*k,.351*k)) for k in [.84,.95,.98,.91,.865]]
plaster=material('paving',(.449,.433,.368));ash=material('lintel',(.365,.229,.119))
floor((.53,.54,.467)).location.z=-1.3
import random
r=random.Random(4107)
walls=[];beds=[];plants=[]
for lod,o,degrees in BAYS:
    slab((o,-2,-.108),(2,16,.216),path)
    for side in (-1,1):
        slab((o+side*(BED+1)/2,-2,-.108),(BED-1,16,.216),plaster)
        slab((o+side*1.018,-2,.003),(.036,16,.006),chalk)
        for j in range(8):
            slab((o+side*1.092,-j,.004),(.114,.015,.008),chalk)
    for sid,name in [(-1,'FLR2-07'),(1,'FLR2-08')]:
        back=POS[name][1]
        h=.205;angle=radians(degrees)
        yy=-.56
        obj=slab((o+sid*(BED+7.5)/2,yy+.5*h*sin(angle),(yy+back)*tan(angle)-.5*h*cos(angle)),(7.5-BED,1.68/cos(angle),h),bank)
        obj.rotation_euler[0]=angle;beds.append(obj)
        slab((o+sid*(BED+7.5)/2,-5.862,-.691),(7.5-BED,8.278,.434),shade)
    # A continuous opening through all courses at every designated aperture.
    for a,b,bottom,top in [(-7.5,-3.1,-.6,3.5),(-1.9,-.75,-.6,3.5),(.75,1.9,-.6,3.5),(3.1,7.5,-.6,3.5),(-.75,.75,2.4,3.5),(-3.1,-1.9,2.2,3.5),(-3.1,-1.9,0,1),(1.9,3.1,2.2,3.5),(1.9,3.1,0,1)]:
        walls.append(slab((o+(a+b)/2,.225,(bottom+top)/2),(b-a,.35,top-bottom),mortar))
        for j in range(-1,8):
            center=j*.5;bot=max(bottom,center-.03);cap=min(top,center+.03)
            if cap>bot:
                ob=slab((o+(a+b)/2,.032,(bot+cap)/2),(b-a,.064,cap-bot),mortar)
                ob.name='Mortar bed';walls.append(ob)
            bot=max(bottom,center+.03);cap=min(top,center+.47)
            if cap-bot>.005:
                start=a
                while b-start>.014:
                    end=min(b,start+r.uniform(.61,1.105))
                    if b-end<.27:end=b
                    ob=slab((o+(start+end)/2,.035,(bot+cap)/2),(end-start-.012,.061,cap-bot-.004),r.choice(stone))
                    walls.append(ob);start=end
    # Recessed bridging and sill strips inside opening boundaries.
    for x,z,w in [(0,2.502,2.),(-2.5,2.283,1.6),(2.5,2.283,1.6),(-2.5,.91,1.53),(2.5,.91,1.53)]:
        walls.append(slab((o+x,.005,z),(w,.23,.155),ash))
    walls.append(slab((o,0.166,3.6),(14.999,.59,.20),ash))
for name,lod,x,y,angle in placements():
    ob=load(name,lod);ob.location=(x,y,0)
    for v in ob.data.vertices:v.co.z=foot(v.co.y,v.co.z,angle)
    ob.data.update()
    plants.append(ob)
bpy.context.view_layer.update()
if 'CHECK' in sys.argv:
    import surface_check
    surface_check.run(plants,beds,walls)
if 'CHECK_ONLY' in sys.argv:sys.exit(0)
scale_study()
cam=camera(sc,(.35,-8.71,1.62),(.39,0,1.58),None)
frames=sys.argv[sys.argv.index('--')+1:]
lens=int(os.environ.get('RES',1110))
for view in frames:
    cam.data.type='PERSP'
    if view=='trail':
        cam.data.lens=22.3
        render(sc,'C1_Eye',lens,int(lens*.474))
    if view=='margin':
        cam.data.lens=32;cam.location=(3.56,-4.59,1.62);point(cam,(5.,-.36,1.5))
        render(sc,'C1_Margin',lens,int(lens*.78))
    if view=='root':
        cam.data.lens=36;cam.location=(-3.22,-4.72,1.62);point(cam,(-4.78,-.22,1.63))
        render(sc,'C1_Root',lens,int(lens*.78))
    if view=='plan':
        cam.data.type='ORTHO';cam.data.ortho_scale=47.7
        cam.location=(10.7,-43.1,29.6);point(cam,(0,-1.9,.45))
        render(sc,'C1_Transect',int(lens*1.32),int(lens*.62))
for ob in bpy.data.objects:
    if ob.type=='MESH' and ob not in plants and ob not in beds and ob not in walls and ob.data.materials and ob.data.materials[0] in [teal,metal]:ob.hide_render=True
if 'walk' in frames:
    cam.data.type='PERSP';cam.data.lens=21
    for i,dist in enumerate([-7.2,-4.61,-2.7]):
        cam.location=(.15,dist,1.62);point(cam,((-.14,-4.75,5.12)[i],0,(1.54,1.73,1.98)[i]))
        render(sc,'C1_Walk'+str(i+1),784,488)

