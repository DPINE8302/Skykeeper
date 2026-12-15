"""SK-22 / #7, non-exporting surface comparison. Place this folder next to package. Edits in memory only."""
from pathlib import Path
import bpy,math,sys
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parent.parent/'package'
key,mode,ww,samples=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE_NEXT';sc.eevee.taa_render_samples=int(samples)
sc.cycles.samples=int(samples);sc.cycles.use_denoising=False
sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=3
sc.render.resolution_x=int(ww);sc.render.resolution_y=round(int(ww)*.625);sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - High Contrast';sc.view_settings.exposure=-1.05
sc.render.filepath=str(ROOT/'renders'/f'{key}-{mode}.png')
world=bpy.data.worlds.new('Haze');sc.world=world;world.use_nodes=True
sky=world.node_tree.nodes.get('Background')
sky.inputs[0].default_value=(.45,.65,1,1);sky.inputs[1].default_value=.73
def material(name,col,rough=.72,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
    return m
def plane(z,mat):
    bpy.ops.mesh.primitive_plane_add(size=450,location=(0,0,z));o=bpy.context.object;o.data.materials.append(mat);return o
def source(k):
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'models'/f'{k}.glb'))
    return bpy.data.objects[k]
def at(root,pt):
    # Identical instances. Reuse the same geometry unchanged.
    o=next(o for o in root.children_recursive if o.type=='MESH')
    dup=o.copy();dup.parent=None;sc.collection.objects.link(dup);dup.location=pt;return dup
def aim(obj,pt):obj.rotation_euler=(V(pt)-obj.location).to_track_quat('-Z','Y').to_euler()
def view(pos,pt,width=None,focal=52):
    bpy.ops.object.camera_add(location=pos);cam=bpy.context.object;sc.camera=cam;aim(cam,pt)
    if width:cam.data.type='ORTHO';cam.data.ortho_scale=width
    else:cam.data.lens=focal
def light(pos,color,energy,size=5,typ='AREA'):
    bpy.ops.object.light_add(type=typ,location=pos);o=bpy.context.object;aim(o,(0,0,0));o.data.energy=energy;o.data.color=color
    if typ=='AREA':o.data.shape='DISK';o.data.size=size
    else:o.data.angle=.14
def studio():
    light((-4.3,-4,6.7),(1,.77,.52),1250,4.5)
    light((4.3,-1.8,3.6),(.63,.8,1),480,4.4)
    light((0,4.6,4.4),(1,.69,.38),1220,3.5)
    light((-3,1,5),(1,.8,.6),1.9,typ='SUN')
def wire(obj):
    m=bpy.data.materials.new('Triangles');m.use_nodes=True;t=m.node_tree
    p=t.nodes.get('Principled BSDF');w=t.nodes.new('ShaderNodeWireframe')
    w.use_pixel_size=True;w.inputs[0].default_value=.65
    mix=t.nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value=(.26,.55,.57,1);mix.inputs[2].default_value=(.006,.014,.032,1)
    t.links.new(w.outputs[0],mix.inputs[0]);t.links.new(mix.outputs[0],p.inputs[0])
    obj.data.materials.clear();obj.data.materials.append(m)
    for poly in obj.data.polygons:poly.material_index=0
ivory=material("Limestone",(.61,.57,.51))
from random import Random
rng=Random(1207)
master=source(key)
def cuboid(name,p,d,mat,b=.016):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name='STUDY_'+name;o.dimensions=d
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    if b:
        mod=o.modifiers.new('arris','BEVEL');mod.width=b;mod.segments=2
    return o
import struct,hashlib,json
dest=Path(__file__).resolve().parent
basin=source('AGR-10')
def visible(root):return next(o for o in root.children_recursive if o.type=='MESH')
master.location=(-.23,.21,0.);basin.location=(.61,-1.38,0)
copy=at(master,(2.77,.21,0))
G=[visible(master),visible(basin)]
def digest(m):
    r=hashlib.sha256()
    for v in m.vertices:r.update(struct.pack('<fff',*v.co))
    for f in m.polygons:r.update(struct.pack('<III',*f.vertices))
    return r.hexdigest()
before=[digest(g.data)for g in G]
studio()
sc.view_settings.exposure=-.90
ground=plane(-.001,material('Test mat',(.356,.40,.255)))
view((2.32,-6.73,2.12),(.32,-.53,.45),None,57)
def shader_rehearsal():
    edits=[]
    for index,o in enumerate(G):
        m=o.data;uv=m.uv_layers.active.data
        col=m.color_attributes.active_color
        assert col.domain in ['CORNER','POINT']
        was=after=0
        for poly in m.polygons:
            x,y,z=poly.center
            base=sum(uv[i].uv.y for i in poly.loop_indices)/3
            glaze=base<.124;alloy=.13<base<.308;end=.317<base<.494
            tiny=abs(x+.058)<.14 and .339<z<.553 and index==1
            if glaze:was+=1
            for k in poly.loop_indices:
                v=m.loops[k].vertex_index;vx,vy,vz=m.vertices[v].co
                c=col.data[k if col.domain=='CORNER'else v]
                if glaze or alloy:
                    # Original relief remains. Re-address enamels to end-grain and old wood at the fence.
                    if index==0 and (glaze or abs(x)<.14):
                        uv[k].uv.y=.499+uv[k].uv.y*.92
                        c.color=(.61,.59,.51,1) if not alloy else (.52,.47,.445,1)
                    elif glaze and not tiny:
                        uv[k].uv.y=.348+uv[k].uv.y*.92;c.color=(.24,.35,.29,1)
                    elif tiny and glaze:
                        c.color=(.52,.52,.39,1)
                    else:
                        uv[k].uv.y=.335+(uv[k].uv.y-.14)*.86
                        c.color=(.31,.262,.20,1) if not tiny else (.54,.37,.27,1)
                else:
                    old=c.color
                    # Hand polish on the top rail/rim, darker cool open end grain at joinery and base.
                    patch=math.exp(-((abs(vx)-(.75 if not index else .53))/.27)**2)
                    rub=max(0,min(1,(vz-(.679 if not index else .51))*10.))*(.38+.62*patch)
                    l=.84 if index==0 else .79
                    if end:shade=(.51,.60,.61)
                    else:shade=(l+.21*rub,l+.32*rub,l+.43*rub)
                    c.color=tuple(min(1,shade[i]*old[i])for i in range(3))+(1.,)
            if sum(uv[i].uv.y for i in poly.loop_indices)/3<.124:after+=1
        m.update();edits.append(dict(lapis_faces_before=was,lapis_faces_after=after))
    return edits
for i,label in enumerate(['A-v001','B-aged']):
    if i:notes=shader_rehearsal()
    sc.render.filepath=str(dest/(label+'.png'))
    bpy.ops.render.render(write_still=True)
after=[digest(g.data)for g in G]
assert before==after
out=dict(sha_position_and_index_before=before,sha_position_and_index_after=after,edits=notes,kind='Isolated render proof only. No alternative glTF emitted. No edit to source or ZIP.')
(dest/'study.json').write_text(json.dumps(out,indent=2)+'\n')
print('NO_GEOMETRY_DELTA',out)
