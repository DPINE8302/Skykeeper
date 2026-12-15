"""KIT-04. Hollow footed stoneware, slip laurel, scalloped dawn rosette, gilded rolled rim."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from objects import *
def bowl(L):
 r=stage('KIT-04',L);hi=L==0;lo=L==2
 q=Part('ServingWare')
 # Revolve the WHOLE section from the hollow underfoot through the opening into the dish.
 # The scalloped clay body never needs a cap over the mouth.
 if hi:
  n=36
  sec=[(.049,.008),(.051,.006),(.052,0),(.064,0),(.066,.002),(.066,.008),(.064,.011),(.062,.014),(.071,.017),(.084,.021),(.099,.028),(.112,.037),(.121,.048),(.127,.060),(.133,.078),(.138,.098),(.142,.114),(.145,.122),(.148,.126),(.150,.131),(.150,.135),(.148,.139),(.146,.14),(.142,.14),(.139,.138),(.137,.132),(.136,.125),(.134,.117),(.130,.099),(.124,.079),(.116,.06),(.106,.047),(.095,.038),(.080,.031),(.066,.027),(.059,.0255),(.055,.025),(.052,.0247),(.044,.0245),(.016,.024),(.011,.024)]
  band=(12,17);gold=[5,10,17,20,21,22,23,35,39];blue=[6,11,18,26,36,38];rose=38;bisque=[0,1,2,3]
 elif not lo:
  n=20
  sec=[(.051,.006),(.052,0),(.064,0),(.066,.011),(.061,.014),(.096,.026),(.119,.046),(.133,.078),(.145,.122),(.15,.131),(.149,.14),(.14,.14),(.137,.125),(.134,.116),(.124,.079),(.106,.047),(.086,.033),(.052,.025),(.044,.0245),(.014,.024)]
  band=(6,8);gold=[3,10];blue=[8,12,16,18];rose=18;bisque=[0,1,2]
 else:
  n=12
  sec=[(.064,0),(.065,.015),(.117,.046),(.145,.120),(.15,.14),(.138,.14),(.129,.101),(.108,.053),(.063,.027)]
  band=(2,3);gold=[4];blue=[3];rose=-1;bisque=[0]
 q.start()
 for j,(rad,z) in enumerate(sec):
  for i in range(n):
   a=tau*i/n
   s=rad
   if j==rose:s=.043 if i%2==0 else .024
   q.verts([(s*cos(a),s*sin(a),z)])
 k=len(sec)-1
 q.face(list(reversed(range(n))),'clay');q.face(list(range(n*k,n*(k+1))),'ivory')
 first,last=band
 for j in range(k):
  for i in range(n):
   u=j*n+i;v=j*n+(i+1)%n
   m='clay' if j in bisque else 'gold' if j in gold else 'cobalt' if j in blue else 'ivory';uv=None
   if first<=j<last:
    t,w=[(sec[h][1]-sec[first][1])/(sec[last][1]-sec[first][1]) for h in [j,j+1]]
    x=4*i/n;y=4*(i+1)/n
    uv=crest_uv(q,'grove',[(x,t),(y,t),(y,w),(x,w)]);m='grove'
   q.face([u,v,v+n,u+n],m,uv,smooth=(j not in bisque))
 print(q.name,q.tri());q.obj(r)
 empty('SOCKET_Serve',(0,0,.032),r)
 empty('SOCKET_Grip_L',(-.140,0,.12),r);empty('SOCKET_Grip_R',(.140,0,.12),r)
 r['collision']='Loose dish: no solid collision'
 finish(r,'KIT-04',L)
if __name__=='__main__':
 for l in range(3):bowl(l)
