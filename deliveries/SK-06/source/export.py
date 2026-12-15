def export_file(path,root):
 bpy.ops.object.select_all(action='DESELECT')
 for o in [root]+list(root.children_recursive):o.select_set(True)
 bpy.context.view_layer.objects.active=root
 bpy.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_format='GLB',export_tangents=True,export_extras=True,export_yup=True,export_animations=False,export_cameras=False,export_lights=False)
def run(part,lod):
 global L
 L=lod
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 name='OPT-'+part;root=empty(name+'_LOD'+str(lod));root['unit']='m';root['rev']='v001';root['consumer']='S2';root['lod']=lod
 if part=='01':
  rot=empty('Dish',par=root)
  empty('Aim_OpticalCentre',(0,0,0),rot,'ARROWS')
  empty('Socket_Coupler',(0,0,-.46),rot)
  empty('Face_Normal',(0,0,.2),rot)
  mirror(rot)
 elif part=='02':fork(root)
 else:prism(root)
 if L==0:
  bpy.ops.file.pack_all()
  bpy.ops.wm.save_as_mainfile(filepath=str(D/'source'/(name+'.blend')),compress=True)
 # Keep editable quads in the .blend; triangulate only ngons in the GLB export copy.
 import bmesh
 for o in root.children_recursive:
  if o.type=='MESH':
   bm=bmesh.new();bm.from_mesh(o.data)
   bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
   bm.to_mesh(o.data);bm.free();o.data.update()
 export_file(D/'glb'/(name+'_LOD'+str(L)+'.glb'),root)
 for o in root.children_recursive:
  if o.type=='MESH':print(o.name,'tri',sum(len(f.vertices)-2 for f in o.data.polygons))
for part in (['01','02','04'] if sel=='all' else [sel]):
 for lod in range(3):run(part,lod)
