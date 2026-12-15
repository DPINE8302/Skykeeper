"""M-09 schematic from Atlas wall segments. All suggested placement coordinates stay inside this test."""
from motion import *
from math import hypot,radians,sin,cos
meta=json.loads((D/'source'/'study.json').read_text());b=meta['plan'];dim=meta['boxes']
body=.32;centre=(3,12.66);wall=meta['wall']*.5
places={'FUR-01':centre,'FUR-07':(1.46,12.66),'FUR-09':(.42,13.24),'LMP-03':(1.46,12.66)}
eye=1.612;axis=.257;stand=eye-axis;high=stand-dim['FUR-01'][1]
work=(3,13.495);scope=(3,centre[1]+.06)
walls=[(s[:2],s[2:])for s in b['segments']]
route=[(b['doorX'],0),tuple(b['openings'][0][2:]),(19.5,10.5),tuple(b['openings'][2][2:]),(4.76,10.5),(4.76,work[1]),work]
assert b['rooms'][1]['label']=='Receiving' and b['rooms'][2]['label']=='Felt table' and b['rooms'][3]['label']=='Repair'
def gap(a,b,x,y):
 return hypot(*(max(0,min(a[i],b[i])-max(x[i],y[i]),min(x[i],y[i])-max(a[i],b[i]))for i in range(2)))
def rect(k):
 x,z=places[k];w,h,d=dim[k]
 if k=='FUR-09':w,d=d,w
 return (x-.5*w,z-.5*d),(x+.5*w,z+.5*d)
def seg(a):return list(zip(a[:-1],a[1:]))
floor=[k for k in places if k!='LMP-03']
def margin(a,v):
 wm=min(gap(a,v,x,y)-wall-body for x,y in walls);fm=min(gap(a,v,*rect(k))-body for k in floor)
 return [wm,fm]
legs=[dict(start=x,end=z,wallAndObjectBodyMargin=margin(x,z),length=math.dist(x,z))for x,z in seg(route)]
length=sum(leg['length']for leg in legs)
low=min(leg['wallAndObjectBodyMargin'][0]for leg in legs);furn=min(leg['wallAndObjectBodyMargin'][1]for leg in legs)
fit=min(gap(*rect(k),x,y)-wall for x,y in walls for k in floor)
mating=min(gap(*rect(v),*rect(k)) for v in floor for k in floor if v!=k)
outer=.303;rim_clearance=dim['FUR-01'][2]*.5-.060-outer
assert min(furn,low,fit,mating,rim_clearance)>.05
navy='#23394c';bronze='#996128';green='#0d7f78';shell='#fffaf0';ochre='#dcb671'
W,H=2040,1400
im=Image.new('RGB',(W,H),shell);g=ImageDraw.Draw(im)
def text(*args):return title(g,*args)
text(64,43,'MERIDIAN HOUSE    /    M-09 circulation study',45)
text(1970,64,'AST–06 only    •    local XZ, metres',25,bronze,'ra')
text(64,137,'The nearest exterior door leads to Receiving. The route turns across Repair before entering the Felt table room.',24,green)
def plan(q,size,main):
 def line(a,v,c,w):g.line([q(*a),q(*v)],fill=c,width=w)
 def disc(v,r,c,edge=navy):
  x,z=v;g.ellipse([q(x-r,z+r),q(x+r,z-r)],fill=c,outline=edge,width=2)
 for i,room in enumerate(b['rooms']):
  if not main and i!=2:continue
  x,z,w,d=room['rect'];g.rectangle([q(x,z+d),q(x+w,z)],fill='#dcece7'if i==2 else'#ede9de')
  if main:
   at=q(x+w*.5,z+d*.48)
   if i==2:at=q(.64,9.62)
   if i==1:at=q(21.5,4.5)
   text(*at,room['label'],23,navy,'lm'if i==2 else'mm')
 for a,v in walls:
  if main:line(a,v,navy,10)
  elif a[1]==v[1]and a[1]in (9,15):line((0,a[1]),(6,a[1]),navy,13)
 if not main:
  for a,v in [((0,9),(0,15)),((6,9),(6,9.75)),((6,11.25),(6,15))]:line(a,v,navy,13)
 for k in floor:
  (x,z),(w,d)=rect(k);g.rectangle([q(x,d),q(w,z)],fill='#607f8e'if k=='FUR-01' else'#a78d6a',outline=navy,width=2)
 disc(scope,outer,ochre,navy)
 if not main:
  text(*q(3,12.035),'FUR–01',19,navy,'ma')
  text(*q(.736,13.55),'Shelf',18,navy);text(*q(1.48,12.16),'Stool',19,navy,'ma')
  text(*q(2.8,14.54),'Felt table    /    6 × 6 m',24,navy,'mm')
  text(*q(3.005,14.143),'0.555 m removable lift',20,bronze,'mm')
  line((3,12.66),(3,9.105),bronze,2)
 route0=route if main else route[3:]
 for a,v in seg(route0):line(a,v,green,8)
 disc(work,body,'#f4d89e',green)
 if main:disc(route[0],.22,green)
 else:text(*q(3.38,13.86),'Eye 1.612',17,green,'lm')
plan(lambda x,z:(67+x*50,1022-z*50),50,True)
plan(lambda x,z:(1346+x*100,912-(z-9)*100),100,False)
text(66,1081,f'Route length   {length:.3f} m     /     Standing cylinder Ø0.640 m     /     Wall margin   {low:.3f} m     /     Furniture margin   {furn:.3f} m',26,navy)
text(66,1141,'Box studies only. Trestle table 1.80 × 0.80 × 0.90 m. The normal tabletop gives a 1.057 m axis, too low for the reference standing eye.',23,navy)
text(66,1195,'The removable lift brings the sight centre to 1.612 m. The room wall ends the view: no external target, aperture or puzzle is assumed.',23,green)
text(66,1260,'No navmesh, animated doors, set dressing, sloped floor, crowd or native character proof. The disc has no assigned room and is not placed here.',22,bronze)
text(66,1310,'Proposed engineering fixture only. CORE verifies case support, seated and standing visibility, actual path and all dimensions after import.',20,navy)
im.save(D/'qa'/'M-09-plan.png')
result=dict(room='M-09',order='Receiving > Repair > Felt table',body_radius=body,wall_half=wall,schematic_centres=places,table_scope_centre=scope,station=work,axis_on_bare_table=.8+axis,standing_riser=high,final_axis=eye,reach_to_rim=work[1]-scope[1]-.30,clear_to_edge=rim_clearance,wall_clearance=low,fixture_clearance=furn,object_to_object=mating,object_to_wall=fit,room_path_length=length,segments=legs)
(D/'qa'/'M-09.json').write_text(json.dumps(result,indent=2));print(result)
