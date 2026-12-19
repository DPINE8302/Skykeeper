"""Harvest pannier and the orchard worker's grafts, in cottage-local coordinates."""
from yard_forms import *
from yard_plot import surface

SCARLET=ink('#ca3020','enamel',rough=.405)
CRAB=ink('#db431e','enamel',rough=.426)
ROSY=ink('#ac221e','enamel',rough=.372)
LEAF='#64862d'
SPRIG='#829b2f'
SALLOW=ink('#c88745','pine',scale=.74)
WILLOW=ink('#e1ae62','pine',scale=.69)


def leaf(f,p,tip,h,w,c):
    """Produce a creased, convex lamina between two tips."""
    tx,ty,tz=diff(tip,p)
    side=mul(norm((-tz,0,tx)),w)
    mid=add(mix(p,tip,.48),(0,h,0))
    ridge=add(mid,(0,w*.29,0))
    for s in (-1,1):
        rim=add(mid,mul(side,s))
        f.face([p,ridge,rim][::s],c,False)
        f.face([tip,rim,ridge][::s],c,False)


def apple(f,p,r,c,yaw,tilt=0.,bud=False):
    """Five-lobed skin, recessed stem axis, calyx and a few retained leaves."""
    u=(cos(yaw),0,sin(yaw))
    v=(-sin(yaw),0,cos(yaw))
    up=add((0,cos(tilt),0),mul(u,sin(tilt)))
    ux=add((0,-sin(tilt),0),mul(u,cos(tilt)))
    def pt(x,y,z):
        return add(p,mul(add(mul(ux,x),add(mul(up,y),mul(v,z))),r))
    if f.level:
        ellipsoid(f,p,r,.923*r,r,c,7,4)
        return
    n=18
    rows=[(.025,-.69),(.339,-.829),(.639,-.721),(.823,-.494),(.992,-.033),
          (.987,.319),(.863,.616),(.638,.795),(.381,.836),(.184,.738),(.015,.538)]
    verts=[];normals=[]
    for j,(radius,height) in enumerate(rows):
        a,b=rows[max(0,j-1)],rows[min(j+1,len(rows)-1)]
        dr,dy=b[0]-a[0],b[1]-a[1]
        row=[];nr=[]
        for i in range(n):
            t=tau*i/n
            lobe=1.+.025*cos(5*t)*abs(height)
            row.append(pt(sin(t)*radius*lobe,height+.024*cos(5*t)*height,cos(t)*radius*lobe))
            nr.append(norm(add(mul(up,-dr),mul(add(mul(ux,sin(t)),mul(v,cos(t))),dy))))
        verts.append(row);normals.append(nr)
    for j in range(len(rows)-1):
        for i in range(n):
            indices=((j,i-1),(j,i),(j+1,i),(j+1,i-1))
            tint=1+.118*cos(i*tau/n)+.052*sin(j*.67)
            f.face([verts[k][t] for k,t in indices],tone(c,tint),False,
                   normals=[normals[k][t] for k,t in indices])
    f.face(verts[0][::-1],PEG,False)
    tube(f,[pt(0,.532,0),pt(.018,.857,0),pt(.162,1.222,-.04)],.0037,PEG,5,end=.0026)
    if bud:
        leaf(f,pt(.10,1.044,0),pt(1.091,.928,-.63),.009,.016,LEAF)
        tube(f,[pt(.13,1.07,0),pt(.70,1.14,-.33)],.0013,SPRIG,4)


def basket(f):
    """Willow stakes, alternating osiers and an overbound rim, sized for carrying."""
    x,y,z=3.429,.001,-5.862
    rng=Random('Red thicket')
    def pt(r,a,h):
        return x+r*sin(a),y+h,z+r*cos(a)
    def reed(h):
        return .19+.071*h/.445
    f.box(x,.25,z,.462,.498,.472,None,True)
    if f.level==2:
        f.lathe(x,z,[(0,.183),(.452,.271)],SALLOW,8)
        ellipsoid(f,(x,.45,z),.23,.148,.23,SCARLET,8,3)
        return
    f.lathe(x,z,[(y,.002),(y,.193),(.032,.189),(.165,.201),(.436,.234),(.436,.002)],CEDAR,20)
    if not f.level:
        # Split reeds are woven alternately in front of and behind every rib.
        n=22
        for i in range(n):
            t=tau*i/n
            pts=[pt(reed(h),t+.038*h,h) for h in (.014,.161,.342,.446)]
            tube(f,pts,.0073,tone(WILLOW,rng.uniform(.806,1.04)),6)
        for j in range(22):
            h=.028+.01855*j
            c=tone(rng.choice((SALLOW,WILLOW,WILLOW)),rng.uniform(.91,1.042))
            tube(f,[pt(reed(h)+.0145*cos(i*pi*.5+j*pi),i*pi/n+.038*h,h+.0017*sin(5*i*pi/n))
                    for i in range(n*2)],.0091,c,5,True)
    else:
        f.lathe(x,z,[(.028,.192),(.431,.261)],WILLOW,12)
    for h,r in ((.012,.19),(.027,.194),(.207,.235),(.221,.236),(.411,.266),(.428,.269),(.446,.268)):
        tube(f,[pt(r,a*tau/32,h) for a in range(32)],.0106, WILLOW if h>.4 else SALLOW,
             6 if not f.level else 4,True)
    if not f.level:
        for j in range(11):
            a=(j+.10)*tau/11
            for d in (0,.028):
                tube(f,[pt(rad,a+d,h) for rad,h in ((.246,.408),(.248,.449),(.256,.457),(.276,.457),
                        (.282,.447),(.281,.405),(.277,.399),(.251,.4))],.0046,WILLOW,5,True)
        # Handles rise out of the uprights at the two ends.
        for a in (pi+.124,.124):
            for k in (-1,0,1):
                arc=[pt(.267+k*.007+.015*sin(i*pi/12),a+.276*cos(i*pi/12),.375+.169*sin(i*pi/12))
                     for i in range(13)]
                tube(f,arc,.0075,SALLOW if k else WILLOW,6)
    # The undersized windfalls near the rim support two staggered layers.
    for i in range(11):
        a=i*tau/11+.07
        apple(f,pt(.190,a,rng.uniform(.435,.45)),.053,rng.choice([SCARLET,CRAB,ROSY]),
              rng.uniform(0,tau),rng.uniform(-1.18,1.18),i in (1,4,8))
    for i in range(6):
        a=i*tau/6+.39
        apple(f,pt(.115,a,rng.uniform(.516,.538)),.061,rng.choice([SCARLET,CRAB]),
              a+.6,rng.uniform(-.61,.79),i in (2,4))
    apple(f,(x-.011,.578,z-.004),.066,SCARLET,1.87,-.82,True)
    if not f.level:
        apple(f,(x-.121,.048,z-.348),.056,ROSY,1.12,.883,True)
        apple(f,(x+.039,.057,z-.365),.064,CRAB,2.09,-.591)


def grafts(f):
    """Rootstocks hardening off outdoors, with the Heart Tree nursery's blue marker."""
    x,z=10.013,-11.703
    y=surface(x,z)
    top=y+.628
    # Low shelf under the trees. Feet are individually cut for this sloping bed.
    f.box(x,(y+top)*.5-.019,z,1.298,top-y+.042,.502,None,True)
    if f.level==2:
        f.box(x,top-.119,z,1.366,.218,.518,CEDAR,False)
        for s in (-1,1):
            f.box(x+s*.524,y+.24,z,.127,.578,.438,PEG,False)
        return
    for dx in (-.553,.553):
        for dz in (-.174,.174):
            level=surface(x+dx,z+dz)-.073
            ashlar(f,x+dx,(level+top-.044)*.5,z+dz,.082,top-.044-level,.076,CEDAR,.006,0)
        ashlar(f,x+dx,top-.094,z,.095,.092,.506,PEG,.006,0)
        ashlar(f,x+dx,y+.136,z,.097,.067,.49,LARCH,.005,0)
    for dz in (-.175,0,.175):
        ashlar(f,x,top-.024,z+dz,1.371,.048,.171,LARCH,.005,0)
    for s in (-1,1):
        ashlar(f,x,top-.102,z+s*.222,1.251,.109,.039,GLAZE,.004,0)
        ashlar(f,x,y+.17,z+s*.101,1.239,.039,.187,CEDAR,.004,0)
        if not f.level:
            for t in (-1,1):
                ellipsoid(f,(x+s*.553,top-.099,z+t*.255),.012,.012,.008,BRASS,8,4)
    for i,(dx,dz,r,h) in enumerate([(-.46,-.038,.151,.419),(-.123,.015,.139,.573),
                                    (.206,-.061,.12,.351),(.459,.053,.095,.263)]):
        a,b=x+dx,z+dz
        def pot(prof,col):
            f.lathe(a,b,[(top+r*v,r*rad) for v,rad in prof],col,8 if f.level else 16)
        body=GLAZE if i==1 else CROCK
        pot([(0,.531),(.084,.568),(.103,.568),(.169,.60),(1.107,.942),
             (1.114,1.),(1.263,1.),(1.307,.955),(1.307,.848),(1.16,.812)],body)
        pot([(1.197,.002),(1.201,.814)],SOIL)
        pot([(1.102,.942),(1.116,1.014),(1.166,1.014)],BONE if i!=1 else GILT)
        root=(a,top+1.192*r,b)
        tip=add(root,(.025*cos(3*i),h,.028*sin(i)))
        tube(f,[root,mix(root,tip,.58),tip],.012,PEG,6,end=.005)
        f.box(a,top+.655*r,b,r*1.473,r*1.31,r*1.473,None,True)
        for j in range(6 if not f.level else 3):
            t=2.399*j+i
            start=mix(root,tip,.519+j*.09)
            leaf(f,start,add(start,(.105*sin(t),.061,.105*cos(t))),.034,.036,
                 '#5e9e2f' if j%2 else '#89ac34')
        if f.level:continue
        # Soft graft wraps only where the new bud meets the stock.
        for k in range(4):
            c=mix(root,tip,.357+k*.014)
            tube(f,[(c[0]+.013*sin(t*tau/8),c[1],c[2]+.013*cos(t*tau/8)) for t in range(8)],
                 .0029,JUTE,4,True)
    if f.level:return
    # A pierced nursery tally. Two opposing gilt leaves denote matched scions.
    a,b=x-.132,z+.265
    tube(f,[(a-.027,top-.059,z+.168),(a,top+.039,b-.02),(a,top-.041,b)],.003,JUTE,5)
    ashlar(f,a,top-.103,b,.083,.133,.01,INDIGO,.002,0)
    ellipsoid(f,(a,top-.051,b+.004),.006,.006,.003,GILT,8,3)
    for s in (-1,1):
        q=(a,top-.127,b+.008)
        t=(a+s*.028,top-.082,b+.008)
        f.face([q,add(q,(0,.027,.0)),t,add(q,(s*.024,.012,0))][::-s],GILT,False)
    # Two nesting pots on the lower rack and an empty clay saucer.
    for dx,dz,r,col in ((.29,0,.152,CROCK),(.29,0,.13,BUTTER),(-.286,.026,.14,GLAZE)):
        level=y+.192+(.114 if col==BUTTER else 0.)
        f.lathe(x+dx,z+dz,[(level,.075),(level+.156,r),(level+.17,r),
                           (level+.17,r-.013),(level+.047,.067),(level+.047,.001)],col,14)
