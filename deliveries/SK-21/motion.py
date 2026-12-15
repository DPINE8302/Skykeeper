"""Compact private animated review: one continuous circuit from the actual proof camera."""
from pathlib import Path
import sys, json
root=Path(__file__).resolve().parent
tmp=root/'tmp'/'walk'
tmp.mkdir(exist_ok=True,parents=True)
frames=list(range(343,560,6))
if 'encode' in sys.argv:
 from PIL import Image
 src=[Image.open(tmp/f'{f}.png').convert('RGB').resize((336,238),Image.Resampling.LANCZOS) for f in frames]
 web=root/'review'/'Circuit.webp'
 src[0].save(web,save_all=True,append_images=src[1:],duration=210,loop=0,quality=69,method=4)
 with Image.open(web) as pic:
  assert pic.n_frames==len(frames)
  for i in range(pic.n_frames):pic.seek(i);pic.load()
 print('FIT motion',web.stat().st_size,'bytes',len(frames),'frames')
else:
 import bpy
 bpy.ops.wm.open_mainfile(filepath=str(root/'out'/'Proof-Service.blend'))
 scene=bpy.context.scene;scene.render.resolution_x=444;scene.render.resolution_y=315
 scene.cycles.samples=4;scene.cycles.max_bounces=2
 for f in frames:
  scene.frame_set(f);assert scene.camera.name=='Proxy walk'
  scene.render.filepath=str(tmp/f'{f}.png')
  bpy.ops.render.render(write_still=True)
