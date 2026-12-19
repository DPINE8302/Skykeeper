"""Bellwake coasters. The river fleet carries cargo in the lee of the rocks.

A low transom, a full bilge and a tall stem distinguish the traders from the
winged courier. The frame on stocks shares moulds with the floating boats.
"""
from port_rigging import *
from scipy.interpolate import PchipInterpolator

# Body plan. Stations run stern to bow. Beam, rabbet and sheer are evaluated
# together so a new frame intersects the corresponding board on both sides.
moulds=np.array([(-6.72,1.03,-.42,3.04),(-5.55,1.78,-1.05,2.82),(-3.4,2.22,-1.33,2.27),
                 (-1.05,2.48,-1.41,1.98),(1.75,2.3,-1.4,2.05),(3.94,1.79,-1.22,2.31),
                 (5.93,.92,-.67,2.95),(7.41,.06,1.51,3.83)])
station=PchipInterpolator(moulds[:,0],moulds[:,1:],axis=0)
stations=np.linspace(-6.72,7.41,25)

def skin(z,t,s=1,out=0):
    w,low,high=station(z)
    breadth=w*(.11+.91*sin(1.784*t))+.044*t
    return s*(breadth+out),low+(high-low)*t,z-max(0,(z-4.2)/3.21)**3*(1-t)*1.43

def rubrail(f,s,t,w,c):
    for a,b in zip(stations,stations[1:]):
        f.beam(skin(a,t,s,.061),skin(b,t,s,.061),w,w*.86,c,True)

def shell(f,paint,on_stocks):
    # Three planks are off the unfinished side, exposing the ribs and the
    # spliced replacement knee above the timber cradle.
    for s in (-1,1):
        steps=11
        for j in range(steps):
            base=wood if j<3 else paint
            shade=tone(base,.82+.18*f.rng.random()+.017*j)
            a,b=j/steps,(j+1)/steps
            for k,(p,q) in enumerate(zip(stations,stations[1:])):
                if on_stocks and (j>=8 or (s==1 and (3<=k<=8 and j>=4 or j>4 and k>=14))):continue
                # A small rebate on each edge catches sunlight across the hull.
                def plank(offset):
                    vs=[skin(p,a,s,offset),skin(p,b,s,offset+.024),
                        skin(q,b,s,offset+.024),skin(q,a,s,offset)]
                    return vs if s==1 else vs[::-1]
                f.plate(plank(.028),plank(-.037),shade,True)
        rubrail(f,s,.294,.108,bronze if not on_stocks else oak)
        rubrail(f,s,.661,.122,oak)
        if not on_stocks:
            rubrail(f,s,.695,.065,gold)
            rubrail(f,s,.955,.114,gold)
            rubrail(f,s,1,.17,cedar)
        for i,z in enumerate(stations[1::2]):
            ribs=[skin(z,t,s,-.112) for t in np.linspace(0,1,10)]
            for a,b in zip(ribs,ribs[1:]):f.beam(a,b,.17,.2,oak,True)
            a,y,b=ribs[-1];h=.37 if on_stocks else .227
            f.box(a,y+h*.33,b,.198,h,.214,cedar,False)
            if not on_stocks:
                taper(f,(a,y+.14,b),(a,y+.25,b),.116,gold,.06)
                for t in (.375,.748,.919):
                    x,h,v=skin(z,t,s,.054)
                    taper(f,(x,h,v),(x+s*.055,h,v),.045,gold,n=7)
    for a,b in zip(stations,stations[1:]):
        f.beam(skin(a,0,0),skin(b,0,0),.33,.321,oak,True)
        f.face([skin(a,0,-1),skin(a,0),skin(b,0),skin(b,0,-1)],oak,True)
    for k in range(11):
        p,q=k/11,(k+1)/11
        f.face([skin(-6.72,p,-1),skin(-6.72,q,-1),skin(-6.72,q),skin(-6.72,p)],
               tone(paint,.8+.32*p),True)
        f.face([skin(7.41,p,-1),skin(7.41,p),skin(7.41,q),skin(7.41,q,-1)],oak,True)
    a,y,b=skin(7.41,0,0)
    f.beam((a,y-.1,b),(0,4.481,7.82),.313,.293,oak,True)
    f.beam((0,2.96,7.011),(0,4.07,7.674),.34,.324,cedar)
    if not on_stocks:
        f.beam((0,3.127,7.136),(0,3.57,7.423),.401,.412,gold)
        taper(f,(0,4.242,7.766),(0,4.612,7.93),.221,gold,.084)
bronze='#99582d'

def cradle(f):
    # The keel is 2.18 m above the stones. Heavy sleepers and diagonal
    # shores touch the ribs, with scarfed pads preventing damage to the hull.
    f.frame(0,2.18,0)
    shell(f,cedar,True)
    f.frame()
    for s in (-1,1):
        f.box(2.27*s,.254,0,.34,.472,14.6,oak)
        f.box(.434*s,.237,0,.279,.441,14.6,wood)
    for i,z in enumerate(stations[3:-2:3]):
        _,low,_=station(z)
        f.box(0,.185,z,5.7,.299,.392,tone(cedar,.91+.16*cos(i)))
        f.box(0,(low+2.28)*.5,z,.754,low+1.71,.604,wood)
        for s in (-1,1):
            x,h,v=skin(z,.536,s,.034)
            f.beam((s*2.53,.383,z),(x,h+2.18,v),.19,.248,wood,True)
            f.beam((s*1.21,.42,z),(x,h+2.18,v),.192,.185,cedar)
            f.box(x,h+2.18,v,.247,.38,.34,oak)
            f.box(s*2.54,.432,z,.401,.081,.44,iron,False)
            if i in (0,2,4):
                f.box(s*2.7,1.714,z,.177,3.43,.168,cedar)
                f.beam((s*2.7,.72,z),(s*2.7,2.979,z+1.13),.102,.12,wood)
    for s in (-1,1):
        f.box(s*2.67,2.917,.238,.627,.167,10.193,cedar)
        for i in range(3):
            f.box(s*2.67+(i-1)*.221,3.01,.238,.209,.042,10.14,tone(wood,1.07+.11*i),False)
    # Access from the stern. The centre rail is a continuous walking surface.
    f.beam((2.677,.054,-8.18),(2.677,2.986,-4.673),.932,.179,wood,True)
    for i in range(16):
        t=i/15
        f.box(2.68,.11+2.9*t,-8.136+3.453*t,.951,.117,.183,cedar,False)
    for j in range(6):
        f.box(-1.815+.026*j,.127+.155*j,-6.93,2.6,.136,.727,tone(cedar,.94+.04*j),True,4)
    item(f,'ShipwrightCaddy',-1.16,1.054,-7.01,8)
    item(f,'JoinersPlane',-2.347,1.054,-6.875,-14)
    item(f,'HawserCoil',1.33,.045,-7.23,26)
    item(f,'QuartermastersCask',1.21,.017,6.46)
    item(f,'HarborPennant',-2.665,3.096,3.48,-75,.978,263,False)

def deck(f):
    # Flush planking: walkable midship well between the transom and the yawl's stem.
    for a,b in zip(stations,stations[1:]):
        def at(z,s,y=1.63):
            w,low,hi=station(z)
            return s*(w-.047),max(y,low+.031),z
        top=[at(a,-1),at(b,-1),at(b,1),at(a,1)]
        f.plate(top,[(x,y-.21,z) for x,y,z in top],tone(wood,1.22+.14*f.rng.random()),True)
        for k in range(-6,7):f.beam(at(a,k*.144,1.643),at(b,k*.144,1.643),.022,.013,oak)
    for s in (-1,1):
        for z in (-4.17,-1,2.73,4.69):
            x,y,v=skin(z,1,s,-.227)
            taper(f,(x,1.61,v),(x,y+.33,v),.101,oak)
            taper(f,(x,y+.278,v),(x,y+.35,v),.154,gold)
        for z in (2.8,):
            x,y,v=skin(z,1,s,-.077)
            f.beam((x,y-.133,v),(x+s*.33,y+.13,v),.171,.132,wood)
            f.lamp(x+s*.31,y+.111,v,.842)

def cabin(f,paint):
    # Shallow barrel roof, copper bands, cabin skylight and arched horn panes.
    f.box(0,2.831,-3.345,2.99,2.389,3.846,paint)
    for h in (1.8,2.55,3.858,4.083):
        f.box(0,h,-3.345,3.141,.103,3.982,gold if h==2.55 else wood,False)
    for s in (-1,1):
        for z in (-5.201,-1.535):f.box(s*1.466,2.854,z,.21,2.46,.211,cedar)
        f.frame(s*1.51,0,-3.345,s*-90)
        for u in (-1.146,0,1.146):
            disc(f,u,3.279,-.039,.411,light,.087,18)
            f.box(u,2.989,-.075,.823,.61,.095,light,False)
            f.arc(u,3.279,-.107,.409,.109,.102,gold,11)
            for t in (-1,1):
                f.box(u+t*.457,2.995,-.105,.104,.683,.115,oak,False)
            f.box(u,3.275,-.133,.087,.981,.066,wood,False)
            f.box(u,3.204,-.141,.901,.078,.07,cedar,False)
        f.frame()
        for k in range(5):
            a,b=k*pi/10,(k+1)*pi/10
            def knot(t,z):return 1.719*s*sin(t),4.032+.614*cos(t),z
            top=[knot(a,-5.64),knot(a,-1.03),knot(b,-1.03),knot(b,-5.64)]
            if s==-1:top.reverse()
            f.plate(top,[(x,y-.163,z)for x,y,z in top],tone(paint,.8+.19*k),True)
            for z in (-5.59,-3.3,-1.08):
                f.beam(knot(a,z),knot(b,z),.124,.116,gold)
            for z in (-5.27,-1.41):
                f.face([knot(a,z),knot(b,z),(0,3.992,z)],cedar,True)
    f.box(0,4.61,-3.3,.833,.427,1.21,wood)
    f.box(0,4.875,-3.3,1.002,.122,1.379,cedar)
    f.box(0,2.631,-1.378,.958,2.03,.164,oak)
    f.box(0,3.275,-1.27,.556,.492,.083,light,False)
    for s in (-1,1):f.box(s*.546,2.643,-1.362,.174,2.068,.217,cedar)
    f.box(0,3.636,-1.32,1.346,.18,.281,gold,False)

def lateen(f,colour):
    top=(14.59,-4.94);tack=(5.638,6.47);clew=(5.182,-5.83)
    def sail(u,v):
        # Linen bellies away from the stays. The emblem follows the same fold.
        y,z=np.asarray(top)*u+np.asarray(tack)*v+np.asarray(clew)*(1-u-v)
        return .094+22.7*u*v*(1-u-v),y,z
    f.beam((0,*top),(0,*tack),.154,.184,wood)
    f.beam((0,*clew),(0,*tack),.166,.159,cedar)
    f.beam((0,*clew),(0,*top),.096,.115,oak)
    n=23
    for j in range(n):
        a,b=j/n,(j+1)/n
        for i in range(n-j):
            p,q=i/n,(i+1)/n
            c=tone(colour,1-.05*cos(j*.771+i*.071))
            f.face([sail(a,p),sail(b,p),sail(a,q)],c,False)
            if i+j+1<n:f.face([sail(b,p),sail(b,q),sail(a,q)],c,False)
    for j in range(1,8):
        y=j/8
        line(f,[sail(y,(1-y)*p)for p in np.linspace(0,1,10)],.027,hemp)
    inv=np.linalg.inv(np.column_stack((np.subtract(top,clew),np.subtract(tack,clew))))
    for t in (-1,1):
        def mark(a,r,s):
            y=8.584+r*cos(a);z=-1.845+s*r*sin(a)
            x,_,_=sail(*(inv@np.subtract((y,z),clew)))
            return x+.061*t,y,z
        for s in (-1,1):
            for j in range(20):
                a=.055+j*(pi-.11)/20;b=.055+(j+1)*(pi-.11)/20
                for k in range(5):
                    r=.075+.293*k
                    band=[mark(a,r,s),mark(b,r,s),mark(b,r+.293,s),mark(a,r+.293,s)]
                    f.face(band[::-1] if s==t else band,gold,False)
    rope(f,(0,14.53,-4.91),(0,12.036,1.29),.14,.063,tar)
    for s in (-1,1):
        rope(f,(0,5.173,-5.83),(s*1.318,2.864,-5.716),.221)
        rope(f,(0,5.62,6.46),(s*.764,2.97,5.97),.071)
    line(f,[(0,5.6,6.433),(0,4.35,7.921),(0,2.44,6.92)],.058,tar)

def coaster(f,kind):
    paint=(greenpaint,redpaint,blue)[kind]
    shell(f,paint,False)
    deck(f)
    if kind!=2:cabin(f,paint)
    else:
        f.box(0,1.975,-3.264,3.047,.68,3.933,wood)
        for i in range(9):f.box(0,2.362,-5.104+i*.46,3.118,.119,.452,tone(cedar,1-.09*sin(i)),True)
        for x in (-.968,0,.968):
            item(f,'MerchantsCase',x,2.429,-3.809)
            item(f,'QuartermastersCask',x,2.429,-4.725)
            item(f,'IndigoSailBolt',x,3.141,-3.809,16)
    top=13.767 if kind==0 else 11.661 if kind==1 else 9.266
    taper(f,(0,1.62,1.29),(0,top,1.29),.236,cedar,.094,n=12,solid=True)
    for y in (1.66,2.016,3.996,top-.36,top-.114):
        taper(f,(0,y,1.29),(0,y+.108,1.29),.261 if y<5 else .148,gold)
    f.lamp(0,top,1.29,.74)
    for s in (-1,1):
        for z in (-.803,2.012,4.006):
            rope(f,(0,top-.615,1.29),skin(z,1,s,-.029),.071,.055,tar)
        rope(f,(0,top-.172,1.29),(s*1.106,2.82,-5.604),.091,.047,hemp)
    if kind==0:
        lateen(f,canvas)
    else:
        # Harbour rules keep a working boat's sail brailed against the boom.
        f.beam((0,top-4,-5.2),(0,top-5.44,5.31),.179,.175,oak)
        taper(f,(0,top-3.85,-5.154),(0,top-5.289,5.24),.246,canvas,.266,n=11)
        for i in range(11):
            z=i-5;y=top-3.874-.138*i
            taper(f,(0,y+.011,z-.068),(0,y-.011,z+.068),.288,redpaint if i in (0,10) else hemp,n=10)
        for z in (-5,5):rope(f,(0,top-.178,1.29),(0,top-3.903-(z+5)*.14,z),.153,.067,tar)
    item(f,'HawserCoil',1.316,1.657,-.411,32)
    item(f,'CoopersTub',-1.269,1.657,-.542,0)
    item(f,'QuartermastersCask',.694,1.657,3.378,0)
    item(f,'MerchantsCase',-.641,1.657,3.321,15)

def berth(f,shore,x,dz,y):
    # The central gangplank clears the rail at both tide marks. The two
    # mooring lines independently tie a bow and a stern cleat to the quay.
    at=(x,y+.098,dz)
    lip=(shore*2.594,2.105,0)
    foot=(shore*1.346,1.754,0)
    for a,b,count in [(at,lip,11),(lip,foot,4)]:
        f.beam(a,b,1.542,.123,oak,True)
        for j in range(count):
            v=np.subtract(b,a)
            f.beam(tuple(a+v*j/count),tuple(a+v*(j+.96)/count),1.588,.176,
                   tone(cedar,.81+.26*f.rng.random()))
    for sign in (-1,1):
        rope(f,skin(sign*4.468,1,shore,.086),
             (x,y+.713,dz+sign*6.628),.674,.071,hemp)
        f.box(x,y+.264,dz+sign*6.628,.393,1.132,.426,oak,True)
        f.box(x,y+.741,dz+sign*6.628,.471,.111,.488,gold,False)

def fleet(pts,norm,water):
    # These berths were sounded against the existing shoreline rocks. Keep
    # the open reach between the yard and the fish stairs for the courier.
    for name,kind,i,u,turn,s in [
            ('Refit',-1,65,-5.36,0,1),
            ('Indigo-coaster',2,31,11.83,3,.932),
            ('Solstice',0,61,12.27,178,1.019),
            ('Orchard-hoy',1,95,11.84,-4,.839)]:
        x,h,z=pts[i];dx,dz=norm[i]
        a=degrees(atan2(-dz,dx))+turn
        y=water if kind>=0 else h+.025
        f=Fabric('Bellwake-'+name)
        start=len(props)
        if kind<0:
            cradle(f)
        else:
            coaster(f,kind)
            pitch=1 if turn>90 else -1
            bx,bz=rot((5.254-u)/s,0,-turn)
            berth(f,pitch,bx,bz,(h+.079-y)/s)
        x+=u*dx;z+=u*dz
        # All moveable fittings start in the shipwright's frame. Compose the
        # final pose once so the instances and their collision bodies agree.
        for q in props[start:]:
            px,py,pz=anchor(q['p'])
            a1,c1=pos(x,z,a,px*s,pz*s)
            q['p']=vec(a1,y+py*s,c1)
            q['angles']['y']+=a
            q['scale']=vec(*(val*s for val in anchor(q['scale'])))
        f.save(baked=True,lod=True)
        place(f.name,f.name,'B2' if kind<0 else 'B5',name.replace('-',' '),
              (x,y,z),a,scale=s,radius=19)
