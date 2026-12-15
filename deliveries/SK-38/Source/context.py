"""Studio-only views, loaded from the shipped GLBs. Peer models are never exported."""
import sys,random,math,bpy,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def diffuse(name,col):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1)
    p.inputs['Roughness'].default_value=.77;return m
def pill(centre,scale,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=B(centre))
    o=bpy.context.object;o.scale=(scale[0],scale[2],scale[1]);o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=True
def rod(a,b,r,m):
    delta=B(b)-B(a);mid=(B(a)+B(b))/2
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=delta.length,location=mid)
    o=bpy.context.object;o.rotation_euler=delta.to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
from rig import align,drive
def space():
    s=reset()
    s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.48,.70,.99,1.)
    s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.65
    light((-5.7,8.5,-4.5),3.05,.158,(1,.82,.64),target=(1,2,3),sun=True)
    light((-4,5.4,-1.),370,3.7,(.54,.74,1.),target=(1,3.,3))
    light((5,5,4),465,2.8,(1,.85,.7),target=(1.,2.,3))
    ground((.30,.249,.202,1));bpy.context.object.location.z=-.003
    s.cycles.sample_clamp_indirect=2.;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2
    return s
def mannequin():
    mat=diffuse('Scale study · mannequin',(.033,.114,.155));j=diffuse('Scale · joints',(.87,.42,.12))
    x=1.5;z=-.12
    pill((x,1.695,z),(.104,.135,.12),mat);rod((x,1.47,z),(x,1.62,z),.065,j)
    pill((x,1.276,z),(.214,.31,.141),mat);pill((x,.971,z),(.168,.143,.128),mat)
    for s in (-1,1):
        m1=(x+s*.197,1.443,z);m2=(x+s*.257,1.166,z+s*.068);m3=(x+s*.264,.869,z+.041+s*.093)
        for pt in (m1,m2,m3):pill(pt,(.048,.061,.055),j)
        rod(m1,m2,.052,mat);rod(m2,m3,.045,mat)
        p1=(x+s*.084,.93,z);p2=(x+s*.096,.504,z-s*.083);p3=(x+s*.109,.1,z-s*.165)
        rod(p1,p2,.077,mat);rod(p2,p3,.062,mat);pill(p2,(.071,.084,.072),j)
        pill((p3[0],.067,p3[2]+.028),(.071,.065,.142),mat)

def family(name,wall):
    twin=name=='DOR-02'
    s=space();align(name,wall);drive(name);s.frame_set(1)
    s.view_settings.exposure=-.27
    light((2.,3.8,4.04),643,3.4,(1,.78,.55),target=(1.5,1.27,0))
    if 'context' in args:
        camera((-.52 if twin else .61,1.82,-5.23 if twin else -7.12),(1.5 if twin else 2.62,1.67,0),lens=48 if twin else 42,ortho=False)
        do(name+'-Closed',904 if twin else 1088,853 if twin else 697,22)
        s.frame_set(49)
        camera((3.58 if twin else 4.72,2.64,5.7 if twin else 6.43),(1.50 if twin else 2.32,1.52,.21),lens=51 if twin else 43,ortho=False)
        do(name+'-Travel',889 if twin else 1037,754 if twin else 704,21)
        s.frame_set(85);old=set(bpy.data.objects);mannequin()
        camera((-.71 if twin else 1.,2.,-5.82 if twin else -6.77),(1.50 if twin else 2.5,1.65,0),lens=49 if twin else 38,ortho=False)
        do(name+'-Scale',935 if twin else 1102,746 if twin else 700,20)
        for o in set(bpy.data.objects)-old:o.hide_render=True
    if 'details' in args:
        s.frame_set(1)
        camera((1.27,1.52,-1.12) if twin else (1.5,2.28,1.50),(1.5,1.12,.19) if twin else (.95,2.418,.25),lens=67 if twin else 62,ortho=False)
        do(name+'-Grip',788,583,24)
        camera((1.97,1.058,1.15) if twin else (.38,1.24,1.33),(1.43,.869,.25) if twin else (.82,.955,.25),lens=66 if twin else 62,ortho=False)
        do(name+'-Bolt',785,537,23)
if __name__=='__main__':
    for k in ['DOR-02','DOR-03']:
        if 'one' not in args or k in args:family(k,Path(args[-1]).resolve())
