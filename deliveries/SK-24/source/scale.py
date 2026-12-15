"""Orthographic user station and elevation travel. Animated groups reposed from delivered GLB."""
from motion import *
from math import sin,cos,radians
im=Image.new('RGB',(2020,1320),'#fbf7ec');g=ImageDraw.Draw(im)
navy='#183954';gold='#99551a';teal='#057171'
def txt(*args):return title(g,*args)
txt(65,44,'THE MORNING TRANSIT    /    Standing contact',45,navy)
txt(1950,57,'AST–02    •    1.80 m reference body',25,gold,'ra')
txt(70,137,'01    PARK      /      Local +Z view',25,teal)
txt(1050,137,'02    LIMIT      /      +X view, +36° elevation',25,teal)
N=906;span=4.22;K=N/span
for i in range(2):
 im.paste(frame(pose(0,36*i,0),[(0,0,1),(1,0,0)][i],span,1.47,False,1680,N),(70+980*i,194))
def project(k):return lambda x,y:(70+980*k+N/2+x*K,194+N/2+(1.47-y)*K)
p=project(0);q=project(1)
def line(m,a,b,w=3,c=navy):g.line([m(*a),m(*b)],fill=c,width=w)
def disc(m,s,t,r,c):g.ellipse([m(s-r,t+r),m(s+r,t-r)],fill=c)
for m in [p,q]:
 line(m,(-1.98,0),(1.98,0))
 line(m,(-.092,1.86),(.092,1.86),2,teal);line(m,(0,1.768),(0,1.952),2,teal)
# Standing silhouette, centre +1.28, facing the vernier.
a=1.28
fig=[(-.094,1.58),(-.053,1.49),(-.165,1.38),(-.138,1.22),(-.163,.88),(-.109,.74),(-.117,.51),(-.109,.41),(-.118,.09),(-.171,.014),(.051,.002),(.081,.058),(.048,.128),(.073,.37),(.099,.65),(.125,.74),(.145,1.02),(.135,1.28),(.165,1.435),(.074,1.508),(.073,1.56)]
g.polygon([p(a+u,y)for u,y in fig],fill=navy)
disc(p,a,1.665,.135,navy)
for u,v,w in [((-.065,1.429),(-.278,1.054),28),((-.278,1.054),(-.507,1.138),21),((-.042,.812),(.135,.455),25),((.135,.455),(.185,.069),23),((.185,.069),(.033,.041),17)]:
 line(p,(a+u[0],u[1]),(a+v[0],v[1]),w)
disc(p,.773,1.138,.053,teal)
def bracket(m,x,he,label,right=False):
 for yy in [0,he]:line(m,(x-.049,yy),(x+.049,yy),2,teal)
 line(m,(x,0),(x,he),2,teal);txt(*m(x+(.048 if right else -.048),he*.5),label,18,teal,'lm'if right else'rm')
bracket(p,-1.09,2.2,'2.200 m')
bracket(p,1.62,1.80,'1.80 m',True)
line(p,(.773,.545),(.773,.37),2,gold);line(p,(1.28,.545),(1.28,.37),2,gold)
line(p,(.773,.42),(1.28,.42),2,gold)
txt(*p(1.,-.20),'0.507 m lateral',20,gold,'mm')
line(p,(0,1.86),(-.46,2.67),2,teal)
txt(*p(-.48,2.76),'Sight centre   /   1.860 m',22,teal,'mm')
txt(*p(0,3.31),'Pan locked at 0°   •   wheel axis +1.307 m',24,navy,'mm')
bracket(q,-1.62,3.017,'3.017 m',True)
for angle,rng in [(36,(-1.5,1.565)),(-8,(-1.5,1.565))]:
 def pt(d):return (d*cos(radians(angle)),1.86-d*sin(radians(angle)))
 lo,hi=rng
 for v in np.arange(lo,hi,.091):line(q,pt(v),pt(v+.049),3,'#86e7c7' if angle>0 else gold)
 disc(q,*pt(hi),.027,gold)
txt(*q(.985,2.47),'−8°   /   short descent',18,gold,'mm')
txt(*q(1.26,.625),'Eye marker',21,teal,'mm')
txt(*q(0,3.31),'Moving top   /   bound across all LODs',24,navy,'mm')
txt(*q(0,-.2),'Service range only  •  yaw + elevation independent',20,gold,'mm')
txt(70,1150,'Station    /    X +1.280, Z −0.072 m. The 0.32 m body radius leaves 60 mm at the plinth with yaw locked; retract before free pan.',24,navy)
txt(70,1203,'Reserve    /    Free pan requires a 1.539 m clear radius and 3.017 m height. Body centre outside 1.859 m. The eye marker is a virtual view only.',22,teal)
txt(70,1258,'Scale and clearance proposals, not a character animation, optical simulation, native IK test or approved placement.',20,gold)
im.save(D/'qa'/'standing.png')
