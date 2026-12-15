"""SK-33 decorative sun and tile primitives."""
from meshkit import *
def plate(q,xy,y,d,m='tile',trim='ashlar'):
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
  plate(q,pos,y-.012,.008,'gold','gold')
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
def crest_uv(q,m,uv):
 scale=M[m][-1]/256
 return [((u-q.offset)*scale,(v-q.offset*.75)*scale) for u,v in uv]




