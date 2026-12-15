"""Optional live cross-kit readback with the reviewed Theo SK-02 pair. Supply its Models directory after --."""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion import *
def peer(name,folder,hashes):
 fn=folder/f'{name}_LOD0.glb';hashes[name]=hashlib.sha256(fn.read_bytes()).hexdigest()
 bpy.ops.import_scene.gltf(filepath=str(fn),import_pack_images=True)
 return next(o for o in bpy.context.selected_objects if o.parent is None)
def test(folder):
 clean();hashes={}
 wall=peer('WAL-02',folder,hashes);door=peer('DOR-01',folder,hashes)
 basket=import_model(2);hashes['AGR-02']=hashlib.sha256((ROOT/'out/AGR-02_LOD0.glb').read_bytes()).hexdigest()
 print('Peers',wall.name,door.name,[o.name for o in door.children_recursive])
 door.location=(.667,-.248,0);latch=get(door,'Latch_X');latch.location.x-=.133
 hinge=get(door,'Hinge_Y');hinge.rotation_mode='XYZ';hinge.rotation_euler.z=-radians(100)
 bpy.context.view_layer.update()
 env={o.name:bvh(*extract(o)) for r in [wall,door] for o in [r,*r.children_recursive] if o.type=='MESH' and not o.name.lower().startswith(('ucx','col','proxy'))}
 fruit={o.name:extract(o) for o in basket.children_recursive if o.type=='MESH'}
 loc=np.concatenate([v for v,f in fruit.values()]);print('Carry bounds',np.ptp(loc,axis=0))
 hits=[]
 for i,y in enumerate(np.linspace(2,-2,201)):
  for k,(v,f) in fruit.items():
   sweep=bvh(v+[1.5,y,.9],f)
   for n,ref in env.items():
    if ref.overlap(sweep):hits.append([i,k,n])
 print('Door hit count',len(hits),hits[:5]);assert not hits
 j=dict(sha256=hashes,opening_m=[1.5,2.4],load_extent_m=rounded(np.ptp(loc,axis=0)[[0,2,1]]),x_m=1.5,centre_height_m=1.10,nominal_side_clearance_m=.50,travel_m=4,poses=201,hits=hits,objects_checked=list(env.keys()),limits='Full imported visuals vs. full loaded basket after door opens to 100 degrees. No body, roll, swing or Unity physics.')
 (ROOT/'review/door-proof.json').write_text(json.dumps(j,indent=2))
 basket.location=(1.5,.03,.9);stage_lights();render('door-pass',(1.5,.0,1.3),3.65,165,7,696,696)
if __name__=='__main__':test(Path(sys.argv[-1]))

