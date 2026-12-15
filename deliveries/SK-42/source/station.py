"""Front and plan check of the evaluated review stage, from the two actual v001 meshes."""
from motion import *
walk=json.loads((D/'qa'/'walk.json').read_text())
blue='#1d3a50';green='#006e68';gold='#9d6329';clay='#a3794e';pearl='#faf8f1';sand='#ecdfc9';amber='#f3ab40'
eye=1.612;mount_x=(-.539,.499);wall=(-.125,-.044)
use=[];targets=[0,3]
for i,a in enumerate(json.loads((D/'qa'/'reimport.json').read_text())):
 if i not in targets:continue
 x,y,z=a['nodes']['Socket_Use']
 use.append(dict(id=a['file'][:6],eye=eye,mount_X=mount_x[i//3],mount_Y=eye,mount_Z=[0,.031][i//3],use_at_Y=round(y+eye,4),to_touch_XZ=round(math.hypot(x,.620-z),5),to_front_face=.620-a['bounds'][2][1]-.320))
assert [p['use_at_Y']for p in use]==[1.436,1.329]
paper=Image.new('RGB',(1960,1400),pearl);g=ImageDraw.Draw(paper)
def text(*args):return title(g,*args)
text(52,36,'FIRST MEASURE    /    Keeper station',47,blue)
text(1900,54,'SK–42     •     M4     /     metres',25,gold,'ra')
text(54,124,'Two freestanding studies in one temporary fixture. Eye line 1.612 m. Neither instrument requires a roof or a fitted room.',24,green)
text(54,207,'FRONT    /    common scale',28,blue)
text(998,207,'PLAN    /    wall and 0.640 m body',28,blue)
px,py=51,263;size=876;span=3.52;s=size/span;cy=1.65
def front(x,y):return round(px+size/2+(x-.237)*s),round(py+size/2+(cy-y)*s)
def draw(pts,c,w):g.line([front(*p)for p in pts],fill=c,width=w,joint='curve')
def dot(x,y,r,c):g.ellipse([front(x-r,y+r),front(x+r,y-r)],fill=c)
combined=[]
for k in [0,1]:
 for p,n,uv,idx,t in [pose(0,34,-28),pose(1,-67.5,108)][k]:
  combined.append((p+np.array((mount_x[k]-.237,eye,[0,.031][k])),n,uv,idx,t))
paper.paste(frame(combined,(0,0,1),span,cy,False,S=2232,size=size),(px,py))
draw([(-1.523,0),(1.997,0)],blue,4)
for i,(x,h,label)in enumerate([(-1.20,3.112,'3.112'),(-.92,.112,'0.112'),(1.72,1.8,'1.80')]):
 draw([(x,0),(x,h)],gold,2)
 for a in (0,h):draw([(x-.035,a),(x+.035,a)],gold,3)
 if i==1:text(*front(-1.46,.248),label,20,gold,'lm')
 else:text(*front(x-.14,h+.115),label,21,gold,'lm')
for x in [-1.44+j*.068 for j in range(48)]:
 if abs(x+.539)>.154 and abs(x-.499)>.33:draw([(x,eye),(x+.033,eye)],green,3)
text(*front(-1.39,1.825),'1.612',19,green)
# Standing side scale, not an IK or clothing proxy.
x=1.245;y=eye
dot(x+.03,y+.057,.126,blue)
draw([(x+.03,y-.01),(x+.04,y-.408),(x+.04,y-.686)],blue,61)
for u in [-1,1]:draw([(x+.033,y-.608),(x+.098*u,.467),(x+.105*u,.061),(x+.105*u-.120,.061)],blue,36)
draw([(x+.037,y-.168),(x-.035,y-.446),(x-.161,y-.534)],'#607f92',25)
dot(x-.049,y,.016,amber)
for x0,y0,t in [(-.527,3.275,'AST–07'),(.499,2.137,'AST–09')]:text(*front(x0,y0),t,21,blue,'mm')
text(*front(.499,1.119),'Touch 1.329',19,gold,'mm')
text(*front(-.321,1.378),'Use 1.436',18,gold,'lm')
text(*front(.548,.497),'Sill offset 0.112 m',20,green,'mm')
text(*front(.548,.342),'Front faces +Z',19,green,'mm')
# Draw gallery plan. The line offsets below are from the measured first-hit tests.
scale=243
def plan(x,z):return round(1449+x*scale),round(359+z*scale)
def plank(a,b,c,d,k):g.rectangle([plan(a,b),plan(c,d)],fill=k)
def band(a,b,c,w):g.line([plan(*a),plan(*b)],fill=c,width=w)
def roundel(x,y,r,c,line=None,w=2):g.ellipse([plan(x-r,y-r),plan(x+r,y+r)],fill=c,outline=line,width=w)
plank(-1.857,-.395,1.857,3.207,'#f0ede3')
plank(-1.857,-.335,1.857,.2055,'#d9cab0')
plank(-1.857,-.335,1.857,-.082,'#c4ab84')
for side in [-1,1]:
 roundel(side*1.513,.074,.356,'#a99272')
plank(-.689,-.125,-.389,.125,blue);plank(.199,-.044,.799,.106,blue)
for seg in walk['segments']:
 band(seg['fromXZ'],seg['toXZ'],'#bcdcd6',round(.640*scale))
 for p in ('fromXZ','toXZ'):roundel(*seg[p],.320,'#bcdcd6')
for v in walk['samples']:
 x=-.539+v['offset']
 for a,b in v['rangesZ']:band((x,a),(x,b),amber,3)
for seg in walk['segments']:band(seg['fromXZ'],seg['toXZ'],green,4)
for x,z in [(-.539,.620),(.499,.651)]:
 roundel(x,z,.320,None,green,2);roundel(x,z,.028,green)
for x,z,t in [(-.539,2.763,'Enter'),(.499,2.763,'Leave'),(-.539,-.228,'Slit'),(.499,-.228,'Wheel')]:text(*plan(x,z),t,21,blue,'mm')
text(*plan(.024,1.26),'1.038 m',20,green,'mm')
text(*plan(-1.30,1.81),'Daylight',20,gold,'mm')
band((-1.05,1.81),(-.55,1.81),gold,2)
text(*plan(-.06,3.04),'Axis-aligned path    /    4.598 m',23,green,'mm')
text(54,1170,'Minimum margin 94.5 mm to the fixture plinth. Body path checked against triangle bounds in the evaluated review scene, not a navmesh.',23,blue)
text(54,1226,'Gold floor samples follow actual simulated direct light: first at Z 0.443 m, last 1.876 m. The two moving hoops interrupt the line.',23,gold)
text(54,1282,'The wheel bore faces a mounting panel. Its own mesh is open but it is not a second window. No coupling, final site or native controls.',23,blue)
text(54,1340,'Standing figure for scale only. Clearance test uses a 1.80 m body, ignores floor relief at or below 3 mm and assumes a single user.',19,green)
paper.save(D/'qa'/'station.png');(D/'qa'/'station.json').write_text(json.dumps(use,indent=2));print(use)
