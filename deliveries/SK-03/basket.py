"""AGR-02 · pivoting bail, hand-laid linen and individually selectable fruit."""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from meshkit import *
def apple(index,x,y,z,r,L,R):
 q=Part('Apple_%02d'%index,(x,y,z));a=(index*2.35+.46);c=V((x,y,z))
 if L<2:
  n=10 if not L else 6
  # pinched bottom, broad shoulders and dipped crown; rotate texture start per fruit
  profile=[(.25,-.845),(.74,-.71),(.94,-.245),(1.,.311),(.735,.824),(.4,.885),(.15,.7)] if not L else [(.56,-.795),(.995,-.15),(.86,.665),(.29,.848)]
  q.lathe(c,[(r*w,r*h) for w,h in profile],'fruit',n,smooth=True,phase=a)
  if not L:
   end=c+V((.20*cos(a),.2*sin(a),1.24))*r
   q.cyl(c+.65*r*Z,end,r*.056,'toast',5)
   if index in (1,3,5,6):
    leafDir=V((cos(a),sin(a),.4));across=V((-sin(a),cos(a),-.15))
    origin=end-.19*r*Z;mid=origin+leafDir*.47*r
    q.start();q.verts([origin,mid+.255*r*across,mid+.17*r*Z,mid-.25*r*across,origin+.89*r*leafDir,mid-.045*r*Z])
    for side in [(0,3,2),(0,2,1),(2,3,4),(2,4,1),(0,5,3),(0,1,5),(5,4,3),(5,1,4)]:q.face(side,'leaf')
 else:q.lathe(c,[(.39*r,-.77*r),(r,.17*r),(.51*r,.754*r)],'fruit',4,smooth=True,phase=a)
 obj=q.obj(R);obj['loose']=True;obj['radius_m']=r
def basket(L):
 R=stage(2,L);hi=L==0;mid=L==1;lo=L==2
 v=Part('Basket');h=Part('Bail',(0,0,.185))
 N=[24,16,8][L]
 # Wrapped outer shell in split pine; interior returns from lip toward base.
 if hi:
  pr=[(.16,0),(.177,.013),(.222,.148),(.237,.163),(.237,.191),(.221,.2),(.207,.193),(.158,.026)]
 elif mid:pr=[(.161,0),(.23,.155),(.237,.19),(.203,.19),(.153,.026)]
 else:pr=[(.16,0),(.241,.192),(.204,.192)]
 v.lathe((0,0,0),pr,'weave',N,ey=.2/.241)
 if not lo:
  for z,r,ty in [(.023,.184,'toast'),(.15,.228,'blue'),(.184,.237,'gold')]:
   v.lathe((0,0,0),[(r-.009,z-.011),(r,z-.007),(r,z+.006),(r-.01,z+.01)] if hi else [(r+.004,z-.01),(r+.004,z+.01)],ty,N,cap=False,ey=.2/.241)
 if hi:
  # Flat laminations in alternating warp. Intermediate weave thrown into the colour tile.
  for i in range(10):
   a=tau*i/10
   v.beam((.178*cos(a),.148*sin(a),.022),(.221*cos(a),.184*sin(a),.146),.010,.006,'pine',0,u=V((-sin(a),cos(a),0)))
  v.coin((-.053,-.1896,.153),.032,10)
  # Hand towel over the near lip. A double layer so back-face culling never creates a hole.
  drape=[(-.136,.201),(-.169,.213),(-.193,.209),(-.201,.194),(-.199,.146),(-.179,.101),(-.168,.075),(-.165,.066),(-.164,.056),(-.16,.048),(-.159,.041)]
  w=5;v.start();rows=len(drape)
  for face in range(2):
   for y,z in drape:
    for i in range(w):
     x=.041+i*.025;v.verts([(x,y+(x*x*1.78)+.0016*cos(i*3.05)+.002*face,z+.002*cos(i*2.6)-x*.042-.001*face)])
  n=w*rows
  for j in range(rows-1):
   for i in range(w-1):
    k=j*w+i;l=k+w
    m='blue' if j==6 or j==8 else 'gold' if j==9 else 'cloth'
    v.face([k,l,l+1,k+1],m)
    v.face([k+n,k+1+n,l+1+n,l+n],m)
   k=j*w;l=k+w
   v.face([k,k+n,l+n,l],'cloth')
   k+=w-1;l+=w-1
   v.face([k,l,l+n,k+n],'cloth')
  for i in range(w-1):
   z=n-w+i
   v.face([i,i+1,i+1+n,i+n],'cloth');v.face([z+n,z+1+n,z+1,z],'gold')
 if not lo:
  v.lathe((0,0,0),[(.161,.035),(.194,.131),(.155,.154)],'cloth',12,ey=.84)
 if lo:
  for side in [-1,1]: v.cyl((.205*side,0,.185),(.25*side,0,.185),.025,'gold',4)
 if not lo:
  for side in [-1,1]:
   v.cyl((.206*side,0,.185),(.25*side,0,.185),.024,'gold',10 if hi else 6)
   if hi:v.cyl((.234*side,0,.185),(.248*side,0,.185),.031,'bronze',10)
 m=22 if hi else 12 if mid else 8
 pts=[(.225*cos(pi*i/m),0,.185+.197*sin(pi*i/m)) for i in range(m+1)]
 h.tube(pts,.018,'braid' if not hi else ['braid' if abs(i-m*.5+.5)>3 else 'blue' if i not in (8,13) else 'gold' for i in range(m)],8 if hi else 4)
 if hi:
  for side in [-1,1]:
   h.cyl((side*.224,0,.195),(side*.219,0,.222),.021,'gold',8)
 if hi:
  sy=.2/max(q.y for q in v.v);ny=-.2/min(q.y for q in v.v)
  for q in v.v:q.y*=sy if q.y>0 else ny
 v.obj(R);b=h.obj(R);b['fold_degrees']=76
 for i,(x,y,z,r) in enumerate([(0,.103,.214,.058),(-.117,.071,.197,.058),(.118,.069,.193,.06),(0,-.107,.202,.058),(-.125,-.05,.203,.062),(.124,-.052,.208,.061),(0,0,.266,.054)]):
  if lo and i in [1,5]:continue
  apple(i+1,x,y,z,r,L,R)
 empty('SOCKET_Carry',(0,0,.382),R);empty('SOCKET_Tip',(0,.187,.195),R)
 R['collision']='None; loose prop held by socket'
 finish(R,2,L)
if __name__=='__main__':
 for l in range(3):basket(l)

