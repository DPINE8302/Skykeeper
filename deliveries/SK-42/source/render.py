"""Render the exported geometry headlessly. Blender cycles; no retouching."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector as V
from math import pi,radians,cos,sin
D=Path(__file__).resolve().parents[1]; args=sys.argv[sys.argv.index('--')+1:]
mode=args[0];size=int(args[1]);samples=int(args[2]);lod=int(args[3]) if len(args)>3 else 0
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
def b(p):return V((p[0],-p[2],p[1]))
def focus(o,p):o.rotation_euler=(b(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(xyz,w,col,scale,target=(0,2,0),h=None):
 o=bpy.data.objects.new('Studio',bpy.data.lights.new('Studio','AREA'));s.collection.objects.link(o);o.location=b(xyz);focus(o,target)
 o.data.energy=w;o.data.color=col;o.data.shape='RECTANGLE';o.data.size=scale;o.data.size_y=h or scale
def surf(name,col,metal=0,rough=.68):
 m=bpy.data.materials.new(name);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough;return m
def load(k):
 bpy.ops.import_scene.gltf(filepath=str(D/'glb'/('AST-'+k+'_LOD'+str(lod)+'.glb')))
 return bpy.data.objects['AST-'+k+'_LOD'+str(lod)]
def backdrop():
 s.world=bpy.data.worlds.new('Blue hour');s.world.use_nodes=True;nt=s.world.node_tree
 nt.nodes.clear()
 def node(k):return nt.nodes.new('ShaderNode'+k)
 def link(q,o,t,i):nt.links.new(q.outputs[o],t.inputs[i])
 geom=node('TexCoord');sep=node('SeparateXYZ');link(geom,'Normal',sep,0)
 mr=node('MapRange');mr.inputs[1].default_value=-1;mr.inputs[2].default_value=1;link(sep,2,mr,0)
 ramp=node('ValToRGB');link(mr,0,ramp,0);r=ramp.color_ramp;r.elements.remove(r.elements[1])
 r.elements[0].color=(.16,.30,.60,1)
 for pos,c in [(.22,(.32,.67,1.12)),(.40,(1.0,1.35,1.9)),(.47,(2.2,1.75,.98)),(.50,(.17,.14,.13)),(.55,(.06,.08,.12)),(.76,(.8,.58,.37)),(1,(.93,.58,.4))]:r.elements.new(pos).color=(*c,1)
 bg=node('Background');link(ramp,0,bg,0);bg.inputs['Strength'].default_value=.58
 far=node('Background');far.inputs[0].default_value=(.037,.072,.113,1)
 mix=node('MixShader');eye=node('LightPath');link(eye,0,mix,0);link(bg,0,mix,1);link(far,0,mix,2)
 out=node('OutputWorld');link(mix,0,out,0)
def floor(col):
 bpy.ops.mesh.primitive_plane_add(size=250);o=bpy.context.object;o.data.materials.append(surf('Stage',col,0,.7))
def wire(olist):
 m=surf('Wire: lapis',(.015,.03,.055));clay=surf('Ceramic',(.53,.70,.79))
 for o in olist:
  if o.type=='MESH':
   o.data.materials.clear();o.data.materials.append(clay);o.data.materials.append(m)
   md=o.modifiers.new('Export edges','WIREFRAME');md.use_replace=False;md.thickness=.00142 if '07' in mode else .00068;md.use_even_offset=False;md.material_offset=1;md.offset=1
backdrop()
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));s.collection.objects.link(cam);s.camera=cam
ratio=1;span=1.1
if 'night' in mode:
 exec((D/'source'/'night.py').read_text())
else:
 tag=mode[:2];r=load(tag);span=3.36 if tag=='07' else .73
 t=(0,0,0);eye=(.47*span,.09*span,1.20*span) if tag=='07' else (.63*span,.30*span,1.12*span)
 if tag=='07':ratio=.45
 if 'front' in mode:eye=(0,t[1],1.3)
 if 'side' in mode:eye=(1.3,t[1],0)
 if 'rear' in mode:eye=(0,t[1],-1.3)
 if 'wire' in mode:wire(list(s.objects))
cam.location=b(eye);focus(cam,t);cam.data.type='ORTHO';cam.data.ortho_scale=span
if 'night' in mode or 'beauty' in mode:
 cam.data.type='PERSP';cam.data.lens=29 if mode.startswith("07") else 45;cam.data.sensor_fit="VERTICAL" if mode.startswith("07") else "AUTO"
if 'night' not in mode:
 light((-1.25,1.5,.82),52,(1,.82,.53),1.1,t,2)
 light((1.5,-.48,1.4),42,(.61,.82,1),.8,t,1.46)
 light((-.8,-1,-.52),34,(.94,.57,.24),.2,t,1.7)
 light((.66,1.16,-.65),65,(.49,.73,1),.18,t,2.1)
s.render.engine='CYCLES';s.cycles.samples=samples;s.cycles.max_bounces=4;s.cycles.use_denoising=False
s.render.resolution_x=size;s.render.resolution_y=int(size/ratio);s.render.resolution_percentage=100
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.filepath=str(D/'render'/(mode+'.png'))
s.cycles.sample_clamp_indirect=2.
if 'night' in mode:
 s.view_settings.exposure=-.42
 if size>1200:
  bpy.ops.file.pack_all()
  bpy.ops.wm.save_as_mainfile(filepath=str(D/'source'/'Daybreak-Review.blend'),compress=True)
if 'save-only' not in args:bpy.ops.render.render(write_still=True)
