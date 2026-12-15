"""Shared ornamental joinery and textile primitives for the independent Lantern service set."""
from meshkit import *
def plate(q,xy,y,d,m='oak',trim='cut'):
 # Counter-clockwise outline in the X/up elevation, present front at -Y.
 n=len(xy);q.start();q.verts([(x,t,z) for t in [y,y+d] for x,z in xy])
 for f in [list(range(n)),list(reversed(range(n,n*2)))]:
  q.face(f,m,[((xy[k%n][1]-xy[0][1]),xy[k%n][0]-xy[0][0]) for k in f])
 for i in range(n):
  j=(i+1)%n;q.face([i,i+n,j+n,j],trim)
def gild(q,x,y,z,r,L,back='blue',rim=True):
 if rim:q.cyl((x,y+.003,z),(x,y-.006,z),r,back,20 if L==0 else 10,smooth=False)
 if L>1:return
 if L==0:q.lathe((x,y-.004,z),[(r*.956,0),(r,.001),(r,.006),(r*.915,.006),(r*.915,0)],'gold',14,-Y,cap=False,close=True)
 for sign in [-1,1]:
  angles=np.linspace(-1.44,1.44,9 if L==0 else 5)
  pos=[(x+sign*r*.58*cos(a),z+r*.724*sin(a)) for a in angles]
  if sign<0:pos.reverse()
  plate(q,pos,y-.012,.005,'gold','gold')
def leafspray(q,x,y,z,s,L):
 for sign in [-1,1]:
  pts=[V((x+sign*s*k,y,z+s*(.016+.068*sin(pi*k)))) for k in np.linspace(.18,.88,6 if L==0 else 3)]
  q.tube(pts,.009*s,'gold',4,Z,False,False)
  for i in list(range(1,len(pts)-1)):
   a=pts[i];h=1 if i%2 else -1
   d=V((s*.13*sign,0,s*.116*h));normal=V((-d.z,0,d.x)).normalized()*(s*.036)
   mid=a+d*.54
   q.start();q.verts([a,mid+normal,a+d,mid-normal,mid-V((0,s*.018,0))])
   for u in range(4):q.face([(u+1)%4,u,4],'gold')
def boxcollider(r,c,size):
 col=empty('COL_Box',c,r);col['size_xyz_gltf']=[size[0],size[2],size[1]]
def textile(q,c,dims,material='cloth',n=8,rings=4,tilt=0,twist=0,amount=.57):
 # Rounded, slightly irregular folded cushions. Evolves smoothly over horizontal rings.
 origin=V(c);a,b,c=[v/2 for v in dims];tr=Mat.Rotation(radians(twist),3,'Z')@Mat.Rotation(radians(tilt),3,'X')
 q.start()
 def powk(k):return math.copysign(abs(k)**amount,k)
 for j in range(rings):
  t=j/(rings-1);z=2*t-1;f=1-.154*abs(z)**3
  for i in range(n):
   angle=(i+.5)*tau/n
   x=powk(cos(angle))/powk(cos(pi/n));y=powk(sin(angle))/powk(cos(pi/n))
   h=z*c*(1+.035*sin(angle*4+t))-.043*c*sin(3*angle)
   q.verts([origin+tr@V((a*x*f,b*y*f,h))])
 q.face(list(reversed(range(n))),material,smooth=True);q.face(list(range(n*(rings-1),n*rings)),material,smooth=True)
 for j in range(rings-1):
  for i in range(n):
   f=j*n+i;g=j*n+(i+1)%n
   q.face([f,g,g+n,f+n],material,smooth=True)
def suncap(q,x,y,z,r,L):
 prof=[(.008,0),(.011,.008),(.012,.015),(.027,.022),(.028,.038),(.02,.047),(.005,.056)] if not L else [(.014,0),(.029,.036),(.005,.056)]
 q.lathe((x,y,z),[(k*r/.028,h) for k,h in prof],'gold',6 if not L else 5)
def crest_uv(q,m,uv):
 scale=M[m][-1]/256
 return [((u-q.offset)*scale,(v-q.offset*.75)*scale) for u,v in uv]

