"""Display height proof and stroke-by-stroke line tests using the LOD0 GLBs."""
from motion import *
meta=json.loads((D/'source'/'study.json').read_text());dims=meta['boxes']
fit=json.loads((D/'qa'/'M-09.json').read_text())
table=dims['FUR-01'][1];seat=dims['FUR-07'][1]
seat_y=seat+.76;eye=1.612;mount=1.606;axis=.257
yc=seat_y-axis;ys=eye-axis;work=fit['station'][1]-fit['table_scope_centre'][1]
seat_gap=fit['station'][1]-dims['FUR-07'][2]/2-fit['schematic_centres']['FUR-01'][1]-dims['FUR-01'][2]/2
assert np.allclose([table,seat,seat_y,yc,ys,seat_gap,work],[.8,.46,1.22,.963,1.355,.16,.775])
# Test centre of each raised numeral stroke against all exported triangles.
def targets(i,k):
 text=str(i or (24 if k else 12));dim=.024 if k else .047
 u=(1.,0.,0.);v=(0.,0.,-1.) if k else (0.,1.,0.)
 a=math.pi*i/6
 c=np.array((0,.1168,.203) if k else (.669*math.sin(a),.669*math.cos(a),.049))
 font=['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg']
 for j,ch in enumerate(text):
  for f in font[int(ch)]:
   x,y=dict(a=(0,.5),b=(.222,.25),c=(.222,-.25),d=(0,-.5),e=(-.222,-.25),f=(-.222,.25),g=(0,0))[f]
   yield c+dim*((x+.61*(j+.5-.5*len(text)))*np.array(u)+y*np.array(v))
def measure(k,i,view):
 parts=pose(k,-i*15 if k else 0,0 if k else i*30);src=np.array(view)
 tri=np.concatenate([p[idx]for p,n,t,idx,im in parts]);a,b,c=tri.transpose(1,0,2);e=b-a;f=c-a
 diff=src-a;q=np.cross(diff,e);h=(f*q).sum(axis=1)
 values=[]
 for target in targets(i,k):
  d=target-src;p=np.cross(d,f);det=(e*p).sum(axis=1);denom=np.where(abs(det)<1.e-16,np.inf,det)
  u=(diff*p).sum(axis=1)/denom;v=(q*d).sum(axis=1)/denom;t=h/denom
  ids=np.where((u>=-1.e-8)&(v>=-1.e-8)&(u+v<=1+1.e-8)&(t>1.e-6))[0]
  nearest=t[ids].min()
  values.append(bool(abs(1.-nearest)<1.e-5))
 return [i or (24 if k else 12),sum(values),len(values)]
back=2.100
disc=[measure(0,i,(0,eye-mount,back))for i in range(12)]
bridge=[measure(1,i,(0,axis,work)) for i in range(0,24,3)]
detail=[measure(1,i,(0,.68,.348))for i in range(0,24,3)]
assert all(n==r for i,n,r in disc+detail)
field=math.degrees(2*math.atan(.756/(back-.1)))
result=dict(AST04=dict(mount=mount,front_observer_Z=.565,touch_height=mount-.694,reach_Z=.565-.047,body_to_face=.565-.32-.1,full_read_observer_Z=back,full_read_required_vertical_degrees=field),AST06=dict(table=table,axis_on_table=table+axis,standing_floor=ys,standing_lift=ys-table,standing_eye=eye,seated_floor=yc,seated_lift=yc-table,seated_eye=seat_y,stool=seat,removed_top=ys-yc,stool_table_gap=seat_gap,posture_eye_delta=.76),reading=['mark','visibleStrokeCentres','totalStrokeCentres'],AST04_front=disc,AST06_eye=bridge,AST06_detail=detail,detail_from_root=[0,.68,.348],limits='Numbers on LOD0. Static tabletop bridge on zero, scale to chosen major mark. Disc cursor to each point, sky parked. Visibility samples, not readability guarantee.')
(D/'qa'/'station.json').write_text(json.dumps(result,indent=2));print(result)
navy='#183547';blue='#557589';ink='#143449';caramel='#956029';teal='#0c7d76';sand='#d5b489'
im=Image.new('RGB',(2060,1350),'#faf8f2');g=ImageDraw.Draw(im)
def text(*args):title(g,*args)
text(50,42,'MERIDIAN HOUSE    /    Keeper heights',47)
text(2004,62,'SK–36    •    ELEVATIONS    /    metres',25,caramel,'ra')
text(50,133,'Proposals for CORE      /      Same scale throughout. Instruments projected from the exported GLBs; figures and fixtures are diagrams.',24,teal)
side=636;span=2.64;s=side/span;middle=1.245
for j,centre in enumerate([mount,ys,yc]):
 x=50+j*(side+26);y=256
 text(x,202,['AST–04    /    Front','AST–06    /    Standing','AST–06    /    Seated'][j],29,navy)
 eye_pos=[(0,0,1),(-1,0,0),(-1,0,0)][j]
 im.paste(frame(assets[int(j>0)],eye_pos,span,middle-centre,False,1436,side),(x,y))
 def pt(z,h):return round(x+side*.5+z*s),round(y+side*.5-(h-middle)*s)
 def line(points,c,w):g.line([pt(*p)for p in points],fill=c,width=w,joint='curve')
 def block(z,h,W,H,c):g.rectangle([pt(z-W/2,h+H),pt(z+W/2,h)],fill=c)
 def dot(z,h,r,c):g.ellipse([pt(z-r,h+r),pt(z+r,h-r)],fill=c)
 def lab(z,h,t,c=navy):text(*pt(z,h),t,20,c,'lm')
 def measureZ(z,h,t):
  line([(z,0),(z,h)],caramel,2)
  for a in [0,h]:line([(z-.03,a),(z+.03,a)],caramel,2)
  lab(z+.04,h+.08,t,caramel)
 line([(-1.32,0),(1.32,0)],navy,4)
 z=[1.04,.775,.775][j];ey=seat_y if j==2 else eye
 if j:
  block(-.06,.74,.90,.06,blue);block(-.06,.0,.10,.74,blue);block(-.06,0,.74,.039,blue)
  block(0,table,.648,yc-table,sand)
  if j==1:block(0,yc,.648,ys-yc,'#c18a4d')
  if j==2:
   block(z,0,.074,seat,blue);block(z,seat-.05,.45,.05,blue);block(z,0,.37,.037,blue)
  measureZ(-1.19,ey,f'{ey:.3f} eye')
  line([(-1.19,ey),(z,ey)],teal,2)
  lab(-1.15,2.31,f'Lift    +{centre-table:.3f} m')
  lab(-1.15,2.11,'Root    '+f'{centre:.3f} m',caramel)
  if j==2:lab(.934,.319,'Seat',caramel)
 else:
  measureZ(-1.194,mount,'1.606')
  line([(-1.194,mount),(-.75,mount)],caramel,2)
  dot(0,.912,.02,teal);line([(0,.912),(0,.638)],teal,2)
  lab(-.42,.562,'Low touch    0.912',teal)
 # Viewer schematic: eye level rather than a fitted skeleton.
 dot(z+.05,ey+.037,.113,ink)
 line([(z+.056,ey-.025),(z+.035,ey-.299),(z+.07,ey-.622)],ink,51)
 line([(z+.034,ey-.148),(z-.049,ey-.40),(z-.17,ey-.506)],blue,21)
 dot(z-.012,ey,.018,'#f4cf83')
 line([(z+.032,ey-.545),(z+.05,ey-.67)],ink,56)
 if j<2:
  for a in (-1,1):line([(z+.044,ey-.635),(z+.065*a,.494),(z+.075*a,.052),(z+.075*a-.099,.052)],ink,31)
 else:line([(z+.05,ey-.65),(z-.268,.56),(z-.218,.052),(z-.358,.052)],ink,38)
 for n,t in enumerate([['Mount centre 1.606 m','Touch from Z +0.565 m','Read whole disc from +2.100 m'],['Eye 1.612 m above floor','0.800 table + 0.555 lift + 0.257 axis','FUR–07 stowed for route test'],['Eye 0.760 m above a 0.460 m seat','0.800 table + 0.163 lift + 0.257 axis','Remove 0.392 m upper block']][j]):text(x+8,922+43*n,t,24,caramel if n==1 else navy)
text(50,1100,'The parked alidade is level with the eye. Its scale is nearly edge-on at this height; lean in or use a separate inspection view.',25,teal)
text(50,1164,'Standing approach measured with the stool stowed. Placing it at the station gives 0.160 m between the stool and table boxes.',23,navy)
text(50,1220,'Do not infer seated access, posture, knee or hand clearance, camera behaviour or physical stability from this drawing.',23,navy)
text(50,1285,'Disc figure is beside the object for scale only. No live room or interaction assignments.',20,caramel)
im.save(D/'qa'/'keeper-station.png')
# Project the actual scale window rather than a diagram, confirming orientation and contrast of the numerals.
proof=Image.new('RGB',(1690,1050),'#fbf9ef');g=ImageDraw.Draw(proof)
text(46,37,'SIGHTING ALIDADE    /    The eight major marks',39,navy)
text(47,116,'Turn only Scale_Y; leave Bridge_Y at zero. Vertical plan projection of the actual LOD0 mesh.',24,teal)
for j in range(8):
 i=j*3;pic=frame(pose(1,-15*i,0),(0,1,1e-7),.628,.146,False,1776,1776)
 cx=888;cy=888+round(1776*.203/.628)
 x=46+j%4*401;y=187+405*(j//4)
 proof.paste(pic.crop((cx-173,cy-178,cx+173,cy+168)),(x,y))
 text(x,y+349,f'{i or 24:02d}     /     {-(15*i)}°',22,caramel)
text(46,997,'Readable scale is for near inspection. Keep the front mark in the open pointer; sightline and overhead reading are separate views.',21,navy)
proof.save(D/'qa'/'register.png')
