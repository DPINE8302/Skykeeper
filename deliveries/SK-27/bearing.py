"""Actual lid-to-rim support by elevation sampling only. Tiny tolerances near edge vertices are excluded."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from service import *
results=[]
for L in range(3):
 t,d=setup(L)
 pot=bvh(*extract(bpy.data.objects['StewBody']));lid=bvh(*extract(bpy.data.objects['Lid']))
 supports=[]
 for a in np.linspace(0,tau,145)[:-1]:
  line=[]
  for radius in np.linspace(.122,.158,181):
   x=.84*radius*cos(a);y=-.494+radius*sin(a)
   p=pot.ray_cast((x,y,.746),(0,0,-1),.01)[0]
   q=lid.ray_cast((x,y,.737),(0,0,1),.01)[0]
   if p and q and abs(p.z-.742)<.00001 and abs(q.z-p.z)<.00001:line.append((x,y))
  assert len(line)>=3,(L,a,len(line))
  supports.append(math.dist(line[0],line[-1]))
 result=dict(lod=L,angles=len(supports),minimumSampledSupportM=round(min(supports),6),maximumSampledSupportM=round(max(supports),6))
 print('FIT',result,flush=True);results.append(result)
(P/'bearing.json').write_text(json.dumps(dict(samples=results,scope='Actual two-sided rim and underside elevation agreement at 0.742 m. 144 angle samples at each LOD, 0.2 mm radial interval along ellipse parameter. Sampled widths, not exact continuous minima.'),indent=2))
