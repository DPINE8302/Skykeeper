"""SK-45 mooring primitives."""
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
def hem(weight,top,bottom):
 # Separate UV1 scalar, high on the free hem. GLB stores X without convention swaps.
 layer=weight.data.uv_layers.new(name='HemFlex',do_init=False)
 for loop in weight.data.loops:
  h=weight.data.vertices[loop.vertex_index].co.z
  layer.data[loop.index].uv=(min(1.,max(0.,(top-h)/(top-bottom)))**2,.5)
 weight.data.uv_layers.active_index=0
def cross(q,x,y,z,r,L):
 q.cyl((x,y+.006,z),(x,y-.004,z),r*.968,'blue',16 if not L else 8,False)
 if not L:q.lathe((x,y-.001,z),[(r,0),(r,.008),(.90*r,.008),(.90*r,0)],'gold',16,-Y,cap=False,close=True)
 for a in (-1,1):
  pts=[(x+a*r*.49*cos(t),z+r*.735*sin(t)) for t in np.linspace(-1.438,1.438,7 if not L else 4)]
  if a<0:pts.reverse()
  plate(q,pts,y-.011,.007,'gold','gold')

