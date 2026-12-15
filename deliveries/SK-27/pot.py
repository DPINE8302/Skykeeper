"""KIT-03 • stove-to-table ceramic, removable seated lid, paired cast loop ears."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from objects import *
def stew(L):
 r=stage('KIT-03',L);hi=L==0;lo=L==2
 body=Part('StewBody');grip=Part('LoopEars');lid=Part('Lid',(0,0,.182))
 # Section in radii along depth; elliptic shoulder frees space for projecting handles.
 n=[24,16,8][L]
 if hi:
  section=[(.074,.01),(.081,.008),(.084,0),(.102,0),(.105,.003),(.105,.010),(.119,.017),(.143,.026),(.164,.045),(.176,.064),(.18,.086),(.179,.103),(.171,.122),(.163,.14),(.152,.155),(.147,.165),(.152,.17),(.159,.174),(.159,.18),(.155,.182),(.143,.182),(.138,.18),(.136,.172),(.139,.16),(.159,.123),(.167,.092),(.161,.062),(.143,.043),(.119,.032),(.083,.026)]
  exposed=[0,1,2,3,4];burn=[5,6,7];decor=[15,16,17,18,19];panel=[8,15]
 elif not lo:
  section=[(.083,0),(.106,0),(.11,.013),(.15,.033),(.178,.067),(.18,.094),(.164,.137),(.148,.166),(.159,.176),(.155,.182),(.139,.182),(.136,.164),(.164,.098),(.154,.053),(.083,.025)]
  exposed=[0,1];burn=[2];decor=[7,8,9];panel=[3,7]
 else:
  section=[(.103,0),(.16,.032),(.18,.095),(.156,.182),(.133,.182),(.152,.085),(.097,.03)]
  exposed=[];burn=[0];decor=[3];panel=[1,3]
 body.start();k=len(section)-1
 for j,(radius,h) in enumerate(section):
  for i in range(n):
   a=tau*i/n
   body.verts([(.84*radius*cos(a),radius*sin(a),h)])
 body.face(list(reversed(range(n))),'clay');body.face(list(range(n*k,n*(k+1))),'rim')
 for j in range(k):
  for i in range(n):
   u=j*n+i;v=j*n+(i+1)%n
   m='clay' if j in exposed else 'burn' if j in burn else 'gold' if j in decor else 'rim' if j>max(decor) else 'hammer'
   uv=None
   if panel[0]<=j<panel[1]:
    low=section[panel[0]][1];height=section[panel[1]][1]-low
    a=4*i/n;b=4*(i+1)/n;t=(section[j][1]-low)/height;w=(section[j+1][1]-low)/height
    uv=crest_uv(body,m,[(a,t),(b,t),(b,w),(a,w)])
   body.face([u,v,v+n,u+n],m,uv,smooth=j>max(exposed or [0]))
 # Handles have a clear inner arch; grip pivots are on the outer arc, not inside the solid vessel.
 for side in (-1,1):
  pts=[(.133,0,.106),(.16,0,.114),(.183,0,.135),(.190,0,.15),(.190,0,.166),(.184,0,.181),(.17,0,.19),(.159,0,.187),(.149,0,.177),(.132,0,.145)]
  if L==1:pts=[pts[i] for i in [0,2,3,4,6,7,9]]
  if lo:pts=[(.123,0,.106),(.177,0,.11),(.19,0,.164),(.176,0,.195),(.123,0,.146)]
  grip.tube([(side*x,y,z) for x,y,z in pts],.010,'gold',8 if hi else 6 if not lo else 4,Y)
  if hi:
   for x,z in [(.145,.108),(.134,.15)]:
    grip.cyl(((x-.013)*side,0,z),((x+.011)*side,0,z),.023,'bronze',8)
    grip.cyl(((x+.01)*side,0,z),((x+.015)*side,0,z),.015,'gold',7)
 extent=max(abs(v.x) for v in grip.v)
 for v in grip.v:v.x*=.2/extent
 # The shoulder of the lid touches the rim at 182 mm; the locating flange clears the throat.
 if hi:
  profile=[(.121,.169),(.127,.172),(.127,.18),(.131,.182),(.155,.182),(.16,.185),(.16,.19),(.152,.194),(.14,.194),(.13,.198),(.114,.21),(.093,.219),(.065,.226),(.037,.229),(.033,.231),(.034,.235),(.022,.239),(.021,.242),(.032,.247),(.031,.254),(.024,.26)]
  glint=[3,4,5,6,7,13,14,15,16,17,18,19]
 elif not lo:
  profile=[(.121,.17),(.121,.182),(.157,.182),(.159,.192),(.133,.196),(.09,.22),(.029,.23),(.021,.243),(.032,.251),(.025,.26)]
  glint=[1,2,3,6,7,8]
 else:
  profile=[(.121,.182),(.155,.182),(.155,.194),(.034,.23),(.031,.26)]
  glint=[0,1,3]
 lid.lathe((0,0,0),profile,['gold' if j in glint else 'hammer' for j in range(len(profile)-1)],24 if hi else 12 if not lo else 6,ex=.84)
 for p in (body,grip,lid):print(p.name,p.tri());p.obj(r)
 empty('SOCKET_Grip_L',(-.19,0,.159),r);empty('SOCKET_Grip_R',(.19,0,.159),r);empty('SOCKET_Lid',(0,0,.070),bpy.data.objects['Lid'])
 r['collision']='Loose stove-to-table ceramic; no solid collision'
 finish(r,'KIT-03',L)
if __name__=='__main__':
 for L in range(3):stew(L)
