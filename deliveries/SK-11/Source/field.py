"""Independent neutral proof stand. All non-plant geometry is for scale only."""
from pathlib import Path
import sys,os,math,json
sys.path.insert(0,str(Path.cwd()/'Source'))
from inspect_blender import *
from bank import placements,ANGLE,BREAK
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
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.scale=sz;o.rotation_euler[1]=ang;o.data.materials.append(m)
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
    def p(x,y,z):return (x-.18,y-.18,z)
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
angle=radians(ANGLE)
floor((.53,.54,.467)).location.z=-1.12
slab((0,0,-.069),(2,17.2,.138),path)
for side in (-1,1):
    slab((side*(1+BREAK)*.5,0,-.069),(BREAK-1,17.2,.138),shade)
    slab((side*1.014,0,.002),(.032,17.2,.004),chalk)
    # Exact slope intersection at X=BREAK.
    w=3.21;h=.145
    slab((side*(BREAK+.5*w+.5*h*sin(angle)),0,.5*w*tan(angle)-.5*h*cos(angle)),(w/cos(angle),17.2,h),bank,-side*angle)
    for k in range(-8,9):
        slab((side*(1.05 if k%2 else 1.09),k,.003),(.1 if k%2 else .18,.025,.006),chalk)
        # Orange = end of 2 m critical buffer, not the lane edge.
        slab((side*3,k,(3-BREAK)*tan(angle)+.005),(.045,.61,.009),metal,-side*angle)
scale_study()
cache={}
for name,lod,x,y in placements():
    if (name,lod) not in cache:
        o=load(name,lod);cache[(name,lod)]=o
    else:
        o=cache[(name,lod)].copy();sc.collection.objects.link(o)
    o.location=(x,y,(abs(x)-BREAK)*tan(angle))
    o.rotation_mode='XYZ';o.rotation_euler=(angle,0,-math.copysign(pi/2,x))
bpy.context.view_layer.update()
lens=int(os.environ.get('RES',1100))
cam=camera(sc,(2.9,-18,7.60),(0,-1.55,.61),12.96)
for view in sys.argv[sys.argv.index('--')+1:]:
    if view=='cross':
        render(sc,'C1_Transect',lens,int(lens*.556))
    if view=='trail':
        cam.data.type='PERSP';cam.data.lens=31
        cam.location=(.29,-6.85,1.62);point(cam,(1.56,.04,.82))
        render(sc,'C1_Eye',lens,int(lens*.567))
    if view=='margin':
        cam.data.type='PERSP';cam.data.lens=46
        cam.location=(.935,-6.17,1.45);point(cam,(3.83,-5.05,.81))
        render(sc,'C1_Margin',lens,int(lens*.575))
