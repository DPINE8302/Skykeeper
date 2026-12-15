"""Reimport before rendering; no reference art or generated imagery is composited."""
import bpy,math,sys,os,random,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parents[1]
def B(v):return Vector((v[0],-v[2],v[1]))
def Y(v):return (v[0],v[2],-v[1])
def aim(o,at):o.rotation_euler=(B(at)-o.location).to_track_quat('-Z','Y').to_euler()
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.world=bpy.data.worlds.new("Dawn");s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.57,.71,1.,1)
    s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.49
    s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.max_bounces=4
    s.cycles.use_denoising=False;s.cycles.diffuse_bounces=3
    s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_percentage=100
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.film_transparent=False
    return s
def load(id,l=0,x=0):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(P/'Models'/(id+'_LOD'+str(l)+'.glb')))
    items=list(bpy.context.selected_objects)
    r=next(o for o in items if not o.parent)
    r.location.x+=x
    pts=[o.matrix_world@v.co for o in items if o.type=='MESH' for v in o.data.vertices]
    print('READBACK',id,l,tuple((round(min(Y(v)[i] for v in pts),5),round(max(Y(v)[i] for v in pts),5)) for i in range(3)))
    return r
def camera(view,at,scale=5,lens=50,ortho=True):
    d=bpy.data.cameras.new('View');c=bpy.data.objects.new('View',d)
    bpy.context.collection.objects.link(c);c.location=B(view);aim(c,at)
    d.type='ORTHO' if ortho else 'PERSP';d.ortho_scale=scale;d.lens=lens;d.clip_start=.05
    bpy.context.scene.camera=c
def light(loc,watts,radius,tint,target=(1.5,1.6,0),sun=False):
    d=bpy.data.lights.new('Studio','SUN' if sun else 'AREA');d.energy=watts;d.color=tint
    if sun:d.angle=radius
    else:d.shape='DISK';d.size=radius
    o=bpy.data.objects.new('Studio',d);bpy.context.collection.objects.link(o)
    o.location=B(loc);aim(o,target);return o
def ground(col=(.31,.29,.235,1)):
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.001))
    mat=bpy.data.materials.new('Floor');mat.use_nodes=True
    mat.node_tree.nodes.get("Principled BSDF").inputs['Base Color'].default_value=col
    bpy.context.object.data.materials.append(mat)
def do(name,w,h,samples=18):
    s=bpy.context.scene;s.cycles.samples=samples;s.render.resolution_x=w;s.render.resolution_y=h
    s.render.filepath=str(P/'Evidence'/(name+'.png'))
    bpy.ops.render.render(write_still=True)
def studio():
    light((-4.8,5.8,2.8),1300,.95,(1,.82,.56))
    light((6.6,3.,1.3),155,3.1,(.6,.78,1.))
    light((2,5.,-3.),820,2.0,(1,.71,.43))
    ground()

def exterior():
    light((4.8,5.4,-3.),950,1.,(1,.8,.57))
    light((-.8,2.,-2.),115,2.,(.6,.76,1.))
    light((2,5.,3.),840,2.0,(1,.71,.43))
    ground()
def wireframe():
    for m in bpy.data.materials:
        if m.use_nodes and m.name.startswith('MAT'):
            n=m.node_tree.nodes;lk=m.node_tree.links.new
            w=n.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs['Size'].default_value=.77
            e=n.new('ShaderNodeEmission')
            c=n.new('ShaderNodeMixRGB');c.inputs[1].default_value=(.040,.084,.144,1);c.inputs[2].default_value=(.79,.925,1.0,1)
            lk(w.outputs['Fac'],c.inputs[0]);lk(c.outputs['Color'],e.inputs[0]);lk(e.outputs[0],next(q for q in n if q.type=='OUTPUT_MATERIAL').inputs['Surface'])


def elevation(id):
    for kind in ['Perspective','Wireframe','Front','Side','Rear']:
        if '--persp' in sys.argv and kind!='Perspective':continue
        s=reset();r=load(id);p=id=='DOR-02'
        x=.833 if p else 1.58
        at=(x,1.2 if p else 1.302,0.)
        s.view_settings.exposure=-.38;exterior();bpy.context.object.location.z=.002
        s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.51,.68,1.,1)
        if kind in ['Perspective','Wireframe']:
            eye=(-1.21,2.68,-5.05) if p else (-1.7,2.67,-6.38)
            wire=kind=='Wireframe'
            camera(eye,at,3.21 if p else 4.02,62 if p else 61,wire)
            if wire:
                wireframe();s.cycles.max_bounces=0
                bpy.context.object.hide_render=True
                s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.013,.032,.061,1)
            do(id+'-'+kind,784 if p else 963,777 if p else 728,5 if wire else 18)
        else:
            sh=kind=='Side'
            eye=(11,at[1],at[2]) if sh else (at[0],at[1],10 if kind=='Rear' else -10)
            bpy.context.object.hide_render=True
            camera(eye,at,2.68 if p else 2.95 if sh else 3.60)
            s.cycles.max_bounces=2
            do(id+'-'+kind,164 if sh else 558 if p else 898,756 if p else 730,8)
if __name__=='__main__':
    for id in sys.argv[sys.argv.index('--')+1:]:
        if id.startswith('DOR-'):elevation(id)
