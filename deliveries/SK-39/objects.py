"""SK-39 orchard primitives."""
from meshkit import *
def plate(q,xy,y,d,m='tile',trim='ashlar'):
 # Counter-clockwise outline in the X/up elevation, present front at -Y.
 n=len(xy);q.start();q.verts([(x,t,z) for t in [y,y+d] for x,z in xy])
 for f in [list(range(n)),list(reversed(range(n,n*2)))]:
  q.face(f,m,[((xy[k%n][1]-xy[0][1]),xy[k%n][0]-xy[0][0]) for k in f])
 for i in range(n):
  j=(i+1)%n;q.face([i,i+n,j+n,j],trim)
def boxcollider(r,c,size):
 col=empty('COL_Box',c,r);col['size_xyz_gltf']=[size[0],size[2],size[1]]
def tag(q,x,y,z,w,h,key):
 q.start();q.verts([(x+i*w,y,z+k*h) for i,k in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]])
 q.face([0,1,2,3],key,[((u-q.offset)*.5,(v-.75*q.offset)*.5) for u,v in [(.01,.01),(.99,.01),(.99,.99),(.01,.99)]])
def loop(q,x,y,z,w,L):
 # Raised pull with a continuous wrap and polished contact band.
 if L==0:
  for s in [-1,1]:
   q.box((x+s*w,y+.018,z),(.031,.054,.041),'gold',.006,1)
  q.cyl((x-w-.021,y,z),(x+w+.021,y,z),.016,'rub',8)
  for s in [-1,1]:q.cyl((x+s*(w-.022),y,z),(x+s*(w-.032),y,z),.018,'bronze',6)
 else:q.box((x,y+.01,z),(w*2+.024,.056,.036),'rub',0,0)

