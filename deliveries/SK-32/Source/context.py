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
from assembly import dry
def space():
    s=reset()
    s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.48,.70,.99,1.)
    s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.65
    light((-5.7,8.5,-4.5),3.05,.158,(1,.82,.64),target=(1,2,3),sun=True)
    light((-4,5.4,-1.),370,3.7,(.54,.74,1.),target=(1,3.,3))
    light((5,5,4),465,2.8,(1,.85,.7),target=(1.,2.,3))
    ground((.26,.205,.144,1));bpy.context.object.location.z=-.003
    s.cycles.sample_clamp_indirect=2.;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2
    return s
def mannequin():
    mat=diffuse('Scale study · mannequin',(.033,.114,.155));j=diffuse('Scale · joints',(.87,.42,.12))
    x=3;z=4.25
    pill((x,1.695,z),(.104,.135,.12),mat);rod((x,1.47,z),(x,1.62,z),.065,j)
    pill((x,1.276,z),(.214,.31,.141),mat);pill((x,.971,z),(.168,.143,.128),mat)
    for s in (-1,1):
        m1=(x+s*.197,1.443,z);m2=(x+s*.257,1.166,z+s*.068);m3=(x+s*.264,.869,z+.041+s*.093)
        for pt in (m1,m2,m3):pill(pt,(.048,.061,.055),j)
        rod(m1,m2,.052,mat);rod(m2,m3,.045,mat)
        p1=(x+s*.084,.93,z);p2=(x+s*.096,.504,z-s*.083);p3=(x+s*.109,.1,z-s*.165)
        rod(p1,p2,.077,mat);rod(p2,p3,.062,mat);pill(p2,(.071,.084,.072),j)
        pill((p3[0],.067,p3[2]+.028),(.071,.065,.142),mat)

def bench():
    s=space()
    groups,roots,meta=dry()
    camera((-5.8,8.22,-4.4),(3,1.63,2.55),9.4)
    s.render.resolution_x=1070;s.render.resolution_y=844
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.type=='EMPTY':o.hide_set(True)
    if not args:
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(P/'Source'/'SK-32-Bench.blend'),compress=True)
        bpy.ops.wm.open_mainfile(filepath=str(P/'Source'/'SK-32-Bench.blend'),load_ui=False)
        assert all(i.packed_file and i.size[0]>0 for i in bpy.data.images if i.type=='IMAGE')
        print("PACKED BENCH REOPENED",flush=True)
    s=bpy.context.scene
    prev=set(bpy.data.objects);mannequin()
    person=set(bpy.data.objects)-prev
    for o in person:o.location.z+=1.802
    if not args or 'hero' in args:
        do("Bench",1070,844,22)
        camera((11.,7.7,8.15),(3.,1.63,2.55),9.63)
        do("Reverse",1024,758,19)
    if not args or 'detail' in args:
        camera((1.5,1.752,.15),(1.5,1.75,2.95),lens=21,ortho=False)
        do("First",944,620,22)
        for o in person:o.hide_render=True
        camera((3.39,3.01,3.37),(1.15,2.4,5.025),lens=42,ortho=False)
        do("Rail",814,610,22)
    for o in person:o.hide_render=True
    if not args or 'plan' in args:
        camera((3,12,2.1),(3,0,2.1),7.6)
        s.camera.rotation_euler=(0,0,0)
        do("Plan",1064,924,19)
if __name__=='__main__':bench()
