"""Independent adjacent pivot checks over 360 distinct relative poses. No ancestors applied.
The shaft rotates around the common origin. Ancestor transforms preserve adjacent triangle separation.
"""
from pathlib import Path
exec((Path(__file__).resolve().parent/'sweep.py').read_text().split('\nr=[]')[0])
def relative(l):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(D/'glb'/f'AST-01_LOD{l}.glb'));bpy.context.view_layer.update()
 def obj(s):return next(o for o in bpy.data.objects if o.name.startswith(s))
 data=[obj('Fixed | meridian')]+[obj('Ring '+str(i)) for i in range(1,4)]
 assert all((o.matrix_local-M.Identity(4))[j].length<1e-5 for o in data for j in range(4))
 out=[]
 for x,y,k,axis in zip(data,data[1:],('Equator_X','Ecliptic_Y','Alidade_X'),'XZX'):
  assert y.parent.name==k and y.parent.parent==x.parent
  surface=tre(yes(x),M.Identity(4));mesh=yes(y)
  clashes=[]
  for deg in range(360):
   probe=tre(mesh,M.Rotation(radians(deg),4,axis))
   if surface.overlap(probe):clashes.append(deg)
  out.append(dict(lod=l,angle_count=360,pivot=k,triangle_contact_degrees=clashes))
  print(out[-1],flush=True)
 return out
rows=sum([relative(l) for l in range(3)],[])
(D/'qa'/'arcs.json').write_text(json.dumps(rows,indent=1))
assert not any(row['triangle_contact_degrees'] for row in rows)
