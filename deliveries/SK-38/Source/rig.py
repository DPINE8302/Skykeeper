"""Mount on either WAL-02/SOCKET_Hinge. Self-contained isolated rigs and optional peer-wall reviews."""
import sys,bpy,math,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def open_model(file):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(file))
    items=list(bpy.context.selected_objects)
    return next(o for o in items if not o.parent)
def align(name,wall_dir):
    w=open_model(wall_dir/'WAL-02_LOD0.glb')
    if name=='DOR-03':
        b=open_model(wall_dir/'WAL-01_LOD0.glb');b.location=B((3,0,0))
    socket=bpy.data.objects['SOCKET_Hinge']
    bpy.context.view_layer.update()
    root=open_model(P/'Models'/(name+'_LOD0.glb'))
    root.location=socket.matrix_world.translation
    assert (root.location-B((.667,0,.248))).length<.00001
    return root
def drive(name):
    twin=name=='DOR-02'
    obs=bpy.data.objects
    def put(tag,prop,axis,start,target,end,close,lock):
        o=obs[tag];o.rotation_mode='XYZ'
        for frame,val in [(1,0),(start,0),(end,target),(close,target),(lock,0),(168,0)]:
            getattr(o,prop)[axis]=val;o.keyframe_insert(data_path=prop,index=axis,frame=frame)
    put('Latch_X','location',0,4,-.138 if twin else .111,20,147,163)
    if twin:
        put('Hinge_L_Y','rotation_euler',2,23,-math.radians(100),66,105,144)
        put('Hinge_R_Y','rotation_euler',2,25,math.radians(100),68,103,142)
    else:
        put('Slide_X','location',0,23,1.532,68,103,144)
        # Blender Y is -Z in Atlas space: wheel turns negative local Z (positive Blender Y).
        for c in ['A','B']:put('Wheel_'+c+'_Z','rotation_euler',1,23,1.532/.0625,68,103,144)
    for a in bpy.data.actions:
        for fc in a.fcurves:
            for p in fc.keyframe_points:
                p.interpolation='BEZIER';p.handle_left_type='AUTO_CLAMPED';p.handle_right_type='AUTO_CLAMPED'
    s=bpy.context.scene;s.frame_start=1;s.frame_end=168;s.render.fps=24;s.frame_set(1)
    for x,t in [(4,'Release'),(23,'Travel'),(68,'Pass only when clear'),(103,'Close if clear'),(147,'Engage')]:s.timeline_markers.new(t,frame=x)
def validate(name):
    twin=name=='DOR-02';frames=[]
    f=P/'Source'/(name+'-Rig.blend')
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False)
    assert all(i.packed_file and i.size[0]>0 for i in bpy.data.images if i.type=='IMAGE')
    s=bpy.context.scene;o=bpy.data.objects
    for i in range(1,169):
        s.frame_set(i)
        bolt=o['Latch_X'].location.x
        if twin:
            a,b=-math.degrees(o['Hinge_L_Y'].rotation_euler.z),math.degrees(o['Hinge_R_Y'].rotation_euler.z)
            assert min(a,b)>-.0001 and max(a,b)<100.0001
            if max(a,b)>.0001:assert abs(bolt+.138)<.00001
            val=[a,b]
        else:
            x=o['Slide_X'].location.x
            a,b=[o['Wheel_'+tag+'_Z'].rotation_euler.y for tag in ('A','B')]
            assert -.0001<=x<=1.5321 and max(abs(x-a*.0625),abs(x-b*.0625))<.00002
            if x>.0001:assert abs(bolt-.111)<.00001
            val=[x,math.degrees(a)]
        frames.append([i,*[round(k,6) for k in [bolt]+val]])
    assert abs(frames[-1][1])+abs(frames[-1][2])<.00001
    print('VERIFIED',name,frames[0],frames[76],frames[-1],flush=True)
    out={'frames':frames,'units':['frame','bolt_x_m']+(['left_open_positive_deg','right_open_positive_deg'] if twin else ['travel_x_m','wheel_negZ_degrees']),'fps':24,'rig_sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
    (P/'Tests'/(name+'_motion.json')).write_text(json.dumps(out,separators=(',',':')))
def bake(name):
    twin=name=='DOR-02'
    s=reset();exterior();bpy.context.object.location.z=.002
    r=open_model(P/'Models'/(name+'_LOD0.glb'));drive(name)
    camera((3.28,2.07,6.15),(1 if twin else 1.617,1.25,.19),lens=47,ortho=False)
    s.render.resolution_x=940;s.render.resolution_y=764
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.type=='EMPTY':o.hide_set(True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(P/'Source'/(name+'-Rig.blend')),compress=True)
    validate(name)
if __name__=='__main__':
    for name in ['DOR-02','DOR-03']:bake(name)

