"""Private SK-37 material review. No original file writes, no model export."""
import bpy,os,sys,math,bmesh
from mathutils import Vector as V
from pathlib import Path
here=Path(__file__).resolve().parents[1];os.chdir(here)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
views=sys.argv[sys.argv.index('--')+1:]
import sys,json,hashlib,struct
sys.path.insert(0,str(here/'source'))
for directory in ('previews','qa'): (here/directory).mkdir(exist_ok=True)
variant=views[0]
assert variant in ('Cobalt','Smoke','Glass')
source={'SK-01_LOD0.glb':'482975515f6587c4ae4993c8646e15514a6eab62f6c558333fb1e3c70a5db629',
        'SHP-09_LOD0.glb':'2d6aef959d867b8e89d21f0c614bf51bc72787b2f38d4426a2b92ff36272ab62',
        'SHP-04_Motion.glb':'579228a6a19bd921b8a36569c70624cf9300841721230f7e35eba3934931018f',
        'SHP-05_Motion.glb':'1cafd4ef4e74cff82e99755a554c66553a069822ca7a5724053c01b4f9504e6a',
        'SHP-02_LOD0.glb':'661c61e501ca5c258b5f5863b63df1f49030b78c92fc8db829bdbe5131319e20'}
def deps():
    return {n:hashlib.sha256((Path(views[2 if n.startswith('SHP-09') else 3 if '_Motion' in n else 1]).resolve()/n).read_bytes()).hexdigest() for n in source}
assert deps()==source
sc.render.fps=30
def read(path):
    old=set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    return [o for o in sc.objects if o not in old]
both=True
od='Motion' if both else 'LOD0'
def one(stem):return read(Path(views[3]).resolve()/(stem+'_'+od+'.glb'))
mast=one('SHP-04') if both or 'mast' in views else []
sail=one('SHP-05') if both or 'sail' in views else []
root=lambda objs:next(o for o in objs if not o.parent)
if both:root(sail).parent=next(o for o in mast if o.name=='SKT_Sail')
elif sail:root(sail).location.z=.354
sc.frame_set(1);bpy.context.view_layer.update()
ship=[o for o in sc.objects if o.type=='MESH']
sc.render.engine='CYCLES'
sc.cycles.samples=int(os.environ.get('SAMPLES','12'))
sc.cycles.max_bounces=4
sc.cycles.sample_clamp_indirect=2.6
sc.cycles.sample_clamp_direct=12.
sc.cycles.max_bounces=3
sc.cycles.diffuse_bounces=1
sc.cycles.glossy_bounces=2
sc.cycles.use_denoising=False
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.04
sc.render.resolution_percentage=int(os.environ.get('PCT','100'))
sc.render.image_settings.file_format='PNG'
sc.view_settings.exposure=-1.23;sc.view_settings.look='AgX - Medium High Contrast'
world=bpy.data.worlds.new('Atrium');sc.world=world;world.use_nodes=True
env=world.node_tree.nodes['Background'];env.inputs[0].default_value=(.51,.68,.9,1);env.inputs[1].default_value=.62
def vec(a):return V((a[0],-a[2],a[1]))
def aim(o,p,t):
    o.location=vec(p);o.rotation_euler=(vec(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,p,w,c,sz):
    b=bpy.data.lights.new(name,'AREA');o=bpy.data.objects.new(name,b);sc.collection.objects.link(o);aim(o,p,(0,.1,0));b.energy=w;b.color=c;b.shape='DISK';b.size=sz
    return o
lights=[area('Dawn',(4,8,-1),2100,(1,.806,.59),6),area('Glint',(-6,6,3),3200,(1,.705,.411),5),area('Bow',(1.8,4,9),950,(.68,.82,1),5),area('Sheen',(7,2.9,1),370,(.58,.85,1),5),area('Transom',(-2,2,-8),670,(.61,.72,1),5)]
cam=bpy.data.cameras.new('Review');c=bpy.data.objects.new(cam.name,cam);sc.collection.objects.link(c);sc.camera=c
def pr(name,col,rough,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;P=m.node_tree.nodes.get('Principled BSDF');P.inputs[0].default_value=(*col,1);P.inputs['Roughness'].default_value=rough;P.inputs['Metallic'].default_value=metal;return m
def stage():
    bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,-.002))
    g=bpy.context.object;g.data.materials.append(pr('Ground',(.026,.048,.075),.75));return g
g=stage()
def draw(fn,p,t,scale,width,height,tele=0):
    aim(c,p,t);cam.clip_end=2200;cam.type='PERSP' if tele else 'ORTHO';cam.ortho_scale=scale;cam.lens=tele or 52
    sc.render.resolution_x=width;sc.render.resolution_y=height
    sc.render.filepath=str(here/'previews'/(fn+'.png'))
    bpy.ops.render.render(write_still=True)

for light in lights:
    aim(light,(light.location.x*1.65,light.location.z*1.32+3,-light.location.y*1.52),(0,5,0));light.data.energy*=2.7
area('Softbox',(5,9,6),830,(1,.750,.535),5.0)
env.inputs[1].default_value=.81
sc.view_settings.exposure=-.93
g.hide_render=True
boat=read(Path(views[1]).resolve()/'SK-01_LOD0.glb')
helm=read(Path(views[2]).resolve()/'SHP-09_LOD0.glb')
root(helm).parent=next(o for o in boat if o.name=='SKT_Helm')
root(mast).parent=next(o for o in boat if o.name=='SKT_MastFoot')
g.hide_render=False;g.data.materials.clear()
g.data.materials.append(pr('Review pool',(.034,.142,.195),.27,.12));g.location.z=.001
area('Foot key',(2.11,2.683,2.54),117,(1,.72,.38),2.41)
highlight=area('Sky',(-2,15,-7),2210,(.71,.84,1),10)
sc.frame_set(1)
bpy.context.view_layer.update()
cabin=next(o for o in boat if o.name=='SHP-02_LOD0')
def snapshot():
    import numpy as np
    out={}
    for o in sc.objects:
        if o.type not in ('MESH','EMPTY') or o==g:continue
        rec={'world':[list(p) for p in o.matrix_world], 'parent':o.parent.name if o.parent else None}
        if o.type=='MESH':
            me=o.data;h=hashlib.sha256()
            def push(a,field,k,dtype):
                v=np.empty(len(a)*k,dtype=dtype);a.foreach_get(field,v);h.update(v.tobytes())
            push(me.vertices,'co',3,'f');push(me.edges,'vertices',2,'i')
            push(me.loops,'vertex_index',1,'i');push(me.polygons,'loop_total',1,'i')
            push(me.polygons,'material_index',1,'i')
            push(me.corner_normals,'vector',3,'f')
            for uv in me.uv_layers:push(uv.data,'uv',2,'f')
            rec.update(hash=h.hexdigest(),triangles=len(me.polygons),slots=[m.name for m in me.materials])
        out[o.name]=rec
    return out
def digest(data):return hashlib.sha256(json.dumps(data,sort_keys=True).encode('utf8')).hexdigest()
def slots():
    return {(o.name,i):(s.link,s.material.name) for o in sc.objects if o.type=='MESH' for i,s in enumerate(o.material_slots)}
before=snapshot();old=slots();details={}
if variant!='Cobalt':
    from crown import apply,restore
    restore_data,details=apply(cabin,variant)
bpy.context.view_layer.update();during=snapshot();now=slots()
assert before==during,[(k,rec,during.get(k)) for k,rec in before.items() if rec!=during.get(k)]
change=[(name,i,old[name,i],value) for (name,i),value in now.items() if value!=old[name,i]]
assert all(k[0]=='SHP-02_LOD0' for k in change)
assert len(change)==(0 if variant=='Cobalt' else 3)
rec={'variant':variant,'verified_sources':source,'recipe':details,'object_slot_changes':change,'mesh_and_socket_hash_before':digest(before),'mesh_and_socket_hash_during':digest(during),'count_meshes':sum('triangles' in m for m in before.values()),'objects_and_empties':len(before),'camera':{}}
if variant=='Cobalt':Path('qa/geometry.json').write_text(json.dumps(before,indent=2))
def shoot(view,eye,target,scale,w,h,tele):
    if view not in views[4:]:return
    draw(variant+view,eye,target,scale,w,h,tele)
    rec['camera'][view]={'camera':eye,'target':target,'lens':tele,'scale':scale,'canvas':[w,h],'pct':sc.render.resolution_percentage,'exposure':sc.view_settings.exposure,'samples':sc.cycles.samples,'seed':sc.cycles.seed}
shoot('Whole',(17.55,8.03,9.6),(0,4.88,.07),13.41,1311,1152,48)
shoot('Crown',(4.584,6.612,-3.784),(0,2.754,-.77),1,1456,1024,42)
shoot('Deck',(1.462,2.34,1.386),(.914,1.922,-1.08),1,1264,761,22)
if variant!='Cobalt':restore(cabin,restore_data)
bpy.context.view_layer.update();assert snapshot()==before and slots()==old and deps()==source
rec['restored']=True
Path('qa/'+variant+'.json').write_text(json.dumps(rec,indent=2))
print('VERIFIED',variant,rec['mesh_and_socket_hash_during'],change)

