"""Hearth service. Validate direct GLB contact and independent handle and lid clearance."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from validate import *
P=ROOT/'review'
def setup(L=0):
 clean()
 stove=import_model('HOM-01',L);bpy.context.view_layer.update()
 point=bpy.data.objects['SOCKET_Stew'].matrix_world.translation.copy()
 pot=import_model('KIT-03',L,pos=point);bpy.context.view_layer.update()
 return stove,pot
def aggregate(obj,skip=()):
 rows=[extract(o) for o in obj.children_recursive if o.type=='MESH' and o.name not in skip]
 return np.vstack([v for v,f in rows]),np.vstack([f+sum(len(z[0]) for z in rows[:i]) for i,(v,f) in enumerate(rows)])
def evaluse(L):
 stove,pot=setup(L)
 tv,tf=aggregate(stove);pv,pf=aggregate(pot)
 assert abs(tv[:,2].min())<1e-5 and abs(tv[:,1].max())<1e-5 and abs(pv[:,2].min()-.56)<1e-5
 hob=bvh(*extract(bpy.data.objects['BridgeHob']))
 foot=pv[pv[:,2]<.56001]
 samples=[]
 for pt in foot:
  p,n,idx,l=hob.ray_cast(pt+[0,0,.018],(0,0,-1))
  assert p is not None and n.z>.999
  samples.append(abs(pt[2]-p.z))
 assert len(samples) and max(samples)<1e-5
 sv,sf=aggregate(pot,['Lid'])
 lidv,lidf=extract(bpy.data.objects['Lid'])
 env=bvh(tv,tf);potbody=bvh(sv,sf);lidHits=0
 distances=[]
 for side in (-1,1):
  c=(.168*side,-.494,.56+.151)
  a=potbody.find_nearest(c)[3];distances.append(round(a,6))
 # Both ears share a test bore; it's intentionally not a full hand fit.
 # Probe the loop eye with a parallel bundle, not just the socket position.
 bore=[]
 for side in (-1,1):
  clear=0
  for rad in [.012,.011,.010,.009,.008,.007,.006,.005,.004]:
   passall=True
   for j in range(24):
    a=tau*j/24
    if potbody.ray_cast((.168*side+rad*cos(a),-.57,.711+rad*sin(a)),(0,1,0),.15)[0] is not None:passall=False
   if passall:clear=rad;break
  bore.append(clear)
 print('FIT loops',L,distances,bore,flush=True)
 for h in np.linspace(.0001,.21,85):lidHits+=len(potbody.overlap(bvh(lidv+[0,0,h],lidf)))
 print('FIT lid hits',L,lidHits,flush=True)
 # Also prove lid-first removal with the pot standing independently. Lift, then slide.
 assert bpy.data.objects['SOCKET_Lid'].parent.name=='Lid'
 lidFirst=0
 for h in np.linspace(.0001,.042,21):
  shifted=bvh(lidv+[0,0,h],lidf)
  lidFirst+=len(potbody.overlap(shifted))+len(env.overlap(shifted))
 for dy in np.linspace(0,.54,109):
  shifted=bvh(lidv+[0,-dy,.042],lidf)
  lidFirst+=len(potbody.overlap(shifted))+len(env.overlap(shifted))
 assert not lidFirst
 # Lift the lidded pot by 32 mm and withdraw into the room. Only then lift the lid.
 steps=0;hits=0
 for dz in np.linspace(.0001,.032,20):hits+=len(env.overlap(bvh(pv+[0,0,dz],pf)));steps+=1
 for dy in np.linspace(0,.54,109):hits+=len(env.overlap(bvh(pv+[0,-dy,.032],pf)));steps+=1
 for h in np.linspace(.0001,.21,85):hits+=len(env.overlap(bvh(lidv+[0,-.54,.032+h],lidf)));steps+=1
 p,n,idx,l=env.ray_cast((0,-.494,.8521),(0,0,1))
 assert p is not None
 overhead=float(p.z-.852)
 print('FIT sweep',L,steps,hits,overhead,flush=True)
 return dict(lod=L,bearingVertices=len(samples),maxGapM=round(float(max(samples)),8),eyeNearestM=distances,loopProbeRadiiM=bore,lidFirstSteps=130,lidFirstHits=lidFirst,lidSteps=85,lidHits=lidHits,clearanceSteps=steps,stoveHits=hits,overheadM=round(overhead,6))
if __name__=='__main__':
 rows=[evaluse(L) for L in range(3)]
 (P/'service.json').write_text(json.dumps(dict(stats=rows,scope='Actual GLB contacts. Bore radii are 24 rays along Y in Blender, not a grasp solver. Excludes rig and fire effects.'),indent=2))
 for row in rows:
  assert not row['lidHits'] and not row['stoveHits'] and min(row['loopProbeRadiiM'])>=.008 and row['overheadM']>.040

