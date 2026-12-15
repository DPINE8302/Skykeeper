"""SK-33 lofted cover, true contact and vault volume checks from clean Blender imports."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from validate import *
P=ROOT/'review'
def setup(L=0):
 clean();oven=import_model('HOM-02',L);bpy.context.view_layer.update()
 point=bpy.data.objects['SOCKET_Crock'].matrix_world.translation.copy()
 crock=import_model('KIT-02',L,pos=point);bpy.context.view_layer.update()
 return oven,crock
def aggregate(obj,skip=()):
 rows=[extract(o) for o in obj.children_recursive if o.type=='MESH' and o.name not in skip]
 return np.vstack([v for v,f in rows]),np.vstack([f+sum(len(z[0]) for z in rows[:i]) for i,(v,f) in enumerate(rows)])
def cover():
 lv,lf=extract(bpy.data.objects['BreadLid']);hv,hf=extract(bpy.data.objects['PullHandle'])
 return np.vstack([lv,hv]),np.vstack([lf,hf+len(lv)])
def moves():
 # Exclude the two intended contact poses from triangle exclusion tests.
 return [(0,z) for z in np.linspace(.0001,.09,19)]+[(x,.09) for x in np.linspace(.005,.462,93)]+[(.462,z) for z in np.linspace(.085,-.1659,52)]
def test(L):
 o,c=setup(L);ov,of=aggregate(o);cv,cf=extract(bpy.data.objects['BreadJar']);lv,lf=cover()
 assert abs(ov[:,2].min())<1e-5 and abs(ov[:,1].max())<1e-5
 assert bpy.data.objects['SOCKET_Grip'].parent.name=='BreadLid'
 assert bpy.data.objects['PullHandle'].parent.name=='BreadLid'
 top=bvh(*extract(bpy.data.objects['OvenApron']))
 def support(points):
  feet=points[points[:,2]<.92501]
  assert len(feet)>4
  for f in feet:
   p,n,_,_=top.ray_cast(f+[0,0,.017],(0,0,-1))
   assert p and n.z>.999 and abs(f[2]-p.z)<.00001
  return len(feet)
 jarFeet=support(cv);coverFeet=support(lv-[.462,0,.166])
 jar=bvh(cv,cf);vault=bvh(ov,of);lid=bvh(lv,lf);hits=0;outer=0
 for x,z in moves():
  target=bvh(lv+[-x,0,z],lf)
  hits+=len(jar.overlap(target));outer+=len(vault.overlap(target))
 print('FIT assembly',L,jarFeet,coverFeet,hits,outer,flush=True)
 # Sample the closed rolled rim against the underside, 144 sectors.
 widths=[]
 for a in np.linspace(0,tau,145)[:-1]:
  line=[]
  for rad in np.linspace(.142,.19,121):
   x=.77+rad*cos(a);y=-1.55+rad*sin(a)
   p=jar.ray_cast((x,y,1.11),(0,0,-1),.011)[0]
   q=lid.ray_cast((x,y,1.10),(0,0,1),.011)[0]
   if p and q and abs(p.z-1.105)<1e-5 and abs(q.z-p.z)<1e-5:line.append(rad)
  assert len(line)>2,(L,a,len(line))
  widths.append(max(line)-min(line))
 # A 28 mm diameter ray bundle tests the handle eye front to back.
 eye=0
 for radius in [.014,.013,.012,.011,.010]:
  if not any(lid.ray_cast((.77+radius*cos(a),-1.60,1.162+radius*sin(a)),(0,1,0),.10)[0] is not None for a in np.linspace(0,tau,33)[:-1]):
   eye=radius;break
 print('FIT bearing',L,min(widths),eye,flush=True)
 # Bread envelope only, not a third model. Loose 500 x 400 x 115 mm through a real aperture.
 faces=np.array([[0,1,3],[0,3,2],[4,5,7],[4,7,6],[0,4,5],[0,5,1],[2,6,7],[2,7,3],[0,2,6],[0,6,4],[1,3,7],[1,7,5]])
 blocked=0
 for y in np.linspace(-2.07,-.502,113):
  low=np.array([-.47,y-.20,.955]);high=np.array([.03,y+.20,1.070])
  v=np.array([(i,j,k) for k in [low[2],high[2]] for j in [low[1],high[1]] for i in [low[0],high[0]]])
  bread=bvh(v,faces)
  blocked+=len(vault.overlap(bread))+len(jar.overlap(bread))+len(bvh(lv-[.462,0,.166],lf).overlap(bread))
  assert not np.any(np.all((ov>low)&(ov<high),axis=1))
 print('FIT vault',L,blocked,flush=True)
 return dict(lod=L,jarContactVertices=jarFeet,parkedContactVertices=coverFeet,sweepSamples=len(moves()),jarHits=hits,ovenHits=outer,closedRimAngles=len(widths),minRimWidthM=round(min(widths),6),handleProbeRadiusM=eye,breadSteps=113,breadHits=blocked)
if __name__=='__main__':
 rows=[test(k) for k in range(3)]
 (P/'service.json').write_text(json.dumps(dict(stats=rows,scope='Imported triangles; boot and parked lid support at 0.925 m; BVH excludes only positive separation samples; open bread envelope mathematical only. Rim width at radial 0.4 mm spacing.'),indent=2))
 for r in rows:assert not (r['jarHits'] or r['ovenHits'] or r['breadHits']) and r['handleProbeRadiusM']>=.01
