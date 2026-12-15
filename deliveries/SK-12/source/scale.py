"""Survey plate. Draw exact imported geometry in orthographic projection at one common scale."""
from pathlib import Path
exec((Path(__file__).resolve().parent/'plate.py').read_text().split("im=Image.new")[0])
from math import pi,sin,cos
cells=fragments(D/'glb'/'AST-01_LOD0.glb')
span=8.70;S=840;W=1920;H=1260;K=S/span;gap=122
navy='#20334a';paper='#fbf8ef';ink='#94602b';teal='#277c79'
out=Image.new('RGB',(W,H),paper);g=ImageDraw.Draw(out)
def font(x,y,txt,sz,c=navy,anchor='la'):
 f=ImageFont.truetype('DejaVuSans.ttf',sz);g.text((x,y),txt,font=f,fill=c,anchor=anchor)
font(65,45,'THE NIGHT INTERVAL    /    Approach & sight axis',43)
font(1440,65,'M4   •   AST–01   /   SK–12',25,ink)
font(65,131,'01     East elevation      ·      rigid groups at rest',24,teal)
font(1027,131,'02     Terrace plan      ·      +Z approach below',24,teal)
def project(left,eye,y0,plan=False):
 rgb=np.empty((S,S,3),np.uint8);rgb[:]=[240,237,227];z=np.full((S,S),-1.e9)
 w=np.array(eye)/np.linalg.norm(eye);u=np.array([1.,0.,0.]) if plan else np.cross([0.,1.,0.],w);u/=np.linalg.norm(u);v=np.cross(w,u);A=np.stack([u,v,w]).T
 for p,n,uv,idx,tile in cells:
  q=(p-[0,y0,0])@A;q[:,0]=S*(.5+q[:,0]/span);q[:,1]=S*(.5-q[:,1]/span)
  data=np.ascontiguousarray(np.concatenate([q,n@A,uv],axis=1)[idx],np.float64)
  render(data.ctypes.data,len(data),tile.ctypes.data,tile.shape[1],tile.shape[0],z.ctypes.data,rgb.ctypes.data,S)
 out.paste(Image.fromarray(rgb),(left,188))
 cx=left+S*.5;cy=188+S*.5
 def xy(x,y):return cx+K*x,cy+K*(y0-y)
 return xy
p=project(65,(1,.0,.0),3)
q=project(1027,(0,1.,0),0,True)
def line(p,a,b,c=navy,w=2):
 g.line([p(*a),p(*b)],fill=c,width=w)
def circle(p,x,y,r,col,fill=None,w=2):
 g.ellipse([p(x-r,y+r),p(x+r,y-r)],outline=col,fill=fill,width=w)
def bracket(p,x,start,end,txt,orientation='l'):
 for y in (start,end):line(p,(x-.08,y),(x+.08,y),teal)
 line(p,(x,start),(x,end),teal)
 if orientation=='l':font(*p(x-.06,(start+end)*.5),txt,19,teal,'rm')
 else:font(*p(x+.08,(start+end)*.5),txt,19,teal,'lm')
bracket(p,3.08,0,6,'6.00 m','r')
line(p,(-.21,3.4),(.21,3.4))
line(p,(0,3.19),(0,3.61))
line(p,(0,3.4),(-2.15,4.75))
font(*p(-2.19,4.83),'Sight_Centre',21,navy,'rm')
font(*p(-2.19,4.50),'+3.40 m',18,ink,'rm')
# 1.80 m surveyor, sole on 33 mm plate; no additional game component.
def fig(x,y):
 points=[(-.095,1.56),(-.053,1.49),(-.165,1.37),(-.16,1.22),(-.181,.88),(-.136,.74),(-.139,.51),(-.148,.41),(-.156,.09),(-.165,.014),(-.061,.00),(.068,0),(.081,.058),(-.049,.128),(-.024,.37),(.036,.65),(.094,.74),(.145,1.02),(.135,1.28),(.165,1.435),(.074,1.508),(.073,1.56)]
 g.polygon([p(x+u,y+v) for u,v in points],fill=navy)
 circle(p,x+.01,y+1.665,.135,navy,navy)
 for a,b,w in [((.009,1.368),(.211,1.152),11),((.211,1.152),(.418,1.106),8),((.042,.812),(.149,.455),11),((.149,.455),(.134,.069),10),((.134,.069),(.239,.041),8)]:
  line(p,(x+a[0],y+a[1]),(x+b[0],y+b[1]),navy,w)
 circle(p,x+.42,y+1.10,.049,teal,teal)
fig(-2.8,.033)
bracket(p,-3.04,.033,1.833,'1.80 m')
line(p,(-2.38,1.08),(-2.38,.973),teal)
line(p,(-2.8,1.90),(-2.38,1.90),ink)
font(*p(-2.59,2.14),'0.42 m',18,ink,'mm')
font(*p(-3.9,6.87),'Y up   /   looking toward −X',19,ink)
font(*p(-3.9,-.89),'Stop: z = 2.80 m    •    Socket: y = 1.10 m, z = 2.38 m',20,navy)
for radius in (3.13,3.77):circle(q,0,0,radius,'#bed6cc',w=2)
for i in range(72):circle(q,3.45*sin(i*pi/36),3.45*cos(i*pi/36),.025,teal,teal)
for i in range(14):circle(q,0,-3.45+i*.05,.018,teal,teal)
line(q,(0,0),(3.2,1.29),teal)
font(*q(2.54,1.76),'R 3.45 m',21,teal)
circle(q,0,-2.80,.32,navy,None,3);circle(q,0,-2.38,.08,ink,ink)
line(q,(.31,-2.80),(1.16,-3.51),navy)
font(*q(1.28,-3.6),'r = 0.32 m',19,navy)
font(*q(-3.9,3.87),'Minimum walk envelope   /   Ø 7.54 m',19,ink)
font(65,1061,'The 6 m instrument exceeds the hall shell by 0.60 m. Reserve an open terrace and recess the apron by 33 mm.',25)
font(65,1114,'Route: 72 promenade stations + 14 approach stations × 4 heights × 7 phases per LOD. Sampled margins: 43 mm above-floor obstacles,',21,navy)
font(65,1148,'2 mm over inlay. This is a sampled geometric check, not character-controller or engine validation. Diagram: one provisional 1.80 m person.',21,navy)
font(65,1206,'SOL    /    MOONREACH     •     GLB GEOMETRY     /     PROPOSAL FOR CORE',18,ink)
out.save(D/'qa'/'scale.png')
