"""Compact private animated review: five handling checks from the actual proof cameras."""
from pathlib import Path
import sys, json
root=Path(__file__).resolve().parent
tmp=root/'tmp'/'walk'
tmp.mkdir(exist_ok=True,parents=True)
frames=list(range(1,241,8))
if 'encode' in sys.argv:
 from PIL import Image
 src=[Image.open(tmp/f'{f}.png').convert('RGB').resize((336,238),Image.Resampling.LANCZOS) for f in frames]
 web=root/'review'/'Operation.webp'
 src[0].save(web,save_all=True,append_images=src[1:],duration=333,loop=0,quality=69,method=4)
 with Image.open(web) as pic:
  count=pic.n_frames;assert 19<=count<=len(frames)
  ms=0
  for i in range(count):
   pic.seek(i);pic.load();ms+=pic.info['duration']
  assert ms==333*len(frames),(ms,len(frames))
 (root/'review'/'clip.json').write_text(json.dumps(dict(inputFrames=frames,frameCount=count,durationMs=ms,source='Proof-Entry.blend',note='Adjacent holds merged by WebP if unchanged.'),indent=2))
 print('FIT motion',web.stat().st_size,'bytes',count,'frames',ms,'ms')
else:
 import bpy
 bpy.ops.wm.open_mainfile(filepath=str(root/'out'/'Proof-Entry.blend'))
 scene=bpy.context.scene;scene.render.resolution_x=444;scene.render.resolution_y=315
 scene.cycles.samples=4;scene.cycles.max_bounces=2
 for f in frames:
  scene.frame_set(f);assert scene.camera.name!='Walk'
  scene.render.filepath=str(tmp/f'{f}.png')
  bpy.ops.render.render(write_still=True)

