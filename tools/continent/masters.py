import bpy,glob,os,sys
D=os.path.abspath(sys.argv[-1])+'/'
os.makedirs(D,exist_ok=True)
for f in sorted(glob.glob('../../Assets/3D/Refresh/02 - Review/*/*.blend')):
 name=os.path.basename(f)[:5]
 bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f),load_ui=False,use_scripts=False)
 bpy.ops.export_scene.gltf(filepath=D+name+'.glb',export_format='GLB',use_renderable=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_yup=True,export_extras=False)
