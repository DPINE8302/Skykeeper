"""SK-39 stack, loading and empty slide checks from clean Blender imports."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from validate import *
P=ROOT/'review'
def setup(L=0):
 clean();s=import_model('AGR-06',L);c=import_model('AGR-08',L);bpy.context.view_layer.update()
 return s,c
def aggregate(obj,skip=()):
 rows=[extract(o) for o in obj.children_recursive if o.type=='MESH' and o.name not in skip]
 return np.vstack([v for v,f in rows]),np.vstack([f+sum(len(z[0]) for z in rows[:i]) for i,(v,f) in enumerate(rows)])

def test(L):
 t,d=setup(L);checks=[];clear=samples=grip=ports=loaded=0;minseat=1.
 for item in [t,d]:
  screen=item==t
  parts=sorted([o for o in item.children if o.name.startswith("Slide_")],key=lambda v:v.name)
  assert len(parts)==(2 if screen else 6)
  for carriage in parts:
   label=carriage.name[6:];empty=[o for o in carriage.children if o.type=='MESH' and not o.name.startswith(('Harvest','Seed'))]
   assert len(empty)==1
   payload=[o for o in carriage.children if o.name.startswith(('Harvest','Seed'))]
   ev,ef=extract(empty[0]);pv,pf=aggregate(carriage)
   fixed,fi=aggregate(item,skip=[o.name for o in carriage.children])
   shell=bvh(fixed,fi)
   pos=carriage.matrix_world.translation.copy()
   stroke=.29 if screen else .298
   reset=stroke if screen else .545
   hit=reaches=0;maxreach=0.;mintrack=1.
   pull=bpy.data.objects['SOCKET_'+label+'_pull'].matrix_world.translation
   # Single-part activation. The user crouches for low bins and extends the arm while drawing back.
   for loadedMode in [False,True] if payload else [False]:
    length=stroke if loadedMode else reset
    v,f=(pv,pf) if loadedMode else (ev,ef)
    for amount in np.linspace(0,length,math.ceil(length/.005)+1):
     state=v-[0,amount,0]
     h=len(shell.overlap(bvh(state,f)))
     if h:print('motion collision',label,round(amount,4),h)
     hit+=h;samples+=1;loaded+=int(loadedMode)
     if amount<=stroke+1e-5:
      a=pull+V((0,-amount,0));shoulder=V((pull.x,-.925,pull.z+.15))
      u=a-shoulder
      reaches+=int(shell.ray_cast(shoulder,u.normalized(),u.length)[0] is not None)
      maxreach=max(maxreach,u.length);grip+=1
   # Inspect the nominal 2 mm running gap under the tray/drawer in both states.
   seats=[]
   for amount in (0,stroke):
    for off in [-.610,.610] if screen else [-.18,.18]:
     p=pos+V((off,-.147,.001))
     # The test point lies in the geometric overlap of the runner and carriage.
     q,normal,_,_=shell.ray_cast(p,-Z)
     assert q and normal.z>.99 and abs(pos.z-q.z-.002)<.00001,(label,q,pos,normal)
     g=bvh(ev-[0,amount,0],ef)
     vv,_,_,_=g.ray_cast(q+Z*.0001,Z,.05)
     assert vv and abs(vv.z-q.z-.002)<1e-5,(label,vv,q)
     seats.append(vv.z-q.z)
   # A modelled approach cylinder over an emptied front bay from 0.365 m above,
   # sampled along outside generators and centre. Stop 4 mm above the slat/bed.
   dropHeight=pos.z+(.032 if screen else .022 if L<2 else 0)
   point=V((pos.x,-stroke-.11,dropHeight+.004))
   probe=bvh(ev-[0,stroke,0],ef)
   for offset in [V((.058*cos(a),.058*sin(a),0)) for a in np.linspace(0,2*pi,32,endpoint=False)]+[V((0,0,0))]:
    start=point+offset+Z*.365
    for test in [probe,shell]:
     if test.ray_cast(start,-Z,.365)[0]:reaches+=1
    ports+=1
   # The selected upper-right card remains attached to the frame when withdrawing.
   if label=='East3':
    assert bpy.data.objects['TAG_Cloudwood'].parent==d
    assert (ev[:,1].max()-reset)<fixed[:,1].min()+.00001
   checks.append(dict(name=label,pitch=.444 if screen else .313,pullHeight=round(pull.z,5),
     floorM=round(dropHeight,5),fillTopM=round(float(extract(payload[0])[0][:,2].max()),5) if payload else None,
     maxReachM=round(maxreach,5),shoulderHeight=round(shoulder.z,5),strokeM=stroke,emptyTravelM=reset,
     guideM=round(min(seats),6),railPurchaseM=round(float(ev[:,1].max()-stroke+(.252 if screen else .2475)),4),
     hits=hit,rayHits=reaches))
 print('FIT',L,samples,loaded,grip,ports,[(q['name'],q['hits'],q['rayHits']) for q in checks],flush=True)
 assert all(a['maxReachM']<.65 and not(a['hits'] or a['rayHits']) for a in checks)
 return dict(lod=L,samples=samples,withCargo=loaded,gripRays=grip,dropRays=ports,inspect=checks)
if __name__=='__main__':
 a=[test(i) for i in range(3)]
 (P/'service.json').write_text(json.dumps(dict(stats=a,method="Fresh GLB, single carriage vs static frame and other closed slides; ≤5 mm increments. Empty drawers can be taken out past 298 mm, support required. Test player shoulder heights are crouch proxies. LOD2 is distant silhouette only. No live animation, physics or rig claim."),indent=2))

