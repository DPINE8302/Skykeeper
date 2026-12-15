"""Blender --background --factory-startup -t 2 -P Source/inspect_blender.py -- TRE-04"""
import bpy,sys,os,json,math
from mathutils import Vector,Euler
from pathlib import Path
from math import pi,radians
D=bpy.data
P=Path.cwd()
bpy.context.preferences.filepaths.save_version=0
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0;sc=bpy.context.scene;sc.unit_settings.system='METRIC'
    sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.cycles.samples=int(os.environ.get('SAMPLES',6));sc.cycles.use_denoising=False
    sc.cycles.max_bounces=3;sc.cycles.transparent_max_bounces=22
    sc.render.resolution_percentage=100;sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.exposure=-.32
    sc.view_settings.look='None'
    sc.world=D.worlds.new('Cloudwood • haze');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.78,.865,1,1);bg.inputs[1].default_value=.77
    return sc
def load(asset,lod):
    f=f'{asset}_LOD{lod}'
    bpy.ops.import_scene.gltf(filepath=str(P/'Models'/(f+'.glb')),import_pack_images=True,merge_vertices=False,import_shading='NORMALS')
    ob=D.objects[f]
    # GLB alphaMode MASK is normative. Blender glTF imports this as an
    # extra compare node where supported. Match 0.43 explicitly if omitted.
    for m in ob.data.materials:
        if m.name.startswith(('MAT-17_herring','MAT-17_fan','MAT-17_farleaf')):
            nt=m.node_tree
            bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
            tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
            if not bs.inputs['Alpha'].links or bs.inputs['Alpha'].links[0].from_node.type=='TEX_IMAGE':
                cut=nt.nodes.new('ShaderNodeMath');cut.operation='GREATER_THAN';cut.inputs[1].default_value=.43;cut.location=(-150,-310)
                nt.links.new(tex.outputs['Alpha'],cut.inputs[0]);nt.links.new(cut.outputs[0],bs.inputs['Alpha'])
    return ob
def point(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def light():
    for nm,loc,typ,col,pw,width in (('Afternoon',(-3,-4,6),'SUN',(1,.81,.60),3.05,.25),('Edge',(2.0,3,4),'SUN',(1,.88,.54),2.4,.19),('Bounce',(1,-5,2),'AREA',(.85,.94,1),130,6)):
        bpy.ops.object.light_add(type=typ,location=loc)
        ob=bpy.context.object;ob.name=nm;ob.data.energy=pw;ob.data.color=col
        if typ=='SUN':ob.data.angle=width
        else:ob.data.size=width
        point(ob,(0,0,1.0))
def floor(col=(.58,.56,.505)):
    bpy.ops.mesh.primitive_plane_add(size=20000,location=(0,0,-.002))
    ob=bpy.context.object;ob.name='Review • Ground'
    mat=D.materials.new('Review • warm stone');mat.diffuse_color=(*col,1)
    ob.data.materials.append(mat);return ob
def camera(sc,pos,tgt,scale):
    bpy.ops.object.camera_add(location=pos)
    cam=bpy.context.object;sc.camera=cam;point(cam,tgt)
    if scale:
        cam.data.type='ORTHO';cam.data.ortho_scale=scale
    else:cam.data.lens=43
    return cam
def render(sc,path,w,h):
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath=str(P/'Review'/(path+'.png'))
    bpy.ops.render.render(write_still=True)
def process(asset):
    records={};test=bool(os.environ.get('SKIP_RENDER'))
    for l in range(3):
        sc=reset();ob=load(asset,l);me=ob.data
        assert ob.location.length<1e-5 and max(abs(x-1) for x in ob.scale)<1e-6
        assert max(abs(x) for x in ob.rotation_euler)<1e-6
        ims=[n.image for m in me.materials for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
        assert all(t.packed_file and t.size[0] for t in ims)
        assert len(me.uv_layers)==2 and len(me.color_attributes)==1
        dims=[round(ob.dimensions[i],5) for i in (0,2,1)]
        tr=len(me.loop_triangles)
        assert tr<=(5000,1000,160)[l]
        assert min((v.co.z for v in me.vertices))>=-.00001
        dims_ref={'TRE-04':[5,14,5],'TRE-08':[4,5,4]}[asset]
        assert all(abs(u-v)<.00002 for u,v in zip(dims,dims_ref)),dims
        records[ob.name]=dict(dimensionsXYZ_m=dims,triangles=tr,packedMaps=[t.name for t in ims],materials=[m.name for m in me.materials],uv=[ly.name for ly in me.uv_layers],minFaceArea=min(p.area for p in me.polygons),identityTRS=True,windRange=[round(f(t.uv[0] for t in me.uv_layers[1].data),5) for f in (min,max)])
        print('QA',ob.name,records[ob.name],flush=True)
    Path('Tests/'+asset+'_import.json').write_text(json.dumps({'blender':bpy.app.version_string,'records':records},indent=2))
    sc=reset();obs=[load(asset,l) for l in range(3)]
    for ob in obs[1:]:ob.hide_render=True;ob.hide_set(True)
    bpy.ops.object.select_all(action='DESELECT');obs[0].select_set(True);bpy.context.view_layer.objects.active=obs[0]
    bpy.ops.wm.save_as_mainfile(filepath=str(P/'Source'/(asset+'.blend')),compress=True)
    if test:return
    light();floor()
    size={'TRE-04':15.9,'TRE-08':5.9}[asset]
    mid={'TRE-04':6.94,'TRE-08':2.47}[asset]
    res=int(os.environ.get('RES',768))
    cam=camera(sc,(0,-23,mid+1.6),(0,0,mid),size)
    for l in range(3):
        if os.environ.get('FAR_ONLY') and not l:continue
        if os.environ.get("NEAR_ONLY") and l:continue
        for j,o in enumerate(obs):o.hide_render=l!=j
        render(sc,asset+'_LOD'+str(l),int(res*(.49 if asset=="TRE-04" else .92)),res)
        if os.environ.get('ONE'):return
    if os.environ.get('FAR_ONLY'):return
    for j,o in enumerate(obs):o.hide_render=bool(j)
    cam.data.ortho_scale=size;cam.location=(23,0,mid+1.33);point(cam,(0,0,mid));render(sc,asset+'_side',int(res*(.49 if asset=="TRE-04" else .92)),res)
    cam.data.ortho_scale=size;cam.location=(10.5,-20,mid+4.5);point(cam,(0,0,mid));render(sc,asset+'_hero',int(res*(.49 if asset=="TRE-04" else .92)),res)
if __name__=='__main__':
    for name in sys.argv[sys.argv.index('--')+1:]:process(name)

