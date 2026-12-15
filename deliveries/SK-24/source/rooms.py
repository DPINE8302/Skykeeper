"""Two schematic fit studies made directly from the Atlas room and door-centre arrays."""
from plate import D,title,Image,ImageDraw,np,json
import math
meta=json.loads((D/'source'/'stages.json').read_text())
radius=.32;R=1.539;ceiling=3.017;thick=.1
fixtures={
 'M-08':((7.5,4.5),[(10.5,0),(10.5,7.15),(4.5,7.15),(4.5,9)],[(10.5,4.428),(8.78,4.428)]),
 'K-15':((3,10.5),[(1.5,0),(1.5,4.5),(6,4.5)],[(3,4.5),(5.20,4.5),(5.20,10.428),(4.28,10.428)])}
def distance(a,b,c,d):
 # Each segment in the room data and proposed route is axis-aligned. Distance of their AABBs is exact.
 assert (a[0]==b[0] or a[1]==b[1]) and (c[0]==d[0] or c[1]==d[1])
 return math.hypot(*(max(0,min(a[i],b[i])-max(c[i],d[i]),min(c[i],d[i])-max(a[i],b[i])) for i in range(2)))
def edges(seq):return list(zip(seq[:-1],seq[1:]))
teal='#157d79';navy='#1a344e';blue='#365e88';gold='#b57731';dark='#674221';snow='#fcf8eb'
paper=Image.new('RGB',(2000,1710),snow);g=ImageDraw.Draw(paper)
def txt(*args):return title(g,*args)
txt(70,42,'MORNING TRANSIT   /   Room studies',48,navy);txt(1930,57,'SK–24   •   AST–02    /    Not world placements',25,gold,'ra')
txt(70,118,'Both plans at the same scale. +Z inward, toward the top. Full 1.539 m radius motion reserve in blue; approach in gold.',24,teal)
results=[]
for i,(tag,(c,route,branch)) in enumerate(fixtures.items()):
 p=meta['plans'][tag];walls=[(s[:2],s[2:])for s in p['segments']]
 assert route[0]==(p['doorX'],0) and route[-1]==tuple(p['openings'][0][2:])
 assert math.dist(branch[-1],(c[0]+1.28,c[1]-.072))<1e-6
 assert any(distance(a,b,branch[0],branch[0])==0 for a,b in edges(route))
 free_path=edges(route)+edges(branch)[:-1]
 wall=min(distance(a,b,u,v)for a,b in edges(route)+edges(branch)for u,v in walls)-thick-radius
 margin=min(distance(a,b,c,c)for a,b in free_path)-R-radius
 locked=branch[-1][0]-c[0]-.9-radius
 assert branch[-2][0]>branch[-1][0] and branch[-1][1]==branch[-2][1]
 gap=min(distance(c,c,u,v)for u,v in walls)-thick-R
 overhead=p['wallHeight']-ceiling
 assert min(wall,margin,locked,gap,overhead)>0
 results.append(dict(id=tag,centre=c,entry_records=route,approach=branch,last_segment_mode='yaw must remain locked at 0 until player leaves',min_wall_body_margin=wall,free_path_min_body_to_sweep=margin,locked_path_min_body_to_fixed_x=locked,sweep_to_wall=gap,top_to_wall_datum=overhead))
 x=70+i*985;y=1280;K=48
 def f(x0,z0):return (x+x0*K,y-z0*K)
 def circle(v,r,color,outline=None):
  a,b=v;g.ellipse([f(a-r,b+r),f(a+r,b-r)],fill=color,outline=outline,width=3)
 txt(x,198,tag+'   /   '+p['name'],31,navy)
 for j,room in enumerate(p['rooms']):
  a,b,w,d=room['rect'];g.rectangle([f(a,b+d),f(a+w,b)],fill='#ece7d9' if j else '#deebe4')
  if j:txt(*f(a+w*.5,b+d*.5),room['label'],21,navy,'mm')
  else:txt(*f(a+.42,b+d-.71),room['label']+'   '+str(w)+' × '+str(d)+' m',17,teal,'lm')
 for a,b in walls:g.line([f(*a),f(*b)],fill=navy,width=10)
 circle(c,R,'#b2cee6',blue)
 circle(c,.9,'#779abd',navy)
 a,b=c
 g.rounded_rectangle([f(a-.275,b+1.50),f(a+.275,b-1.50)],radius=8,fill=navy)
 g.rectangle([f(a-.34,b+1.50),f(a+.34,b+1.18)],fill=gold)
 for seq,col in [(route,teal),(branch,gold)]:
  g.line([f(*a)for a in seq],fill=col,width=8,joint='curve')
  for v in seq:circle(v,.109,col)
 circle(branch[-1],radius,'#fce6b2',dark)
 txt(*f(*route[0]),'↑',30,teal,'ma')
 txt(x,1337,'Proposed floor centre   '+str(c)+' m',25,navy)
 txt(x,1377,'Sweep → wall    %.3f m      •      Path → sweep    %.3f m'%(gap,margin),23,blue)
 txt(x,1417,'Body → wall    %.3f m      •      Locked station    %.3f m'%(wall,locked),23,dark)
g.line([(70,1493),(1930,1493)],fill='#d3be9a',width=3)
txt(70,1528,'The last approach segment enters the free-pan envelope. Lock yaw at 0° before approach, then return to the start of that segment.',23,navy)
txt(70,1571,'Plan test only   /   0.32 m body radius, 0.10 m wall allowance. Clear wall datum 3.60 m; motion top ≤ 3.017 m. No opening or roof fit claimed.',22,navy)
txt(70,1615,'Not present: doors in motion, dressing, floor offsets, terrain, other occupants, canopy and celestial sightlines. CORE validates physically.',22,teal)
paper.save(D/'qa'/'room-reserve.png')
(D/'qa'/'rooms.json').write_text(json.dumps(dict(radius=radius,shell=R,wall_half=thick,max_height=ceiling,fixtures=results),indent=2))
print(results)
