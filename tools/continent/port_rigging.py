"""Joinery shared by the quay, the yard and the coastal traders."""
from arcades import *
hemp='#c69459'
tar='#402f25'
canvas='#f1d3a1'
umber='#784121'
iron='#403d37'
greenpaint='#21656a'
redpaint='#9a4432'
for c in (umber,tar,greenpaint,redpaint):finishes[c]=250

def taper(f,a,b,r,paint,end=None,n=8,solid=False):
    # Turn a spar, stay or roller about an arbitrary axis, with capped ends.
    e=np.subtract(b,a)
    if np.linalg.norm(e)<.001:return
    e=e/np.linalg.norm(e)
    i=np.cross(e,[0,1,0] if abs(e[1])<.92 else [0,0,1])
    i=i/np.linalg.norm(i)
    j=np.cross(e,i)
    spokes=[i*cos(t*pi*2/n)+j*sin(t*pi*2/n) for t in range(n)]
    f.plate([tuple(b+q*(r if end is None else end)) for q in spokes],
            [tuple(a+q*r) for q in spokes],paint,solid)

def line(f,points,size=.046,c=hemp):
    for a,b in zip(points,points[1:]):f.beam(a,b,size,size,c)

def rope(f,a,b,drop=.38,size=.047,c=hemp):
    line(f,[(x+(u-x)*p,y+(v-y)*p-4*p*(1-p)*drop,z+(w-z)*p)
            for (x,y,z),(u,v,w) in [(a,b)] for p in np.linspace(0,1,9)],size,c)

def winch(f,x,y,z,r):
    # Chestnut cheeks, brass axle and worn hemp drum.
    for sign in (-1,1):
        f.box(x,y*.5,z+sign*.62,.355,y+.45,.16,oak,True)
        f.box(x,y*.13,z+sign*.62,.68,y*.26,.27,iron,False)
        disc(f,x,y,z+sign*.48,r*1.21,wood,.143,20)
        disc(f,x,y,z+sign*.72,.163,iron,.11,12)
    taper(f,(x,y,z-.46),(x,y,z+.46),r,hemp,n=14)
    taper(f,(x,y,z-.89),(x,y,z+.89),.098,gold)
    for j in range(9):
        a=z+(j-4)*.10
        taper(f,(x,y,a-.031),(x,y,a+.031),r*1.035,cedar,n=12)
    for j in range(6):
        end=(x+.678*sin(j*pi/3),y+.678*cos(j*pi/3),z-.886)
        taper(f,(x,y,z-.886),end,.063,wood)
        taper(f,end,(end[0],end[1],end[2]-.11),.074,gold)

def block(f,x,y,z,r):
    taper(f,(x,y,z-r*.53),(x,y,z+r*.53),r*.94,iron,n=16)
    for t in [-1,1]:
        disc(f,x,y,z+t*r*.492,r,gold,r*.128,20)
        f.box(x,y+r*.1,z+t*r*.713,r*1.04,r*2.57,r*.374,wood,False)
        disc(f,x,y,z+t*r*.96,r*.244,polish,r*.147,10)

def chain(f,x,y,z,drop):
    for j in range(ceil(drop/.127)):
        h=y-j*.127
        # Staggered links visibly alternate in section.
        a,b=(.053,0)if j%2 else (0,.053)
        line(f,[(x,h+.101,z),(x+a,h+.052,z+b),(x+a,h-.052,z+b),(x,h-.101,z),
                (x-a,h-.052,z-b),(x-a,h+.052,z-b),(x,h+.101,z)],.032,iron)

def derrick(f,reach=4.95,lift=5.46):
    # Timber trestles rest on a granite shoe. A target on the wharf side
    # registers the old cargo height against the lowered lake.
    f.box(0,.134,0,1.87,.268,2.21,basalt)
    f.box(0,.317,0,1.68,.16,2.07,ash)
    f.box(0,lift*.5+.27,0,.55,lift-.14,.56,wood)
    for sign in (-1,1):
        f.box(0,.548,.637*sign,1.67,.293,.296,oak)
        f.beam((0,.605,.85*sign),(0,2.83,0),.217,.316,cedar,True)
        f.beam((-.653,.624,0),(-.13,1.786,0),.285,.239,wood)
        f.beam((0,2.73,sign*.188),(reach*.663,lift-.195,sign*.188),.236,.231,wood)
        f.beam((-.73,lift-.814,sign*.202),(-.12,lift-.167,sign*.202),.194,.24,oak)
        for x,y in [(0,3.01),(0,lift-.175),(reach*.622,lift-.24),(-.79,lift-.145)]:
            disc(f,x,y,sign*.332,.092,polish,.128,10)
    for h in [.62,1.134,2.39,2.67,lift-.74,lift+.053]:
        f.box(0,h,0,.602,.158,.641,iron,False)
        for sign in (-1,1):disc(f,0,h,sign*.337,.043,gold,.04,8)
    f.box(reach*.5-.402,lift-.202,0,reach+1.37,.424,.56,oak)
    f.box(reach*.5-.402,lift+.053,0,reach+1.64,.111,.624,cedar,False)
    f.box(-.88,lift-1.04,0,.33,2.45,.382,oak,True)
    for h in [lift-1.74,lift-1.22,lift-.282]:
        f.box(-.88,h,0,.391,.139,.433,iron,False)
    rope(f,(-.87,lift-.202,0),(0,1.12,0),.117,.071,tar)
    winch(f,.653,1.13,0,.32)
    taper(f,(.671,1.46,0),(.558,lift+.214,0),.053,hemp)
    block(f,.558,lift+.13,0,.249)
    block(f,reach,lift+.134,0,.288)
    rope(f,(.558,lift+.405,0),(reach,lift+.411,0),.062,.072)
    chain(f,reach,lift-.09,0,1.36)
    block(f,reach,lift-1.64,0,.267)
    line(f,[(reach,lift-1.937,0),(reach,lift-2.113,0),(reach-.214,lift-2.271,0),
            (reach-.216,lift-2.432,0),(reach-.085,lift-2.579,0),(reach+.088,lift-2.579,0),
            (reach+.206,lift-2.473,0),(reach+.192,lift-2.323,0)],.089,iron)
    f.box(.605,2.77,0,.783,.103,.143,oak,False)
    f.box(.939,2.65,0,.087,.29,.1,gold,False)
    f.lamp(.94,1.9,0,.81)

def item(f,m,x,y,z,turn=0,s=1,dist=144,collide=True):
    # Position and collision both use First Light's authored pivot. Keep
    # hanging lamps, small goods and rope ends out of the capsule's path.
    a,b,d=f.tx((x,y,z))
    prop(m,a,b,d,f.base[3]+turn,s,dist)
    if not collide:return
    p=profiles[m]
    w,h,depth,cx,cy,cz=(float(p[key])*s for key in ('Width X','Height Y','Depth Z','Min X','Min Y','Min Z'))
    if h<.45:return
    if m in ('QuartermastersCask','CoopersTub','CopperStool','BellwakeCapstan'):
        r=w*(.313 if m=='BellwakeCapstan' else .476)
        f.lathe(x,z,[(y,r),(y+h,r),(y+h,0)],None,10,True)
    elif m=='BellwakeHoist':
        f.box(x,y+h*.45,z,.476*s,h*.91,.497*s,None,True,turn)
        f.box(x,y+.354*s,z,1.16*s,.74*s,.992*s,None,True,turn)
    else:
        u,v=pos(x,z,turn,cx+w*.5,cz+depth*.5)
        f.box(u,y+cy+h*.5,v,w*.93,h*.99,depth*.92,None,True,turn)

def apron(f,span=5.1,reach=3.2,c=canvas,trim=rust):
    # Scalloped canvas stretched from an arch to a timber spar. The front
    # struts stand just inside the outer corners, leaving an open shopfront.
    for x in (-span*.48,span*.48):
        f.box(x,1.559,-reach,.113,3.117,.112,oak,True)
        f.lathe(x,-reach,[(2.98,.128),(3.09,.126),(3.187,.042)],gold,9)
        f.beam((x,2.95,-reach),(x,3.88,-.13),.089,.105,oak)
        f.beam((x,2.1,-reach),(x,3.02,-reach+.882),.089,.105,cedar)
    f.box(0,2.912,-reach,span+.33,.113,.126,wood,False)
    f.box(0,3.823,-.06,span+.36,.129,.259,oak,False)
    for i in range(9):
        x1=span*(i/9-.5);x2=span*((i+1)/9-.5)
        def at(u,t):
            return u,3.89-.88*t-.31*sin(pi*t)-.066*sin(pi*(u-x1)/(x2-x1)),-t*reach
        for j in range(5):
            a,b=j/5,(j+1)/5
            f.face([at(x1,a),at(x2,a),at(x2,b),at(x1,b)],tone(c,.96+.05*cos(i)),False)
        poly=[at(x1,1),at(x2,1),(x2,2.844,-reach-.042),((x1+x2)*.5,2.771,-reach-.042),(x1,2.844,-reach-.042)]
        f.face(poly,c,False)
        line(f,poly[2:],.042,trim)
        line(f,[at(x1,j/5) for j in range(6)],.026,trim if i in (0,8) else pearl)
    line(f,[at(span*.5,j/5) for j in range(6)],.024,trim)

def stack(f,h):
    # Two courses of cargo with a labelled roll ready to be lifted.
    item(f,'MerchantsCase',-.481,h,-.41,-2)
    item(f,'MerchantsCase',.509,h,-.354,2)
    item(f,'MerchantsCase',.11,h,.587,6)
    item(f,'MerchantsCase',-.116,h+.71,-.401,-4)
    item(f,'IndigoSailBolt',-.102,h+1.423,-.386,-11)
    item(f,'HawserCoil',.1,h+.71,.526,12)

def capstan(f,rot=0):
    # Original stone shoe and the two spliced handspikes.
    f.box(0,.074,0,1.47,.148,1.52,sand)
    f.box(0,.156,0,1.25,.069,1.28,cedar,False)
    item(f,'BellwakeCapstan',0,.19,0,rot,1.153,222)
    item(f,'HawserCoil',1.146,.012,.514,32,1.2)

def quayside(pts,norm):
    # Cue points are station indices, with distances positive toward water.
    # Keep the running strip from -2 to +2 clear of cases and uprights.
    for name,mark,start,stop in [
            ('Moorings','B1',0,41),('Slip','B2',41,70),('Bitts','B5',70,len(pts)-1)]:
        f=Fabric('Working-'+name)
        mint=len(props)
        center=pts[(start+stop)//2]
        def at(i,u,v=0,r=0):
            x,y,z=pts[i];dx,dz=norm[i]
            x+=dx*u-dz*v;z+=dz*u+dx*v
            f.frame(x-center[0],y-center[1]+.025,z-center[2],degrees(atan2(-dz,dx))+r)
        for i in range(start,stop):
            if i%4==2 and i not in (18,30,50,62,86,94):
                at(i,4.898);item(f,'DoubleMooringBitts',0,.044,0,0,1.08,199)
            if i in (12,16,22,29,36,47,53,59,71,75,82,93,99):
                at(i,4.042);item(f,'HawserCoil',0,0,0,24+i,1.24)
            if i in (18,44,51,68,86,99):
                at(i,3.864,-.286,3-i%13);stack(f,0)
                at(i,4.022,1.267)
                item(f,'QuartermastersCask',0,0,0,26,1.096)
                item(f,'CoopersTub',.085,.0,1.046,4)
            if i in (24,32,60,75,90,104):
                at(i,3.661,-.323)
                item(f,'QuartermastersCask',.28,0,.383,17,1.077)
                item(f,'QuartermastersCask',-.699,0,.564,1,.963)
                item(f,'MerchantsCase',-.217,0,-.583,-8,1.026)
                item(f,'IndigoSailBolt',-.249,.732,-.532,14)
            if i in (13,39,70,82):
                at(i,3.5)
                item(f,'BellwakeHoist',0,0,0,4+i%5,1.49,350)
                at(i-1 if i not in (13,70) else i+1,3.33,-.16)
                capstan(f,19)
            if i in (21,52):
                at(i,-5.621,0,4 if i==21 else -6)
                derrick(f,5.35 if i==21 else 5.03,5.78)
                at(i,-4.93,-2.724,2)
                stack(f,0)
                at(i,-5.989,2.188)
                item(f,'QuartermastersCask',.02,0,0,-31,1.1)
                item(f,'HawserCoil',.07,1.124,.016,12)
                item(f,'MerchantsCase',1.241,0,-.122,-5)
                item(f,'CoopersTub',.632,0,1.045,17)
            if i in (26,34,54,81,101):
                at(i,-5.27,0,12+i%4)
                item(f,'QuaysideDolly',0,0,0,-25,1.01)
        for q in props[mint:]:q['p']=vec(*(np.array(anchor(q['p']))+center))
        district(f,*center,105,mark)
