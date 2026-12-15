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
def scaleview():
    reset();row(0,100);exterior()
    mat=diffuse('Scale study · mannequin',(.033,.114,.155));j=diffuse('Scale · joints',(.87,.42,.12))
    x=1.5;z=-.02
    pill((x,1.695,z),(.104,.135,.12),mat);rod((x,1.47,z),(x,1.62,z),.065,j)
    pill((x,1.276,z),(.214,.31,.141),mat);pill((x,.971,z),(.168,.143,.128),mat)
    for s in (-1,1):
        m1=(x+s*.197,1.443,z);m2=(x+s*.257,1.166,z+s*.068);m3=(x+s*.264,.869,z+.041+s*.093)
        for pt in (m1,m2,m3):pill(pt,(.048,.061,.055),j)
        rod(m1,m2,.052,mat);rod(m2,m3,.045,mat)
        p1=(x+s*.084,.93,z);p2=(x+s*.096,.504,z-s*.083);p3=(x+s*.109,.1,z-s*.165)
        rod(p1,p2,.077,mat);rod(p2,p3,.062,mat);pill(p2,(.071,.084,.072),j)
        pill((p3[0],.067,p3[2]+.028),(.071,.065,.142),mat)
    camera((-.12,1.74,-7.15),(1.5,1.66,0),5.5,50,False)
    do('Player-183cm',870,656,13)
def context(peer,basket,quick):
    s=reset();row(0,0)
    s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.41,.61,1,1)
    s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.62
    s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.render.threads=1
    # Dawn from the south-west, restrained fill and a hard key to read relief.
    light((-6,5,-5),4.2,.037,(1.,.77,.48),target=(1.,1.,0),sun=True)
    light((3,4,-3.5),180,4.2,(.65,.76,1.0))
    ground((.28,.254,.162,1))
    records={}
    def ref(f,at,rot=0):
        if not f.exists():print('missing reference',f);return
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.import_scene.gltf(filepath=str(f))
        items=list(bpy.context.selected_objects)
        parents=[o for o in items if not o.parent]
        anchor=bpy.data.objects.new('REF_'+f.stem,None);bpy.context.collection.objects.link(anchor)
        for o in parents:o.parent=anchor
        anchor.location=B(at);anchor.rotation_euler.z=rot
        records[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
    for sign in [-1,1]:
        ref(peer/'TRE-02_LOD0.glb',(1.5+5.15*sign,0,-1.82),.45 if sign==1 else -.72)
        ref(peer/'FLR2-01_LOD0.glb',(1.5+3.59*sign,0,-.85),sign*.4)
        ref(peer/'FLR2-02_LOD0.glb',(1.5+3.63*sign,0,-1.62),sign*.34)
    ref(basket,(.24,0,-.53),.17)
    ref(basket,(-.30,0,-.45),-1.20)
    (P/'Tests'/'context-only.json').write_text(json.dumps(records,indent=2))
    camera((3.12,1.41,-7.95),(1.5,1.68,-.25),8.0,30.75,False)
    do('Lantern-Cottage-Test' if quick else 'Lantern-Cottage',700 if quick else 1216,382 if quick else 728,5 if quick else 32)
def materialview():
    s=reset();entry();exterior()
    camera((2.36,1.06,-1.34),(1.82,1.38,.12),1.,40,False);do('Oak-Metal',830,650,28)
    camera((.55,2.22,-2.45),(1.52,2.67,.05),2.,43,False);do('Lapis-Ivory',830,650,23)
if 'scale' in args:scaleview()
if 'material' in args:materialview()
if 'context' in args:context(Path(args[args.index('context')+1]),Path(args[args.index('context')+2]),'quick' in args)
