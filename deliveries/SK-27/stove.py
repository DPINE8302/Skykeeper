"""HOM-01. Fired-clay stove with an open arched hood and a real removable hob support."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from objects import *
def tile(q,x,y,z,w,h,m,reps=1):
 q.start();q.verts([(x+w*u,y,z+h*v) for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]])
 q.face([0,1,2,3],m,crest_uv(q,m,[(0,0),(reps,0),(reps,1),(0,1)]))
def stove(L):
 r=stage('HOM-01',L);hi=L==0;lo=L==2
 body=Part('Chamotte');arch=Part('Voussoirs');tilework=Part('Enamel');crest=Part('HarvestSun')
 plateform=Part('BridgeHob');ember=Part('AshBed')
 # Ground datum at the back wall. Faces -Y in authoring, +Z on export.
 body.box((0,-.398,.066),(1.36,.796,.132),'ashlar',.018 if hi else 0)
 body.box((0,-.061,.531),(1.222,.116,.802),'brick',.008 if hi else 0)
 for side in (-1,1):
  x=.548*side
  if lo:body.box((x,-.390,.511),(.202,.752,.84),'tile')
  else:
   body.box((x,-.391,.513),(.186,.709,.788),'ashlar')
   n=4 if hi else 2
   for i in range(n):
    h=.8/n;z=.121+h*(i+.5)
    body.box((x,-.383,z),(.207,.744,h-.0035),'tile' if (i+int(side>0))%3 else 'cream',.010 if hi else 0,long=0)
    if i==n-1 or (i==0 and hi):
     tile(tilework,x,-.7565,z,.169,.168,'sun')
   body.box((x,-.41,.12),(.242,.78,.11),'cream',.009 if hi else 0)
   if hi:
    for z in [.237,.638]:
     body.box((x,-.755,z),(.041,.017,.037),'blue',.005)
     body.cyl((x,-.763,z),(x,-.77,z),.011,'gold',6)
  if hi:
   # Hand-painted outer return: three dots repeated only on the exposed side.
   for height in [.272,.684]:
    body.cyl((x+side*.101,-.205,height),(x+side*.108,-.205,height),.054,'blue',10)
    body.cyl((x+side*.107,-.205,height),(x+side*.110,-.205,height),.034,'gold',6)
   # Short brackets tie the trivet into the two walls.
   plate(plateform,[(side*.456,.355),(side*.458,.499),(side*.33,.5)][::side],-.618,.083,'burn','brick')
   plateform.box((x,-.745,.517),(.214,.038,.047),'blue',.006,long=0)
 # One broad shoulder and a fan of separately tessellated crown blocks.
 body.box((0,-.399,.946),(1.4,.798,.098),'cream',.012 if hi else 0,long=0)
 if not lo:
  tile(tilework,0,-.8,.946,1.191,.079,'frieze',5)
  body.box((0,-.389,1.006),(1.29,.764,.035),'blue',.006 if hi else 0,long=0)
 n=13 if hi else 9 if not lo else 5
 def point(a,rad):return (rad*cos(a),.957+.85*rad*sin(a))
 if lo:
  xy=[point(a,.626) for a in np.linspace(0,pi,n+1)]
  plate(arch,xy,-.722,.708,'blue','tile')
 else:
  for i in range(n):
   a=i*pi/n+.003;b=(i+1)*pi/n-.003
   corners=[point(a,.456),point(a,.633),point(b,.633),point(b,.456)]
   plate(arch,corners,-.743-(.013 if i==n//2 else .004*(i%2)),.729,'tile' if i%3 else 'cream','ashlar')
  panel=[point(a,.459) for a in np.linspace(0,pi,n+1)]
  plate(arch,panel,-.733,.723,'blue','blueglass')
  gild(crest,0,-.735,1.176,.136,L,'blueglass')
  if hi:
   leafspray(crest,0,-.7334,1.045,.49,0)
   for sign in [-1,1]:
    for j in range(4):
     a=.22+.24*j
     xx,zz=point(a,.413)
     crest.cyl((xx*sign,-.724,zz),(xx*sign,-.737,zz),.012,'gold',6)
 # Cap closes at 1.6 m from the sill.
 body.box((0,-.382,1.542),(.367,.622,.116),'tile',.014 if hi else 0)
 if hi:
  body.box((0,-.392,1.529),(.381,.632,.039),'cream',.005)
  body.box((0,-.701,1.546),(.072,.021,.096),'blue',.004)
  body.cyl((0,-.709,1.55),(0,-.716,1.55),.019,'gold',7)
 # Hob supports the independent pot. The char bed is static, no light, fire or volume shipped.
 plateform.box((0,-.433,.506),(.941,.615,.066),'burn',.008 if hi else 0,long=0)
 if not lo:
  plateform.box((0,-.74,.507),(.917,.033,.058),'iron',.007 if hi else 0,long=0)
  plateform.lathe((0,-.494,0),[(.241,.535),(.241,.553),(.226,.56)],'iron',20 if hi else 12)
  if hi:
   for side in (-1,1):
    for x in [.16,.378]:plateform.cyl((x*side,-.748,.508),(x*side,-.768,.508),.013,'bronze',7)
   for j in range(4):
    for i in range(4):
     x=(i-1.5)*.222
     body.box((x,-.119,.202+.178*j),(.218,.037,.171),'brick' if (i+j)%3 else 'burn',.005,long=0)
   for j in range(6):
    x=(j-2.5)*.148
    body.box((x,-.446,.151),(.141,.663,.045),'clay' if j%2 else 'brick',.005,long=1)
  if hi:
   for j in range(3):
    y=-.559+.119*j
    ember.cyl((-.299,y,.231),(.298,y+.061,.207),.057,'coal' if j%2 else 'burn',7)
   for j in range(6):
    y=-.61+.068*(j%2);x=-.28+.112*j
    ember.box((x,y,.184),(.088,.121,.046),'coal',.014)
  else:ember.box((0,-.355,.197),(.61,.334,.136),'coal')
 else:
  plateform.cyl((0,-.494,.531),(0,-.494,.56),.24,'iron',8)
  body.box((0,-.394,1.436),(.17,.58,.174),'blue')
  tile(tilework,0,-.725,1.19,.287,.287,'sun')
  tile(tilework,0,-.8,.946,1.191,.079,'frieze',5)
 for p in [body,arch,tilework,crest,plateform,ember]:print(p.name,p.tri());p.obj(r)
 boxcollider(r,(0,-.4,.80),(1.4,.8,1.6))
 empty('SOCKET_Stew',(0,-.494,.56),r)
 empty('SOCKET_Work',(0,-1.262,0),r)
 finish(r,'HOM-01',L)
if __name__=='__main__':
 for L in range(3):stove(L)
