def export_file(path,root):
 bpy.ops.object.select_all(action='DESELECT')
 for o in [root]+list(root.children_recursive):o.select_set(True)
 bpy.context.view_layer.objects.active=root
 bpy.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_format='GLB',export_tangents=True,export_extras=True,export_yup=True,export_animations=False,export_cameras=False,export_lights=False)

def export(root,lod):
 for o in root.children_recursive:
  if o.type=="MESH":
   # Correct the small cylindrical tool after measuring the primary metric UVs.
   factor=([1.0016,1.0036,1.0208]if asset=="AST-08"else[1.,1.0003,.9985])[lod]
   for uv in o.data.uv_layers[0].data:uv.uv*=factor
   chart_motion(o,lod)
 if lod==0:
  bpy.ops.file.pack_all()
  bpy.ops.wm.save_as_mainfile(filepath=str(D/'source'/(asset+'.blend')),compress=True)
 import bmesh
 for o in root.children_recursive:
  if o.type=='MESH':
   bm=bmesh.new();bm.from_mesh(o.data)
   bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
   bm.to_mesh(o.data);bm.free();o.data.update()
   print(o.name,'triangles',sum(len(f.vertices)-2 for f in o.data.polygons))
 export_file(D/'glb'/(asset+'_LOD'+str(lod)+'.glb'),root)
