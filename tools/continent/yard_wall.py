"""Bonded orchard terrace with an open scupper, weep holes and worn stone stairs."""
from yard_forms import *


def stair(f):
    rng=Random('Orchard thresholds')
    for i in range(8):
        x=3.1+.42*i
        y=.095+.15*(i+1)
        # Collision follows the actual tread surfaces. No substitute steep ramp.
        f.box(x+.21,(y-.10)/2,-8.4,.42,y+.10,2.16,None,True)
        f.box(x+.237,(y-.157)/2,-8.4,.418,y+.083,2.182,LIME,False)
        if f.level:
            f.box(x+.213,y-.075,-8.4,.426,.15,2.17,MASON[i%4],False)
            continue
        split_at=(-8.06,-8.81,-8.36,-8.94,-8.14,-8.64,-8.32,-8.93)[i]
        # The bottom three steps have settled most around the middle tread.
        # Leave the protected edge square at the cheek, chip the leading edge.
        for j,(a,b) in enumerate([(-9.49,split_at-.004),(split_at+.004,-7.31)]):
            break_a,break_b=(.095,.044) if (i,j)==(1,1) else (rng.uniform(.012,.043),rng.uniform(.012,.056))
            back=x+.411
            p=[(x+.014,a+break_a),(x,b-break_b),(x+break_b,b),(back-.008,b),
               (back,b-.023),(back,a+.018),(back-.015,a),(x+break_a,a)]
            if j==1:
                p=[(x+.012,a+break_a),(x+.005,b-break_b),(x+break_b,b),(back-.008,b),
                   (back,b-.023),(back,a+.015),(back-.016,a),(x+break_a,a)]
            c=tone(rng.choice(MASON),rng.uniform(.94,1.025))
            if i==5 and j==0:
                c=ink('#d9ccb0','ashlar')  # replacement after the top landing shifted
            if (i,j) in ((4,0),(1,1)):
                # Two old breaks cross the nosing and continue into the bed. The
                # high tip was knocked off on the downhill side of each joint.
                zeta=a+(b-a)*.64
                p1=[p[0],(x+.014,zeta-.046),(x+.062,zeta-.01),(back,zeta+.061)]+p[5:]
                p2=[(x+.014,zeta+.027)]+p[1:5]+[(back,zeta+.072),(x+.062,zeta+.005)]
                flag(f,p1,y-.008,.117,.011,c,.01)
                flag(f,p2,y-.001,.116,.010,tone(c,.974),.01)
            else:
                flag(f,p,y-rng.uniform(.001,.008),.116,rng.uniform(.012,.022),c,.014)
            ashlar(f,x+.189,y-.13,(a+b)*.5,.305,.061,b-a+.001,tone(c,.85),.008,.025)
        # Recessed mortar within the joints and beneath each nosing.
        f.box(x+.233,y-.056,-8.4,.375,.08,2.18,LIME,False)


def drain(f):
    """Glazed half-pipe as a removable liner in a carved stone outlet."""
    z=-11.60
    section=[(-.181,-.068),(-.181,.115),(-.152,.133),(-.115,.112),
             (-.10,.052),(-.079,.024),(-.038,.004),(.038,.004),
             (.079,.024),(.10,.052),(.115,.112),(.152,.133),(.181,.115),(.181,-.068)]
    def point(x,i):
        u,v=section[i]
        return x,.18+.085*(x-3.1)+v,z+u
    for i in range(len(section)):
        a,b=(i-1)%len(section),i
        c=DAMP if 4<=i<=10 else WEATHER
        # Front reveal is cut in facets from the curved liner down to the bed.
        f.face([point(3.10,b),point(3.10,a),point(4.25,a),point(4.25,b)],c,False)
        if i>1 and i<13:
            def base(j):
                p=point(3.10,j)
                return p[0],.112,p[2]
            f.face([base(a),base(b),point(3.10,b),point(3.10,a)],c,False)
    ashlar(f,3.458,.025,z,.542,.204,.421,DAMP,.018,.06)
    f.box(3.758,.349,z,.05,.321,.458,ink('#302a24','wet'),False)
    f.box(3.474,.119,z,.748,.17,.342,None,True)
    if f.level:
        return
    for s in (-1,1):
        tube(f,[(3.106,.311,z+s*.145),(3.138,.316,z+s*.145),
                (3.616,.356,z+s*.145)],.008,BUTTER,6)
        ashlar(f,3.314,.289,z+s*.211,.296,.258,.083,WEATHER,.012,.04)
    for j in range(-2,3):
        tube(f,[(3.55,.235,z+.070*j),(3.555,.423,z+.070*j)],.009,IRON,7)
    for h in (.263,.397):
        tube(f,[(3.532,h,z-.194),(3.532,h,z+.194)],.012,IRON,8)
    for j in range(-2,3):
        ellipsoid(f,(3.526,.397,z+.070*j),.009,.012,.013,BRONZE,7,3)
    # The liner discharges across the lip into the lane's shallow open gutter.
    ripple=ink('#769397','wet',rough=.18)
    f.face([(3.10,.191,z-.049),(3.10,.191,z+.052),(3.244,.204,z+.064),
            (3.588,.234,z+.046),(3.588,.234,z-.048),(3.311,.209,z-.054)],ripple,False)
    f.face([(3.10,.158,z-.048),(3.10,.158,z+.048),(3.10,.191,z+.052),(3.10,.191,z-.049)],
           ripple,False)


def faced(f,x,a,b,lo,hi,depth,c,cap,rng):
    """A front arris cut from a pitched block. Tool marks are part of the silhouette."""
    height = hi-lo
    def exposed(z,y,p):
        return (x+.05*(y-lo)+p,y,z)
    # Stones below the cream cap are coarser. Two corners are free to flake.
    low=lo<.45
    jag=.016 if low else .009 if not cap else .006
    flaw=(rng.randrange(8) if rng.random()<(.71 if low else .42) else -1)
    w=b-a
    segments=[(a,lo+.026),(a+.024,lo),(a+w*.39,lo),(b-.031,lo),
              (b,lo+.022),(b,hi-.026),(b-.021,hi),(a+w*.63,hi),
              (a+.03,hi),(a,hi-.021)]
    front=[];shoulder=[];back=[]
    for j,(z,y) in enumerate(segments):
        k=min(.048,w*.14) if j==flaw else 0
        dz=(1 if z<(a+b)*.5 else -1) if j not in (2,7) else 0
        dy=1 if y<(lo+hi)*.5 else -1
        stone=rng.uniform(.011,.024)
        front.append(exposed(z+dz*(stone+k),y+dy*(stone*.82+k*.64),rng.uniform(-jag,jag)))
        shoulder.append(exposed(z,y,rng.uniform(.026,.047)+k*.43))
        back.append((x+depth,y,z))
    # Tooling is shallower through the middle of the finished face.
    centre=exposed((a+b)*.5,(lo+hi)*.5,-.008)
    for j in range(len(front)):
        # Broad scabbling is rounded over by years of handling. The short
        # arris chips keep their own hard planes.
        tri=[centre,front[j-1],front[j]]
        f.face(tri,c,False,normals=[norm((-1,.047+(v[1]-centre[1])*.31,(v[2]-centre[2])*.142))
                                   for v in tri])
        f.face([shoulder[j-1],shoulder[j],front[j],front[j-1]],c,False)
        f.face([back[j-1],back[j],shoulder[j],shoulder[j-1]],c,False)
    f.face(back[::-1],tone(c,.91),False)


def front_wall(f):
    rng=Random('Street coursing')
    def run(lo,hi,z0,z1,x0,field,cap=False):
        if z1-z0<.056:return
        y=(hi+lo)*.5
        x=x0+.078*y-.064*cap
        depth=.601+.072*cap
        f.box(x+.054+depth*.43,y-(.013 if cap else 0),(z0+z1)*.5,depth*.86,hi-lo-(.026 if cap else 0),z1-z0,LIME,False)
        if f.level==2:
            f.box(x+depth*.5,y,(z0+z1)*.5,depth,hi-lo,z1-z0,field[0],False)
            return
        s=split(z0,z1,rng.uniform(.455,.73) if not cap else .755,rng,.29)
        for a,b in zip(s,s[1:]):
            face=x+rng.uniform(-.014,.019)
            c=tone(rng.choice(field),rng.uniform(.95,1.034))
            if f.level==0:
                faced(f,face,a+.005,b-.005,lo+.005,hi-.005,depth,c,cap,rng)
            else:
                ashlar(f,face+depth*.5,y,(a+b)*.5,depth,hi-lo-.009,b-a-.009,c,.021 if cap else .014,.085)
    def slit(z0,z1,x,y):
        f.box(x+.184,y,(z0+z1)*.5,.052,.147,z1-z0,CHINK,False)
        if f.level: return
        for s in (-1,1):
            ashlar(f,x+.104,y+.092*s,(z0+z1)*.5,.23,.086,z1-z0+.038,WEATHER,.009,.06)
    beds=(-.122,.121,.432,.671,.928,1.154,1.364,1.542)
    for row,(lo,hi) in enumerate(zip(beds,beds[1:])):
        cap=row==6
        field=(HONEY,BONE,BONE,BUTTER) if cap else MASON
        if row==0:field=(DAMP,WEATHER,WEATHER)
        if row==1:field=(WEATHER,WEATHER,BUTTER)
        # Southwest wall. The two sides of the opening bond back into the ledge.
        if row==1:
            run(lo,hi,-13.22,-11.806,3.429,field)
            run(lo,hi,-11.394,-10.624,3.429,field)
            drain(f)
        elif row==2:
            run(lo,hi,-13.22,-12.072,3.429,field)
            run(lo,hi,-12.072,-11.116,3.405,(BUTTER,))
            run(lo,hi,-11.116,-10.624,3.429,field)
        else:
            run(lo,hi,-13.22,-10.624,3.429,field,cap)
        if row==1:
            run(lo,hi,-7.285,-5.184,3.742,field)
            slit(-5.184,-5.028,3.79,.278)
            run(lo,hi,-5.028,-4.562,3.742,field)
        else:
            run(lo,hi,-7.285,-4.562,3.742,field,cap)
    # Collision stays independent of individual chips and mortar.
    for z0,z1,x in ((-13.22,-10.624,3.429),(-7.285,-4.562,3.742)):
        f.box(x+.344,.73,(z0+z1)*.5,.644,1.618,z1-z0,None,True)
    # The stair turns into the thickness of the wall. Return courses interlock
    # with the road face, leaving an uninterrupted opening along the centre.
    for s,left in ((-1,4.274),(1,4.335)):
        z=-8.40+1.315*s
        f.box((left+6.545)*.5,.665,z,6.545-left,1.529,.432,LIME,False)
        f.box((left+6.545)*.5,.72,z,6.545-left,1.608,.496,None,True)
        for i,(lo,hi) in enumerate(zip(beds,beds[1:])):
            if f.level==2:
                if i==0:f.box((left+6.54)*.5,.71,z,6.54-left,1.66,.49,HONEY,False)
                continue
            xs=split(left,6.54,.515 if i%2 else .74,rng,.15)
            for a,b in zip(xs,xs[1:]):
                c=rng.choice(MASON) if i else WEATHER
                ashlar(f,(a+b)*.5,(lo+hi)*.5,z,b-a-.009,hi-lo-.009,
                       .516 if i==6 else .479,c,.016,.062)
    # Flaring jamb opposite the carved waylight. Its narrower cap is used as
    # a shelf while the large fruit pannier is being taken down to the lane.
    f.box(3.945,.73,-6.911,.89,1.584,.772,None,True)
    for lo,hi,w,col in ((-.102,.263,.924,WEATHER),(.268,.511,.854,HONEY),
                        (.517,.769,.879,BUTTER),(.778,1.134,.873,BONE),
                        (1.14,1.373,.884,HONEY),(1.379,1.419,.939,PEACH),
                        (1.425,1.571,1.016,BONE)):
        ashlar(f,3.945,(lo+hi)*.5,-6.911,w,hi-lo,min(.821,w*.86),col,.018,.049)
