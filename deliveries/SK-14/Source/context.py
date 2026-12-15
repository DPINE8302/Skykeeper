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
from assembly import build,E
def space():
    s=reset()
    s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.48,.70,.99,1.)
    s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.65
    light((-5.7,8.5,-4.5),3.05,.158,(1,.82,.64),target=(1,2,3),sun=True)
    light((-4,5.4,-1.),370,3.7,(.54,.74,1.),target=(1,3.,3))
    light((5,5,4),465,2.8,(1,.85,.7),target=(1.,2.,3))
    ground((.26,.205,.144,1));bpy.context.object.location.z=-.183
    s.cycles.sample_clamp_indirect=2.;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2
    return s
def mannequin():
    mat=diffuse('Scale study · mannequin',(.033,.114,.155));j=diffuse('Scale · joints',(.87,.42,.12))
    x=1.5;z=.42
    pill((x,1.695,z),(.104,.135,.12),mat);rod((x,1.47,z),(x,1.62,z),.065,j)
    pill((x,1.276,z),(.214,.31,.141),mat);pill((x,.971,z),(.168,.143,.128),mat)
    for s in (-1,1):
        m1=(x+s*.197,1.443,z);m2=(x+s*.257,1.166,z+s*.068);m3=(x+s*.264,.869,z+.041+s*.093)
        for pt in (m1,m2,m3):pill(pt,(.048,.061,.055),j)
        rod(m1,m2,.052,mat);rod(m2,m3,.045,mat)
        p1=(x+s*.084,.93,z);p2=(x+s*.096,.504,z-s*.083);p3=(x+s*.109,.1,z-s*.165)
        rod(p1,p2,.077,mat);rod(p2,p3,.062,mat);pill(p2,(.071,.084,.072),j)
        pill((p3[0],.067,p3[2]+.028),(.071,.065,.142),mat)

def dry():
    s=space();bpy.context.preferences.filepaths.save_version=0
    build()
    bpy.context.object.select_set(False)
    for o in bpy.data.objects:
        if o.name.startswith("Plane"):o.location.z=E-.004
        if o.type=='EMPTY':o.hide_set(True)
    bpy.ops.object.select_all(action='DESELECT')
    camera((-6.75,8.24,-4.13),(.92,4.095,3.0),8.4,49,False)
    s.render.resolution_x=1280;s.render.resolution_y=750
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(P/'Source'/'SK-14-Fit.blend'),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(P/'Source'/'SK-14-Fit.blend'),load_ui=False)
    assert all(i.size[0]>0 and i.packed_file and i.has_data for i in bpy.data.images if i.type=='IMAGE')
    assert all(not o.name.startswith(('WAL-','WIN-','FLR-','DOR-')) for o in bpy.data.objects)
    do("Fit",1024,607,22)
    camera((-2.32,5.31,2.57),(-.12,4.853,2.99),2.1,61,False)
    do("Crown",728,499,26)
    camera((2.96,4.30,-1.24),(1.86,3.87,.28),2.,60,False)
    do("Eave",728,499,18)
    s=space();build(lift=.8)
    camera((-7.7,9.7,-3.74),(.6,4.71,3.0),8.84)
    do("Exploded",872,582,15)
def consumer(peers):
    s=space();build(peers=peers,open_door=False)
    camera((-8.82,6.76,-4.22),(.43,2.54,2.64),8.6,40,False)
    do("Orchard-Section",1092,812,28)
    s=space();build(peers=peers,open_door=True);mannequin()
    camera((10,2.55,3.0),(0,2.55,3.0),7.30)
    do("Human",892,722,17)
if 'roof' in args:dry()
if 'consumer' in args:consumer([Path(s) for s in args[args.index('consumer')+1:][:2]])

