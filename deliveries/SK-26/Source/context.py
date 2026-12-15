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
from section import build,E
def space():
    s=reset()
    s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.48,.70,.99,1.)
    s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.65
    light((-5.7,8.5,-4.5),3.05,.158,(1,.82,.64),target=(1,2,3),sun=True)
    light((-4,5.4,-1.),370,3.7,(.54,.74,1.),target=(1,3.,3))
    light((5,5,4),465,2.8,(1,.85,.7),target=(1.,2.,3))
    ground((.26,.205,.144,1));bpy.context.object.location.z=-.305
    s.cycles.sample_clamp_indirect=2.;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2
    return s
def mannequin():
    mat=diffuse('Scale study · mannequin',(.033,.114,.155));j=diffuse('Scale · joints',(.87,.42,.12))
    x=1.5;z=1.53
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
    bpy.context.object.location.z=-.08
    def put(id,at,yaw=0,pitch=0,blind=True):
        root=load(id)
        root.location=B(at);root.rotation_mode='XYZ';root.rotation_euler=(math.radians(pitch),0,math.radians(yaw))
        if not blind:
            p=next(o for o in root.children if o.name.startswith('OPT_BlindSlots'))
            for o in tuple(p.children_recursive):bpy.data.objects.remove(o,do_unlink=True)
            bpy.data.objects.remove(p,do_unlink=True)
    put('TRM-02',(0,0,0),blind=False);put('TRM-02',(3,0,0))
    for x in [.75,2.25]:put('TRS-02',(x,.235,.112),0,-math.degrees(math.atan(1.35/2.888)))
    camera((6.65,3.47,-4.74),(2.66,.678,.93),7.82)
    s.render.resolution_x=1024;s.render.resolution_y=613
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.type=='EMPTY':o.hide_set(True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(P/'Source'/'SK-26-Bench.blend'),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(P/'Source'/'SK-26-Bench.blend'),load_ui=False)
    assert len([o for o in bpy.data.objects if o.name.startswith('OPT_BlindSlots')])==1
    assert all(i.packed_file and i.size[0]>0 for i in bpy.data.images if i.type=='IMAGE')
    print("PACKED BENCH REOPENED",flush=True)
    do("Bench",997,609,18)
    if "frame" in args:return
    camera((2.97,.98,-.77),(2.245,.18,-.017),1.16)
    do("Shoulder",727,520,22)
    camera((3.45,.48,-1.04),(3.,.11,-.14),1.12)
    do("Join",727,520,19)
def draw(peers):
    s=space()
    groups,man=build(0,peers,True)
    mannequin()
    camera((11,2.55,3.0),(0,2.55,3.0),7.58)
    if 'wide' not in args:do("Human",935,761,18)
    camera((-6.9,6.47,-5.32),(.68,2.44,2.73),9.48)
    do("Eaves",1024,833,22)
    if "wide" in args:return
    # Deliberate disassembly for inspection: remove the upward section of clay only.
    for k,oo in groups.items():
        if k.startswith(('run.','ridge','gable.','verge.')):
            for o in oo:o.hide_render=True
    camera((6.91,7.93,-2.92),(1.45,3.75,2.97),7.47)
    do("Cut",996,617,19)
    camera((3.54,4.41,1.79),(2.2,5.02,2.85),1.1)
    do("Crest",733,515,16)
if __name__=='__main__':
    if 'bench' in args:bench()
    if 'draw' in args:draw([Path(s).resolve() for s in args[args.index('draw')+1:]])

