"""Independent neutral proof stand. All non-plant geometry is for scale only."""
from pathlib import Path
import sys,os,math,json
sys.path.insert(0,str(Path.cwd()/'Source'))
from inspect_blender import *
from bank import placements,ANGLE,BREAK,foot,WATER,WET,height,LENGTH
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
    def p(x,y,z):return (x-.18,y-10.16,z)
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
floor((.53,.54,.467)).location.z=-1.95
slab((0,0,-.069),(2,LENGTH,.138),path)
for side in (-1,1):
    slab((side*(1+BREAK)*.5,0,-.069),(BREAK-1,LENGTH,.138),shade)
    slab((side*1.014,0,.002),(.032,LENGTH,.004),chalk)
    w=11.32 if side<0 else 4.3;h=.145
    # Top face z = -(x-sign(x)*BREAK)*tan(angle).
    slab((side*(BREAK+.5*w)-.5*h*sin(angle),0,-side*.5*w*tan(angle)-.5*h*cos(angle)),(w/cos(angle),LENGTH,h),bank,angle)
    for k in range(-17,18):
        slab((side*(1.05 if k%2 else 1.09),k,.003),(.10 if k%2 else .18,.025,.006),chalk)
        slab((side*3,k,height(side*3)+.005),(.045,.61,.009),metal,angle)
water=material('water',(.043,.25,.31))
nt=water.node_tree;s=nt.nodes.get('Principled BSDF')
s.inputs['Roughness'].default_value=.235;s.inputs['IOR'].default_value=1.33
if 'Coat Weight' in s.inputs:s.inputs['Coat Weight'].default_value=.46
coord=nt.nodes.new('ShaderNodeTexCoord');mapping=nt.nodes.new('ShaderNodeMapping')
mapping.inputs['Scale'].default_value=(.65,3.12,1.)
nt.links.new(coord.outputs['Generated'],mapping.inputs[0])
noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=35;noise.inputs['Detail'].default_value=1.7
nt.links.new(mapping.outputs[0],noise.inputs[0])
b=nt.nodes.new('ShaderNodeBump');b.inputs['Distance'].default_value=.058;b.inputs['Strength'].default_value=.28
nt.links.new(noise.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],s.inputs['Normal'])
depth=nt.nodes.new('ShaderNodeValToRGB');depth.color_ramp.elements[0].color=(.112,.413,.344,1);depth.color_ramp.elements[1].color=(.021,.136,.206,1)
sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(coord.outputs['Generated'],sep.inputs[0]);nt.links.new(sep.outputs[0],depth.inputs[0]);nt.links.new(depth.outputs[0],s.inputs['Base Color'])
slab((WET+4.5,0,WATER-.036),(9.03,LENGTH,.072),water)
scale_study()
cache={}
for name,lod,x,y,q in placements():
    key=(name,lod)
    if key not in cache:
        o=load(name,lod);cache[key]=o.data.copy()
    else:
        me=cache[key].copy();o=D.objects.new(name+'_LOD'+str(lod),me);sc.collection.objects.link(o)
    o['contactRows']=[v.index for v in o.data.vertices if abs(v.co.z)<1e-6]
    o.location=(x,y,height(x));o.rotation_mode='XYZ';o.rotation_euler=(0,0,0)
    from mathutils import Matrix
    yaw=Matrix.Rotation(q,3,'Z');tilt=Matrix.Rotation(angle,3,'Y')
    for v in o.data.vertices:
        pos=yaw@v.co
        if name.startswith('TRE'):pos.z=foot(pos.x,pos.z,angle)
        else:pos=tilt@pos
        v.co=pos
    o.data.update()
bpy.context.view_layer.update()
lens=int(os.environ.get('RES',1040))
cam=camera(sc,(3.2,-30,16.5),(0,-4.14,4.97),23.9)
for view in sys.argv[sys.argv.index('--')+1:]:
    if view=='cross':
        cam.data.type='ORTHO';cam.data.ortho_scale=47.
        cam.location=(36,-23,22);point(cam,(0,0,3.))
        render(sc,'Bank_Transect',lens,int(lens*.673))
    if view=='trail':
        cam.data.type='PERSP';cam.data.lens=20
        cam.location=(.45,-16.95,1.62);point(cam,(-1.45,-5.1,3.11))
        render(sc,'Bank_Eye',lens,int(lens*.65))
    if view=='margin':
        cam.data.type='PERSP';cam.data.lens=57
        cam.location=(1.90,-14.79,.69);point(cam,(4.56,-12.15,.078))
        render(sc,'Bank_Margin',lens,int(lens*.78))
    if view=='root':
        cam.data.type='PERSP';cam.data.lens=32
        cam.location=(-1.38,-15.2,1.62);point(cam,(-7.8,-11.39,4.76))
        render(sc,'Bank_Root',lens,int(lens*.78))
    if view=='walk':
        cam.data.type='PERSP';cam.data.lens=22
        for i,d in enumerate([-9.21,-3.11,5.82]):
            cam.location=(.35,d,1.62);point(cam,((3.53,-.54,-2.04)[i],d+7.5 if i!=2 else d-7.5,(1.14,2.44,2.2)[i]))
            render(sc,'Bank_Walk'+str(i+1),744,460)
