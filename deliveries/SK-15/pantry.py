"""Roll the milk vessel through a real shelf opening. Verify seating, shelf release and lid lift."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from validate import *
def measure(i):
 clean();cab=import_model('HOM-03',i);socket=bpy.data.objects['SOCKET_Pitcher'].matrix_world.translation.copy()
 jug=import_model('KIT-05',i,pos=socket);bpy.context.view_layer.update()
 c={o.name:extract(o) for o in cab.children_recursive if o.type=='MESH'}
 j={o.name:extract(o) for o in jug.children_recursive if o.type=='MESH'}
 rack={k:bvh(*v) for k,v in c.items()};shell=bvh(*j['WheelThrown']);cap,idx=j['Stopper'];h,tri=j['LoopHandle']
 def coll(t,tests):
  return [name for name,b in tests.items() if len(b.overlap(t))]
 capHits=[]
 for k in range(61):
  t=bvh(cap+[0,0,k*.0015],idx);bad=coll(t,{'jug':shell,'loop':bvh(h,tri)})
  if bad:capHits.append([k,bad])
 print('Cap',i,len(capHits),capHits[:2],flush=True)
 seat=rack['FixedShelves'];contacts=[]
 bottom=j['WheelThrown'][0];lowest=bottom[bottom[:,2]<1.00401]
 for q in lowest:
  hit=seat.ray_cast(q+[0,0,.046],(0,0,-1))[0]
  if hit is not None:contacts.append(hit.z)
 assert len(lowest) and len(contacts)==len(lowest) and np.allclose(contacts,1.004)
 # Withdraw with the stopper closed; lift .009, pull .50, then raise to drinking height.
 potHits=[]
 for k in range(113):
  off=[0,-min(1,max(0,(k-10)/75))*.50,.009*min(1,k/10)+.132*max(0,(k-85)/27)]
  for name,(v,f) in j.items():
   bad=coll(bvh(v+off,f),{name:b for name,b in rack.items() if k or name!='FixedShelves'})
   if bad:potHits.append([k,name,bad])
 print('Withdraw',i,len(potHits),potHits[:2],flush=True)
 shelfHits=[];v,f=c['LiftShelf']
 # Bearing planes meet at rest; count them separately from the positive lift.
 contactsAtRest=[]
 for x in [-.57,.57]:
  p=rack['OakUprights'].ray_cast((x,-.267,1.43),(0,0,-1.))[0]
  surf=bvh(v,f).ray_cast((x,-.267,1.22),(0,0,1.))[0]
  print('Contact',i,p,surf,flush=True)
  assert p and surf and abs(p.z-surf.z)<.00001
  contactsAtRest.append(round(surf.z,5))
 for k in range(1,121):
  off=[0,-.59*max(0,k-20)/100,.044*min(1,k/20)]
  bad=coll(bvh(v+off,f),{n:b for n,b in rack.items() if n not in ('TopJars','LiftShelf')})
  if bad:shelfHits.append([k,bad])
 print('Shelf',i,len(shelfHits),shelfHits[:2],flush=True)
 return dict(LOD=i,seatedRays=len(contacts),seatHeight=round(float(min(contacts)),6),stopperLiftSampleCount=61,stopperHits=capHits,
  pitcherTravelSamples=113,pitcherHits=potHits,liftOutSamples=120,restingBearingZ=contactsAtRest,liftShelfHits=shelfHits)
if __name__=='__main__':
 tests=[measure(i) for i in range(3)]
 assert not any(x['stopperHits'] or x['pitcherHits'] or x['liftShelfHits'] for x in tests)
 (ROOT/'review/pantry.json').write_text(json.dumps(dict(tests=tests,scope='Motion order: withdraw pitcher closed; lift stopper only once free. For service remove top jars and pitcher before lifting removable shelf.'),indent=2))

