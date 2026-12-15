"""SK-03 orchard proof with Fern’s actual TRE-02. No peer mesh is redistributed."""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion import *
def test(fn):
 clean();bpy.ops.import_scene.gltf(filepath=str(fn),import_pack_images=True)
 tree=next(o for o in bpy.context.selected_objects if o.parent is None)
 ladder=import_model(3,pos=(0,-1.70,0))
 bpy.context.view_layer.update();low=[];hits=[]
 props={o.name:bvh(*extract(o)) for o in ladder.children_recursive if o.type=='MESH'}
 track=[]
 for o in [tree,*tree.children_recursive]:
  if o.type!='MESH' or o.name.lower().startswith(('col','proxy','ucx')):continue
  q=bvh(*extract(o))
  for name,w in props.items():
   if q.overlap(w):hits.append((o.name,name))
  track.append(o.name)
 verts,_=extract(get(ladder,'Pinwork'));base=verts[abs(verts[:,2])<1e-6]
 for a in [-1,1]:
  for b in [-1,1]:
   idx=(base[:,0]*a>0)&((base[:,1]+1.70)*b>0);assert idx.any()
   low.append(rounded(base[idx].mean(axis=0)))
 rungs=np.array([get(ladder,'SOCKET_Rung%02d'%i).matrix_world.translation for i in range(1,8)])
 assert np.allclose(np.diff(rungs[:,2]),.30,atol=.0001)
 shoulder=rungs[3]+[0,.052,1.375];delta=np.array([0,-1.30,2.65])-shoulder
 reach=round(float(np.linalg.norm(delta)),5);print('Ladder:',low,hits,rungs.tolist(),reach,flush=True)
 assert not hits and reach<.65
 report=dict(SHA_TRE02=hashlib.sha256(fn.read_bytes()).hexdigest(),SHA_AGR03=hashlib.sha256((ROOT/'out/AGR-03_LOD0.glb').read_bytes()).hexdigest(),checked_tree_objects=track,
  triangleHits=hits,feetXYZ_Zup=low,rungHeights_m=rounded(rungs[:,2]),standingRung=4,shoulder_Zup=rounded(shoulder),target_Yup=[0,2.65,1.30],straightReach_m=reach,
  notes='Level test ground, upright A-frame. Shoulder model 1.375 m above rung, 52 mm forward. Not human animation, native physics, sloped grounding or safety certification.')
 (ROOT/'review/orchard-proof.json').write_text(json.dumps(report,indent=2))
 stage_lights();render('harvest',(0,-.63,1.84),4.99,41,8,842,800)
if __name__=='__main__':test(Path(sys.argv[-1]))

