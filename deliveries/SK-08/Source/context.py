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
def bay(x,angle=0):
    load('WAL-03',x=x)
    r=load('WIN-01',x=x+1.5);r.location.z=.85
    for p in r.children:
        if p.name.startswith('Pivot_'):
            p.rotation_mode='XYZ';p.rotation_euler.z=math.radians((1 if p.name.startswith('Pivot_L') else -1)*angle)
    bpy.context.view_layer.update()
def repeat(xs,zs):
    for x in xs:
        for z in zs:
            load('FLR-01',x=x).location.y=-z
def fit():
    s=reset();bpy.context.preferences.filepaths.save_version=0;bay(0);repeat([0],[-3,0])
    exterior();bpy.context.object.location.z=-.19
    s.render.fps=24;s.frame_start=1;s.frame_end=120
    s.render.resolution_x=1280;s.render.resolution_y=720
    camera((3.59,2.35,-4.6),(1.49,1.69,0.),7.2,47,False)
    p=[bpy.data.objects['Pivot_'+u] for u in 'LR']
    for o,d in zip(p,[1,-1]):
        for f,a in [(1,0),(10,0),(48,142),(70,142),(108,0),(120,0)]:
            o.rotation_euler.z=math.radians(d*a);o.keyframe_insert(data_path='rotation_euler',index=2,frame=f)
        for fc in o.animation_data.action.fcurves:
            for t in fc.keyframe_points:t.interpolation='BEZIER';t.handle_left_type='AUTO_CLAMPED';t.handle_right_type='AUTO_CLAMPED'
    for f,label in [(1,'SHUT'),(10,'OPENING'),(48,'CLEAR'),(70,'CLOSING'),(108,'SHUT')]:s.timeline_markers.new(label,frame=f)
    C=bpy.data.collections.new('QA • collider boxes (toggle to inspect)');s.collection.children.link(C)
    for ob in list(bpy.data.objects):
        if ob.type!='EMPTY':continue
        ob.hide_set(True)
        if not ob.name.startswith(('COL_','TRG_')):continue
        size=ob['size_xyz']
        bpy.ops.mesh.primitive_cube_add(size=1)
        box=bpy.context.object;box.name='QA_'+ob.name
        for co in list(box.users_collection):co.objects.unlink(box)
        C.objects.link(box);box.parent=ob.parent;box.location=ob.location.copy()
        box.scale.x=size[0];box.scale.y=size[2];box.scale.z=size[1]
        box.hide_render=True;box.display_type='WIRE'
        box.color=(.3,.8,1.,1.)
    C.hide_viewport=True;C.hide_render=True
    s.frame_set(1);bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(P/'Source'/'SK-08-Fit.blend'),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(P/'Source'/'SK-08-Fit.blend'),load_ui=False)
    s=bpy.context.scene
    fchecks=[]
    
    for f in range(1,121):
        s.frame_set(f)
        a,b=[round(math.degrees(bpy.data.objects['Pivot_'+u].rotation_euler.z),4) for u in 'LR']
        assert 0<=a<=142 and a==-b
        if f in [1,10,29,48,70,89,108,120]:fchecks.append([f,a,b])
    assert fchecks[3][1]==142 and fchecks[-1][1]==0
    (P/'Tests'/'mechanism.json').write_text(json.dumps({'fps':24,'frames_checked':120,'keyframes_frame_left_right':fchecks},indent=2))
    if 'assembly-only' in args:return
    camera((1.50,1.79,-8.),(1.5,1.76,0),3.83,55,True)
    for f,name in [(1,'Shut'),(48,'Open')]:
        s.frame_set(f);do(name,675,790,16)
    s.frame_set(29)
    camera((-.22,1.98,-1.65),(.848,1.667,-.105),1.,47,False);do('Quarter',728,592,23)
    s.frame_set(48);camera((2.34,2.52,-1.36),(1.52,2.21,-.07),1.,42,False);do('Glazing',728,592,29)
def floor_detail():
    s=reset();repeat([0,3],[0,3]);studio()
    bpy.context.object.location.z=-.19
    camera((4.77,3.82,.87),(3,-.08,3),5.81,47,False)
    do('Floor-Join',812,627,20)
def controlled(models,angle):
    records={}
    def obtain(id,at):
        f=models/(id+'_LOD0.glb')
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.import_scene.gltf(filepath=str(f))
        records[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
        r=next(o for o in bpy.context.selected_objects if not o.parent);r.location=B(at)
    obtain('WAL-02',(0,0,0));obtain('DOR-01',(.667,0,-.248))
    h=bpy.data.objects['Hinge_Y'];h.rotation_mode='XYZ'
    if angle:bpy.data.objects['Latch_X'].location.x-=.133
    h.rotation_euler.z=-math.radians(angle)
    bay(-3,142);bay(3,0)
    repeat([-3,0,3],[-3,0])
    bpy.context.view_layer.update()
    return records
def scaleview(models):
    reset();controlled(models,100);exterior();bpy.context.object.location.z=-.19
    mat=diffuse('Scale study · mannequin',(.033,.114,.155));j=diffuse('Scale · joints',(.87,.42,.12))
    x=1.5;z=-.42
    pill((x,1.695,z),(.104,.135,.12),mat);rod((x,1.47,z),(x,1.62,z),.065,j)
    pill((x,1.276,z),(.214,.31,.141),mat);pill((x,.971,z),(.168,.143,.128),mat)
    for s in (-1,1):
        m1=(x+s*.197,1.443,z);m2=(x+s*.257,1.166,z+s*.068);m3=(x+s*.264,.869,z+.041+s*.093)
        for pt in (m1,m2,m3):pill(pt,(.048,.061,.055),j)
        rod(m1,m2,.052,mat);rod(m2,m3,.045,mat)
        p1=(x+s*.084,.93,z);p2=(x+s*.096,.504,z-s*.083);p3=(x+s*.109,.1,z-s*.165)
        rod(p1,p2,.077,mat);rod(p2,p3,.062,mat);pill(p2,(.071,.084,.072),j)
        pill((p3[0],.067,p3[2]+.028),(.071,.065,.142),mat)
    camera((2.50,2.1,-8.5),(1.5,1.66,0),5.5,48,False)
    do('Player-183cm',870,656,13)
def context(models,peer,basket,quick):
    s=reset();records=controlled(models,0)
    s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.41,.61,1,1)
    s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.62
    s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.render.threads=2
    # Dawn from the south-west, restrained fill and a hard key to read relief.
    light((-6,5,-5),4.2,.037,(1.,.77,.48),target=(1.,1.,0),sun=True)
    light((3,4,-3.5),180,4.2,(.65,.76,1.0))
    ground((.28,.254,.162,1))
    bpy.context.object.location.z=-.19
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
        ref(peer/'TRE-02_LOD0.glb',(1.5+5.90*sign,-.19,-1.82),.45 if sign==1 else -.72)
        ref(peer/'FLR2-01_LOD0.glb',(1.5+3.59*sign,0,-.98),sign*.4)
        ref(peer/'FLR2-02_LOD0.glb',(1.5+3.63*sign,0,-1.62),sign*.34)
    ref(basket,(.24,0,-1.43),.17)
    ref(basket,(-.30,0,-1.27),-1.20)
    (P/'Tests'/'context-only.json').write_text(json.dumps(records,indent=2))
    camera((-.73,2.03,-8.91),(1.5,1.49,-.34),8.0,36.75,False)
    do('Orchard-Fit-Test' if quick else 'Orchard-Fit',706 if quick else 1316,392 if quick else 790,5 if quick else 42)
if 'fit' in args:fit()
if 'floor' in args:floor_detail()
if 'scale' in args:scaleview(Path(args[args.index('scale')+1]))
if 'context' in args:context(*[Path(p) for p in args[args.index('context')+1:][:3]],'quick' in args)
