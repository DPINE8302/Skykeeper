"""HOM-03 • back pivot against wall, lift-out shelf and jar rack, no room edits."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from objects import *
def rack(L):
 r=stage('HOM-03',L);hi=L==0;lo=L==2
 a=Part('OakUprights');s=Part('FixedShelves');c=Part('LiftShelf',(0,-.271,1.395))
 top=Part('TopJars');bits=Part('Preserves');trim=Part('CupHooks')
 # All usable shelves leave the front completely open and retain the fixed lower spine.
 for sign in (-1,1):
  x=sign*.680
  for y in [-.07,-.48]:
   a.box((x,y,1),(.132 if not lo else .14,.132 if not lo else .14,2),'oak',.014 if hi else 0,cap='cut')
   if not lo:
    for z in ([.135,.953,1.91] if hi else [.135,1.91]):
     a.box((x,(-.478 if hi else -.4825) if y<-.2 else -.0675,z),(.14,.135,.105),'iron',0)
     if hi and y<-.2:
      a.box((x,-.546,z),(.114,.006,.067),'bronze',0)
      for i in [-1,1]:
       a.cyl((x+i*.034,-.541,z),(x+i*.034,-.55,z),.012,'gold',6)
    if hi and y<-.2:
     a.box((x,-.546,.563),(.027,.007,.56),'honey')
     a.box((x,-.546,1.428),(.027,.007,.612),'honey')
  for z in ([.142,.97,1.911] if not lo else [.144,1.92]):
   a.box((x,-.277,z),(.084,.372,.076),'oak',.005 if hi else 0,long=1)
  if not lo:
   a.box((x,-.278,1.344),(.133,.386,.048),'honey',.005 if hi else 0,long=1)
   a.box((sign*.586,-.262,1.3495),(.074,.366,.039),'honey',long=1)
   for y in [-.129,-.396]:
    a.box((sign*.61,y,1.344),(.12,.046,.049),'oak',long=0)
  if hi:
   a.beam((x,-.437,.235),(x,-.1,.876),.042,.057,'honey',.004)
   a.beam((x,-.092,1.037),(x,-.459,1.854),.042,.057,'honey',.004)
 # Tall slats backed with visible shadow joints. Cross-straps on hidden side support lateral load.
 if not lo:
  for i in range(7 if hi else 4):
   dx=1.25/(7 if hi else 4)
   a.box((-.625+dx*(i+.5),-.047,1.022),(dx-.005,.035,1.744),'oak' if i%3 else 'honey',.004 if hi else 0)
  for x in [-.586,.586]:
   a.beam((x,-.017,.196),(0,-.017,.945),.052,.026,'oak')
  a.beam((-.568,-.016,1.024),(.572,-.016,1.86),.052,.029,'oak')
 else:
  a.box((0,-.041,1.027),(1.246,.041,1.798),'oak')
  for sign in (-1,1):
   a.box((sign*.623,-.263,1.349),(.172,.385,.04),'oak',long=1)
 for z in [.188,.602,1.004,1.431,1.956]:
  q=c if z==1.431 else s
  q.box((0,-.277,z-.031),(1.206 if q==c else 1.274,.422,.062),'honey',.005 if hi else 0,long=0,cap='cut')
  if not lo:q.box((0,-.489,z-.047),(1.2 if q==c else 1.282,.034,.079),'oak',.005 if hi else 0,long=0)
  if hi:
   q.box((0,-.505,z-.021),(1.184,.004,.008),'gold',long=0)
   if q!=c:
    for sign in [-1,1]:
     q.cyl((.532*sign,-.501,z-.05),(.532*sign,-.514,z-.05),.012,'bronze',6)
 # Five glazed crocks, tied linen lids, a useful open central reach shelf for KIT-05.
 for i,(x,y,z,h,w,m) in enumerate([(-.472,-.267,1.431,.302,.108,'apple'),(-.224,-.263,1.431,.27,.097,'oats'),(.017,-.226,1.431,.34,.11,'apple'),(.462,-.241,.188,.261,.111,'oats'),(.204,-.225,.188,.321,.099,'cobalt')]):
  if lo:
   if i in (0,1,2):top.box((x,y,z+h*.5),(2*w,2*w,h),m)
   continue
  jar=top if i<3 else bits
  profile=[(.78,0),(.98,.08),(1.,.675),(.767,.806),(.803,.864)] if hi else [(.9,0),(.98,.683),(.777,.86)]
  jar.lathe((x,y,z),[(w*b,h*t) for b,t in profile],m,8 if hi else 5,smooth=True)
  jar.lathe((x,y,z),[(w*.938,h*.782),(w*.828,h*.915),(w*.707,h)],'cloth',8 if hi else 5)
  if hi:jar.lathe((x,y,z),[(w*.937,h*.818),(w*.916,h*.851)],'braid',8,cap=False)
 # Teal hook eyes and two folded pantry linens. No additional catalogue counts.
 if not lo:
  for sign in (-1,1):
   x=.42+.075*sign
   if hi:
    trim.tube([(x,-.484,1.89),(x,-.527,1.89),(x,-.535,1.803),(x,-.516,1.791),(x,-.5,1.812)],.009,'bronze',5,X)
   else:trim.box((x,-.526,1.855),(.015,.015,.101),'bronze')
  for i in range(2):
   textile(bits,(-.319,-.26,.639+i*.068),(.425,.292,.066),'cloth',12 if hi else 8,3 if hi else 2,0,-1+3*i)
  bits.box((-.319,-.406,.674),(.052,.013,.141),'denim')
  bits.box((-.319,-.263,.745),(.052,.291,.01),'denim')
 if hi:
  # Traditional dentil beneath the crown.
  for x in np.linspace(-.45,.45,7):
   trim.box((x,-.448,1.85),(.061,.072,.055),'honey')
 for q in (a,s,c,top,bits,trim):print(q.name,q.tri());q.obj(r)
 boxcollider(r,(0,-.275,1),(1.5,.55,2));empty('SOCKET_Pitcher',(.323,-.344,1.004),r)
 empty('SOCKET_Shelf',(0,-.5,1.399),r)
 finish(r,'HOM-03',L)
if __name__=='__main__':
 for l in range(3):rack(l)
