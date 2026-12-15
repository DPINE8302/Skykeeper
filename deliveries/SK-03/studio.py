"""Studio pass from a fresh GLB import. Cycles CPU / Blender 4.3."""
import bpy,sys,math,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from meshkit import *
def mat(name,c,rough=.68):
 a=bpy.data.materials.new(name);a.use_nodes=True
 p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;return a
def import_model(asset,L=0,pos=(0,0,0),angle=0):
 fn=f'AGR-{asset:02d}_LOD{L}'
 bpy.ops.import_scene.gltf(filepath=str(ROOT/f'out/{fn}.glb'),import_pack_images=True)
 o=next(o for o in bpy.context.selected_objects if o.parent is None)
 o.rotation_mode='XYZ';o.location=pos;o.rotation_euler.z=radians(angle);return o
def light(p,t,w,c,size):
 data=bpy.data.lights.new('Softbox','AREA');data.energy=w;data.color=c;data.shape='DISK';data.size=size
 o=bpy.data.objects.new('Softbox',data);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
def stage_lights():
 sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=int(os.getenv('SAMPLES',12));sc.cycles.use_denoising=False
 sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2;sc.cycles.sample_clamp_indirect=3
 sc.world=bpy.data.worlds.new('Daylight');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background')
 bg.inputs['Color'].default_value=(.65,.80,1.,1);bg.inputs['Strength'].default_value=.34
 sc.view_settings.exposure=-.70;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast'
 light((-3.4,-4.5,5.9),(0,0,1),740,(1.0,.85,.65),3.4)
 light((3.5,-2.1,3.2),(0,0,1),174,(.66,.8,1.0),2.3)
 light((1.7,2.6,4.3),(0,0,1),975,(1.,.77,.5),2.45)
 bpy.ops.mesh.primitive_plane_add(size=220,location=(0,0,-.003));o=bpy.context.object;o.name='Studio floor';o.data.materials.append(mat('Floor',(.34,.32,.28)))
 return sc
def render(name,target=(0,0,1.13),dist=3.25,azi=23,el=14,w=820,h=900):
 sc=bpy.context.scene
 if sc.camera is None:
  camera=bpy.data.cameras.new('Lens');o=bpy.data.objects.new('Lens',camera);bpy.context.collection.objects.link(o);sc.camera=o
 o=sc.camera;o.data.type='ORTHO';o.data.ortho_scale=dist
 v=V((sin(radians(azi))*cos(radians(el)),-cos(radians(azi))*cos(radians(el)),sin(radians(el))))
 o.location=V(target)+v*8;o.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=str(ROOT/f'review/{name}.png');sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=55
 bpy.ops.render.render(write_still=True)
if __name__=='__main__':
 clean();import_model(1);stage_lights();render('check',w=624,h=680)

def wire():
 m=mat('Topology',(.46,.69,.68))
 n=m.node_tree.nodes;links=m.node_tree.links
 w=n.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs['Size'].default_value=1.02
 c=n.new('ShaderNodeMixRGB');c.inputs[1].default_value=(.56,.86,.79,1.);c.inputs[2].default_value=(.002,.006,.018,1.)
 links.new(w.outputs['Fac'],c.inputs[0]);links.new(c.outputs[0],n.get('Principled BSDF').inputs['Base Color'])
 for obj in bpy.context.scene.objects:
  if obj.type=='MESH' and obj.name!='Studio floor':
   for i in range(len(obj.data.materials)):obj.data.materials[i]=m
