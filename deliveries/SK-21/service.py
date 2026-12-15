"""SK-21 | measure direct mesh contact, true warp/weft crossings and use sweeps."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from validate import *
P=ROOT/'review'
def setup(L=0,pull=0):
 clean()
 table=import_model('FUR-01',L)
 chair=import_model('FUR-02',L,pos=(-.108,-.75-pull,0),angle=180)
 bpy.context.view_layer.update()
 pos=bpy.data.objects['SOCKET_Bowl'].matrix_world.translation.copy()
 dish=import_model('KIT-04',L,pos=pos)
 bpy.context.view_layer.update()
 return table,chair,dish
def aggregate(obj):
 rows=[extract(o) for o in obj.children_recursive if o.type=='MESH']
 return np.vstack([v for v,f in rows]), np.vstack([f+sum(len(z[0]) for z in rows[:i]) for i,(v,f) in enumerate(rows)])
def quadlegs(v):
 xy=v[v[:,2]<.00001,:2];st=xy.mean(0)
 assert abs(v[:,2].min())<1e-5
 q=[int(((xy-st)*[x,y]>0).all(axis=1).sum()) for x in [-1,1] for y in [-1,1]]
 assert min(q)>0
 return q
def lattice(L):
 if L==2:return {'note':'Distance geometry only; solid seats instead of individual splints.'}
 out={}
 for name,a,b,m,n in [('Seat',.418,.420,12 if not L else 7,11 if not L else 7),('Back',.412,.253,12 if not L else 7,7 if not L else 4)]:
  warp,weft=[bvh(*extract(bpy.data.objects[name+r])) for r in ['Warp','Weft']]
  nHits=len(warp.overlap(weft));print('Weave',L,name,nHits,flush=True)
  assert not nHits
  spaces=[]
  for i in range(m):
   for j in range(n):
    x=(i+.5)*a/m-a/2;v=(j+.5)*b/n-b/2
    # Chair turned 180 degrees. Front of its back panel therefore faces +Y.
    src,r= ((-.108-x,-.75-v,.6),(0,0,-1)) if name=='Seat' else ((-.108-x,-.75,.683+v),(0,-1,0))
    aw,af=[q.ray_cast(src,r)[3] for q in (warp,weft)]
    assert aw and af,(i,j,aw,af)
    assert (af-aw)*(-1 if (i+j)%2 else 1)>.009,(name,i,j,aw,af)
    spaces.append(abs(af-aw))
  out[name]=dict(checkerboard=len(spaces),centerGapMin=round(min(spaces),5),overlaps=nHits)
 return out
def evaluate(L):
 t,c,d=setup(L);tv,tf=aggregate(t);cv,cf=aggregate(c);dv,df=aggregate(d)
 legs={t.name:quadlegs(tv),c.name:quadlegs(cv)}
 woven=lattice(L)
 # Ground contacts and chair swept out in 5 mm steps. Box vs box distance also bounded continuously.
 tt=bvh(tv,tf)
 gap=float(tv[:,1].min()-cv[:,1].max());assert gap>.024
 touch=sum(len(tt.overlap(bvh(cv-[0,h,0],cf))) for h in np.linspace(0,.60,121))
 assert not touch
 # Validate direct support by casting from the tabletop towards the actual footprint.
 top=bvh(*extract(bpy.data.objects['BreadboardTop']))
 points=dv[dv[:,2]<.79401]
 assert len(points)>4 and abs(dv[:,2].min()-.794)<.00001
 delta=[]
 for pt in points:
  p,n,idx,l=top.ray_cast(pt+[0,0,.03],(0,0,-1))
  assert p is not None and n.z>.999
  delta.append(abs(pt[2]-p.z))
 assert max(delta)<1e-5
 base=bpy.data.objects['SOCKET_Bowl'].matrix_world.translation
 vessel=bvh(dv,df)
 center,normal,_,dist=vessel.ray_cast(base+V((0,0,.2)),(0,0,-1))
 assert .02<center.z-base.z<.030 and normal.z>.999
 depth=.140-(center.z-base.z)
 # Note that exact coplanar contact at zero displacement is expected; test positive lifts only.
 heights=np.linspace(.001,.24,120)
 bowlHits=sum(len(tt.overlap(bvh(dv+[0,0,h],df))) for h in heights)
 assert not bowlHits
 # Knee and shin fit trial only. Orthogonal, non-human box clearance, excludes chair and collision proxies.
 def kneebox(mins,maxs):
  x0,y0,z0=mins;x1,y1,z1=maxs
  vv=np.array([(x,y,z) for z in [z0,z1] for y in [y0,y1] for x in [x0,x1]])
  ff=np.array([[0,1,3],[0,3,2],[4,5,7],[4,7,6],[0,4,5],[0,5,1],[2,6,7],[2,7,3],[0,2,6],[0,6,4],[1,3,7],[1,7,5]])
  assert not tt.overlap(bvh(vv,ff))
  assert not np.any(np.all((tv>=mins)&(tv<=maxs),axis=1))
  return [mins,maxs]
 knee=kneebox([-.288,-.59,.458],[.072,-.202,.609])
 shin=kneebox([-.288,-.45,.004],[.072,-.166,.453])
 return dict(lod=L,groundSamples=legs,woven=woven,chairSlideSteps=121,travelM=.60,minChairToTableM=round(gap,5),chairHits=touch,
  footContactVertices=len(points),maxGapM=round(float(max(delta)),8),dishDepthM=round(depth,5),bowlLiftSteps=len(heights),bowlHits=bowlHits,legClearanceBoxes=[knee,shin])
if __name__=='__main__':
 rows=[evaluate(L) for L in range(3)]
 print('FIT',rows,flush=True)
 (P/'service.json').write_text(json.dumps(dict(stats=rows,scope='Mesh geometry only in local Blender XYZ. No IK, collider import or gameplay claim. Weave test is over/under at intersections and all-triangle warp-vs-weft exclusion. The far LOD uses filled seats.'),indent=2))
