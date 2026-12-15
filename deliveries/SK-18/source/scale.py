"""GLB and reopened review fixture at a common scale, with independent measurement enlargements."""
from plate import *
j=json.loads((D/'qa'/'stage.json').read_text());marks=json.loads((D/'qa'/'register.json').read_text())
navy='#172e46';brass='#926131';teal='#166a67';paper='#fbf8ef';fog='#f0ede3'
im=Image.new('RGB',(1920,1260),paper);g=ImageDraw.Draw(im)
def t(x,y,s,h=22,c=navy,a='la'):title(g,x,y,s,h,c,a)
t(64,43,'STILL POOL    /    Instruments at arm’s length',43)
t(1850,58,'SK–18     •     M–06   /   M4',28,brass,'ra')
t(64,136,'01     Imported pair     /     shared scale',24,teal)
t(1155,136,'02     Enlarged reading windows',24,teal)
g.rectangle((64,193,1088,1027),fill=fog)
K=366
def p(x,y):return (812+K*x,973-K*y)
def line(a,b,c=navy,w=2):g.line([p(*a),p(*b)],fill=c,width=w)
def path(pts,c):g.polygon([p(*a) for a in pts],fill=c)
def point(x,y,r,c):g.ellipse([p(x-r,y+r),p(x+r,y-r)],fill=c)
def person(x,y):
 pts=[(-.095,1.56),(-.053,1.49),(-.165,1.37),(-.16,1.22),(-.181,.88),(-.136,.74),(-.139,.51),(-.148,.41),(-.156,.09),(-.165,.014),(-.061,.00),(.068,0),(.081,.058),(-.049,.128),(-.024,.37),(.036,.65),(.094,.74),(.145,1.02),(.135,1.28),(.165,1.435),(.074,1.508),(.073,1.56)]
 path([(x+a,y+b)for a,b in pts],navy);point(x+.01,y+1.665,.135,navy)
 for a,b,w in [((.009,1.368),(.164,1.104),40),((.164,1.104),(.346,1.281),28),((.042,.812),(.149,.455),39),((.149,.455),(.134,.069),33),((.134,.069),(.239,.041),31)]:
  line((x+a[0],y+a[1]),(x+b[0],y+b[1]),navy,w)
 point(x+.149,y+.455,.052,navy);point(x+.134,y+.069,.044,navy);point(x+.164,y+1.104,.048,navy);point(x+.355,y+1.282,.045,teal)
person(-1.191,0)
line((-1.52,0),(-1.52,1.8),teal)
for y in (0,1.8):line((-1.56,y),(-1.48,y),teal)
t(*p(-1.56,.91),'1.80 m',23,teal,'rm')
for x in (-.484,.56):line((x,0),(x,1.11),navy,22)
line((-.67,1.081),(.635,1.081),navy,47)
line((-.67,1.148),(.635,1.148),brass,5)
line((-1.92,0),(.645,0),navy)
surf=[]
for num,tag in enumerate(('AST-05','AST-10')):
 record=j['instruments'][tag];x,y,z=record['centre'];fs=fragments(D/'glb'/(tag+'_LOD0.glb'));surf.append(fs)
 width=[.7,.32][num];hl=[.35,.15][num];span=width+.018;N=round(span*K)
 pic=frame(fs,(0,0,1),span,0,False,S=964,size=N)
 u,v=p(x,y);im.paste(pic,(int(u-N/2),int(v-N/2)))
 a=x-width/2;b=x+width/2;h=y+hl+.072
 line((a,h),(b,h),teal)
 for xx in [a,b]:line((xx,h-.026),(xx,h+.026),teal)
 t(*p(x,h+.045),('700 mm','320 mm')[num],21,teal,'ms')
 t(*p(x,.863),tag,21,brass,'mm')
line((.17,1.195),(.53,1.195),navy,37)
t(1067,997,'Display position, not a walkable scene',18,brass,'ra')
def close(fs,y0,x0,span):
 # Re-render a small inspection field straight from the export, not a zoom of the page.
 f=[(p-[x0,0,0],n,u,i,tex) for p,n,u,i,tex in fs]
 return frame(f,(0,0,1),span,y0,False,S=1420,size=700).crop((0,222,700,478))
im.paste(close(surf[0],.235,.10,.369),(1153,193))
t(1153,472,'AST–05    /    Waterline scale',26)
t(1153,519,'56 divisions   •   2.40 mm recess   •   independent phase ring',20,brass)
im.paste(close(surf[1],-.115,.027,.176),(1153,613))
t(1153,892,'AST–10    /    Open index shoe',26)
t(1153,939,'41 divisions   •   1.45 mm recess   •   50 visible at rest',20,brass)
t(64,1077,'A 0.32 m radius visitor stopping at z = 0.610 m leaves 41 mm to the counter front. Reserve 1.20 m clear in front of it.',25)
t(64,1130,'Same-height horizontal reach to the two sockets: 564 mm and 449 mm. The body is a scale key, not a rigged character test.',22)
t(64,1204,'SOL     /     MOONREACH     •     NATIVE INPUT, STANCE AND FINAL SITING REMAIN WITH CORE',17,brass)
im.save(D/'qa'/'scale.png')
