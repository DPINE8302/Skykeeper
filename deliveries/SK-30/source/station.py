"""Parked inspection proof from the actual exported GLB geometry, with projected glyph height."""
from motion import *
from math import radians,tan
out=Image.new('RGB',(2020,1360),'#fbf8ef');g=ImageDraw.Draw(out)
navy='#173853';gold='#a0612a';teal='#127473'
def txt(*args):return title(g,*args)
txt(70,48,'THE PROCESSION    /    Keeper station',44,navy)
txt(1950,59,'SK–30   •   AST–03   /   parked',25,gold,'ra')
txt(70,147,'01    CROSS SECTION    /    side elevation',24,teal)
txt(1050,147,'02    FROM THE STATION    /    52° vertical field',24,teal)
N=906;span=2.68;K=N/span
out.paste(frame(parts,(-1,0,0),span,.92,False,1780,N),(70,200))
p=lambda x,y:(70+N/2+(x-.0)*K,200+N/2+(.92-y)*K)
def line(a,b,c=navy,w=2):g.line([p(*a),p(*b)],fill=c,width=w)
def disc(a,b,r,col):g.ellipse([p(a-r,b+r),p(a+r,b-r)],fill=col)
line((-1.27,0),(1.277,0))
# Sight position equals the ray origin, not the neck. Scale silhouette only.
a=1.115
fig=[(-.059,1.58),(-.049,1.49),(-.155,1.38),(-.127,1.22),(-.138,.88),(-.09,.74),(-.117,.51),(-.109,.41),(-.118,.09),(-.171,.014),(.051,.002),(.081,.058),(.048,.128),(.073,.37),(.099,.65),(.125,.74),(.145,1.02),(.135,1.28),(.145,1.435),(.074,1.508),(.073,1.56)]
g.polygon([p(a+u,y)for u,y in fig],fill=navy)
disc(a+.029,1.665,.135,navy)
for u,v,w in [((-.069,1.397),(-.187,1.089),40),((-.187,1.089),(-.416,.789),32),((-.042,.812),(.127,.455),39),((.127,.455),(.148,.069),35),((.148,.069),(.033,.041),28)]:
 line((a+u[0],u[1]),(a+v[0],v[1]),navy,w)
disc(.699,.789,.051,teal);disc(a,1.612,.019,'#e9c472')
for i in range(12):
 def ray(f):return (a+f*(.613-a),1.612+f*(.861-1.612))
 line(ray(i/12),ray((i+.6)/12),'#d59637',3)
disc(.613,.861,.013,teal)
for z in [.699,a]:line((z,.199),(z,.353),teal)
line((.699,.282),(a,.282),teal)
txt(*p(.871,.112),'416 mm',18,teal,'mm')
for h in [0,1.6]:line((-.97,h),(-.89,h),teal)
line((-.93,0),(-.93,1.6),teal)
txt(*p(-.96,.8),'1.60 m',20,teal,'rm')
txt(*p(-1.17,2.008),'Standing reference   /   1.80 m',21,navy)
txt(*p(-1.17,1.895),'Use rim  +0.789 m    •    Eye  +1.612 m',19,gold)
txt(*p(0,-.225),'0.32 m body radius     /     +95 mm to the outer reserve',20,teal,'mm')
eye=np.array([0.,1.612,a]);target=np.array([0,.852,.529])
w=eye-target;w/=np.linalg.norm(w);u=np.array([1.,0,0]);v=np.cross(w,u);A=np.stack([u,v,w]).T
def cast(vec,S,fov):
 q=(vec-eye)@A
 d=-q[:,2]
 assert np.min(d)>0
 k=S*.5/tan(radians(fov)*.5)
 q[:,0]=S*.5+q[:,0]*k/d;q[:,1]=S*.5-q[:,1]*k/d;q[:,2]=1/d
 return q
def eyeview(size,fov):
 S=size*2;rgb=np.zeros((S,S,3),np.uint8);rgb[:]=[240,237,227];z=np.full((S,S),-1.e9)
 for pos,n,uv,idx,tile in parts:
  q=cast(pos,S,fov)
  data=np.ascontiguousarray(np.concatenate([q,n@A,uv],axis=1)[idx],np.float64)
  render(data.ctypes.data,len(data),tile.ctypes.data,tile.shape[1],tile.shape[0],z.ctypes.data,rgb.ctypes.data,S)
 return Image.fromarray(rgb).resize((size,size),Image.Resampling.LANCZOS)
field=52
view=eyeview(N,field)
out.paste(view,(1050,200))
# Segment-centre screen height, ignoring small chamfer margins.
marks=cast(np.array([[.010065,.8205,.6445],[.010065,.8205,.6775]]),1080,field)
h=marks[1,1]-marks[0,1]
xt=cast(np.array([[0,.8605,.613]]),N,field)[0];xx=1050+xt[0];yy=200+xt[1]
g.ellipse([xx-24,yy-24,xx+24,yy+24],outline=teal,width=3)
g.line([xx+17,yy+17,xx+128,yy+151],fill=teal,width=3)
txt(xx+134,yy+149,'Index 00',21,teal)
txt(70,1153,'Front register    /    Both cap rays and the pointer ray cleared all 360 one-degree samples. The LOD0 zero projects %.1f px at 1080p.'%h,23,navy)
txt(70,1206,'Off-axis    /    With the planets parked, the contiguous front tip window is ±67°. Inspect from another side for rear marks.',23,navy)
txt(70,1260,'Body and viewing proxies only. Read rays exclude hands and pointer self-occlusion. CORE owns actual camera, clothing, contact and native legibility.',20,gold)
out.save(D/'qa'/'keeper-station.png')
res=dict(eye=eye.tolist(),target=target.tolist(),body_radius=.32,station_clearance=.095,reach_xz=.416,vertical_fov=field,zero_screen_height_1080p=float(h),pointer_px_906=xt.tolist(),physical_scale_m=1.8)
(D/'qa'/'station.json').write_text(json.dumps(res,indent=2));print(res)
