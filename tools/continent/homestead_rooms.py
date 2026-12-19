"""Orchard cottage interiors.

A household works a nursery in the double-height room. A seedling bearing the
split nursery mark has taken in the light of the west roof. The family spaces
are smaller, under the low east roof and connected by a separate passage.
"""
from homestead_joinery import *


def _floor(f):
    if not f.near:
        f.box(1.5,-.026,3,12,.046,6,POT,False)
        f.box(1.5,-.026,10.5,12,.046,9,OAK,False)
        f.box(10.5,-.026,7.5,6,.046,15,PINE,False)
        return
    rng=Random('polished door return')
    # Fired flags at the potting bench, scrubbed pale around the door.
    for j in range(12):
        for i in range(24):
            x,z=i*.5-4.25,.25+j*.5
            c=STONE if abs(x)<1.0 else tone(POT,1.06)
            if i in (8,11)or j==11:c=ink('#bd8a5b','tile')
            if i==12 and j in (4,5):c=ink('#cf8255','tile')
            f.cut(x,-.041+rng.uniform(.0,.003),z,.492,.08,.492,
                  tone(c,rng.uniform(.934,1.063)),b=.009,ch=.045)
    for x,z,w,d,base in ((-4.5,6,12,9,OILED),(7.5,0,6,9,PINE),(7.5,9,6,6,OAK)):
        n=round(w/.271)
        for i in range(n):
            a=0
            while a<d-.0001:
                length=min(d-a,rng.uniform(1.866,3.273) if a else rng.uniform(.517,2.908))
                if d-a-length<.425:length=d-a
                u=x+(i+.5)*w/n
                f.cut(u,-.023,z+a+length/2,w/n-.005,.046,length-.004,
                      tone(base,rng.uniform(.904,1.086)),b=.004)
                if i%2==0:
                    for k in (-1,1):f.rod((u+k*.071,-.003,z+a+.043),(u+k*.071,.001,z+a+.043),.008,PEWTER,6)
                a+=length


def _chain(f,x,y,z,ceiling):
    top=y+.324
    f.rod((x,top+.091,z),(x,ceiling,z),.011,BRONZE,6)
    f.lathe(x,z,[(ceiling-.081,.042),(ceiling-.024,.112),(ceiling,.106)],BRASS)
    if f.near:
        f.loop(x,top+.066,z,.062,.012,BRASS,12,6)
        for i in range(4):
            with f.mount(x,top+.173+i*.08,z,90*(i%2)):
                f.loop(0,0,0,.033,.008,BRONZE,8,4,squash=1.41)
    f.lantern(x,top,z)


def _jar(f,x,y,z,s=1,c=CROCK,style='pot'):
    # Each vessel has a turned lip and a dark deep interior.
    forms={
        'pot':[(0,.089),(.019,.099),(.165,.133),(.169,.147),(.203,.147),(.203,.125),(.146,.116)],
        'jug':[(0,.068),(.026,.076),(.067,.102),(.133,.115),(.185,.098),(.239,.053),(.289,.049),(.302,.065),(.321,.066),(.319,.048),(.257,.038)],
        'bowl':[(0,.085),(.025,.087),(.057,.147),(.113,.183),(.132,.185),(.134,.171),(.076,.144),(.035,.074)],
        'preserve':[(0,.095),(.021,.105),(.162,.111),(.201,.103),(.219,.076),(.232,.094),(.263,.094),(.261,.057)]
    }
    with f.mount(x,y,z):
        pts=forms[style]
        def turn(p,finish):
            f.lathe(0,0,[(s*b,s*a)for b,a in p],finish,12 if f.near else 7)
        turn(pts,c)
        end,r=pts[-1]
        f.rod((0,s*(end-.01),0),(0,s*end,0),r*s,CHAR if style!='bowl' else c,12)
        if not f.near:return
        if style=='jug':
            turn([(.022,.078),(.04,.091)],LAPIS)
            turn([(.274,.052),(.293,.054)],GILT)
            f.loop(.098*s,.207*s,0,.069*s,.017*s,BRASS,12,6,(-.416*pi,.759*pi),1.295)
            for a in (-72,0,72,144,216):
                with f.mount(0,0,0,a):
                    f.prism([(-.032*s,.154*s),(0,.176*s),(.021*s,.123*s),(-.011*s,.093*s)],-.113*s,.008,LAPIS)
        elif style=='preserve':
            turn([(.218,.107),(.242,.119),(.277,.068)],IVORY)
            turn([(.243,.118),(.254,.117)],CORD)
            f.rod((0,.251*s,0),(0,.277*s,0),.068*s,IVORY,9)
        elif style=='pot':
            turn([(.122,.126),(.139,.131)],AZURE)
        else:
            turn([(.119,.187),(.131,.187)],BRASS)
            turn([(.074,.161),(.089,.173)],LAPIS)


def _bowl(f,x,y,z):
    _jar(f,x,y,z,1.19,CROCK,'bowl')
    if f.near:
        for i in range(7):
            a=i*2.39996
            r=.139 if i<5 else .057
            c=ink(('#c5321a','#d45b17','#a9b740')[i%3],'enamel')
            if i in (1,3,6):
                from yard_fruit import apple
                apple(f,(x+r*cos(a),y+(.154 if i<5 else .217),z+r*sin(a)),.067,c,a,.19,i==6)
            else:
                f.lathe(x+r*cos(a),z+r*sin(a),[(y+h+(.063 if i>4 else 0),w)for h,w in
                    ((.095,.012),(.11,.049),(.161,.068),(.192,.056),(.208,.022),(.197,.005))],c,9)


def _chest(f,x,z,w=1,d=.5,h=.551,open_lid=False):
    with f.mount(x,0,z):
        f.hit(0,h/2,0,w,h,d)
        f.cut(0,h*.51,0,w-.063,h*.906,d-.062,OAK)
        if not f.near:return
        f.cut(0,h*.493,-d*.451,w*.826,h*.595,.036,PINE)
        for s in (-1,1):
            for t in (-1,1):
                f.cut(s*(w/2-.052),h*.502,t*(d/2-.048),.097,h,.089,OLD)
                f.cut(s*(w/2-.052),.053,t*(d/2-.048),.111,.106,.109,BRONZE,b=.006)
            for y in (.121,h-.051):
                f.cut(0,y,s*d*.448,w,.074,.063,OILED,b=.009)
            f.cut(s*.364*w,h*.527,-d*.475,.056,h*.787,.046,BRONZE,b=.006)
            for y in (.118,h-.045):f.tack(s*.363*w,y,-d*.53,.013,BRASS)
        f.seal(0,h*.476,-d*.5,.098,False)
        f.cut(0,h-.015,-d*.516,.091,.125,.026,PEWTER)
        f.loop(0,h-.057,-d*.561,.047,.011,GILT,10,5)
        if open_lid:
            f.beam((0,h,d*.473),(0,h+d*.928,d*.623),w,.077,OAK)
            f.beam((0,h+.06,d*.397),(0,h+d*.807,d*.522),w-.196,.049,PINE)
            for y,c,width in ((.04,IVORY,.86),(.108,INDIGO,.764),(.172,IVORY,.712)):
                f.cut(-.033,h+y,0,w*width,.078,d*.801,c,b=.023)
        else:f.cut(0,h+.034,0,w+.012,.097,d+.014,PINE,b=.017)


def _table(f,w,d,h):
    f.hit(0,h*.5,0,w,h,d)
    for s in (-1,1):
        for t in (-1,1):
            x=s*(w*.5-.142)
            q=t*(d*.5-.114)
            f.beam((x,.003,q),(x*.96,h-.067,q*.558),.1,.112,OAK)
            if f.near:
                f.cut(x,.052,q*.942,.111,.101,.118,OLD)
                f.tack(x,.082,q-.07,.02,BRONZE)
        f.cut(s*(w*.5-.159),h-.127,0,.119,.143,d*.923,OILED)
        f.cut(s*(w*.5-.142),.218,0,.124,.098,d*.778,PINE)
        f.cut(0,h-.151,s*d*.322,w-.147,.139,.084,OAK)
    f.cut(0,.234,0,w-.153,.117,.096,OLD)
    n=max(3,round(d/.225))
    for i in range(n):
        f.cut(0,h-.047,(i+.5)*d/n-d*.5,w,.094,d/n-.004,
              tone(PINE,.958+.074*sin(17*i)),b=.009)


def _sprig(f,x,y,z,h,seed,life=True):
    """A tied bud graft. The former crown is cut off at the sloping union."""
    rng=Random(seed)
    with f.mount(x,y,z):
        f.rod((0,0,0),(.026,h*.53,.018),.023,BARK,8,True,.015)
        f.rod((.026,h*.525,.018),(-.049,h,.024),.016,BARK,7,True,.009)
        if not f.near:return
        for k in range(4):
            t=.421+k*.029
            f.rod((t*.048,h*t,.035*t),((t+.025)*.048,h*(t+.025),.035*(t+.025)),.025,CORD,8)
        for i in range(6):
            t=(i+1)/6
            ax=.024-t*.071
            y0=h*(.527+t*.427)
            a=(1.97*i+seed)
            l=.195*rng.uniform(.681,1.35)
            ex,ey,ez=ax+l*cos(a),y0+h*rng.uniform(.011,.11),.019+l*sin(a)
            f.rod((ax,y0,.019),(ex,ey,ez),.008,BARK,5,True,.003)
            if not life:continue
            for j in (-1,1):
                with f.mount(ex,ey,ez,degrees(-a)+j*31):
                    p=(.064,.014,.003);q=(.142,.029,0)
                    for s in (-1,1):
                        b=(.071,.044,.039*s)
                        f.face([(0,0,0),p,b],LEAF if s>0 else NEW_LEAF,False)
                        f.face([p,q,b],tone(LEAF,.84+.088*i),False)


def _grafting(f):
    # The last viable scion lives on this bench. Its twin pot is still tied
    # and labelled. The scored blade, wax tin and winding spool tell the rest.
    with f.mount(-1.72,0,4.861,-7):
        _table(f,1.516,.711,.90)
        f.cut(0,1.342,.313,1.352,.753,.084,OAK)
        for s in (-1,1):
            f.cut(s*.712,1.396,.296,.087,1.053,.108,PINE)
            f.cut(s*.712,1.867,.295,.098,.082,.12,BRASS,b=.005)
            f.tack(s*.717,1.862,.232,.016,GILT)
        f.cut(0,1.909,.267,1.642,.087,.223,OILED)
        f.cut(0,1.667,.229,1.43,.054,.073,PINE,b=.007)
        _jar(f,-.495,.903,-.077,1.348,POT)
        _sprig(f,-.495,1.111,-.077,.713,7)
        _jar(f,.486,.903,.061,1.031,STONE)
        _sprig(f,.486,1.063,.061,.331,4,False)
        if f.near:
            for i in range(11):
                a=i*2.39996
                u,z=.087*cos(a),.087*sin(a)
                f.lathe(-.495+u,-.077+z,[(1.089,.008),(1.101,.021),(1.112,.012)],BARK,6)
        if f.near:
            for x,y,z in ((-.462,1.365,-.092),(.506,1.302,.04)):
                f.rod((x,y,z),(x+.063,y-.071,z-.057),.004,CORD,5)
                f.cut(x+.074,y-.125,z-.059,.089,.131,.019,IVORY,b=.003)
                f.seal(x+.074,y-.137,z-.075,.034,False)
            f.seal(0,1.462,.197,.143)
            for s in (-1,1):
                f.tack(s*.342,1.644,.174,.023,GILT)
                f.loop(s*.346,1.598,.172,.042,.009,BRONZE,8,4)
                f.cut(s*.342,1.483,.164,.039,.209,.046,PINE,b=.007)
                f.prism([(s*.342-.057,1.395),(s*.342+.057,1.395),(s*.342+.039,1.278),
                         (s*.342,1.237),(s*.342-.039,1.278)],.164,.017,PEWTER)
            with f.mount(.031,.901,-.151,9):
                f.cut(0,.016,0,.526,.029,.275,OAK,b=.006)
                f.cut(-.088,.047,-.017,.137,.035,.042,NAVY,b=.007)
                f.cut(-.018,.048,-.017,.028,.039,.049,BRASS,b=.004)
                f.beam((-.018,.046,-.017),(.125,.037,.006),.033,.013,PEWTER)
                for i in range(3):
                    f.rod((-.087,.036,.059+i*.017),(.116,.038,.075+i*.022),.005,BARK,5)
            f.lathe(.294,-.206,[(.901,.061),(.925,.061),(.929,.039),(1.049,.039),
                               (1.05,.06),(1.058,.061)],OAK,10)
            for k in range(8):
                t=.925+k*.014
                f.lathe(.294,-.206,[(t,.046),(t+.007,.054),(t+.014,.046)],CORD,9)
            f.rod((.294,1.041,-.206),(.294,1.067,-.206),.052,OAK,9)
            f.rod((.117,.906,.124),(.117,.953,.124),.059,BRASS,12)
            f.rod((.117,.953,.124),(.117,.961,.124),.049,AMBER,12)
        f.cut(0,.267,0,1.169,.064,.612,OAK)
        for s in (-1,1):
            f.cut(s*.281,.446,0,.498,.295,.521,OILED)
            f.cut(s*.281,.472,-.27,.327,.184,.037,PINE)
            f.tack(s*.281,.48,-.303,.037,BRASS)
    _chain(f,-1.72,2.34,4.861,5.961)


def _hearth(f):
    with f.mount(-3.514,0,11.89,-90):
        f.hit(0,1.177,0,2.493,2.352,1.495)
        f.cut(0,.076,-.138,2.807,.153,1.646,STONE,b=.023,ch=.078)
        f.cut(0,.19,-.019,2.581,.119,1.371,RUBBLE,b=.019,ch=.124)
        f.box(0,1.004,.497,2.219,1.711,.322,CHAR,False)
        f.box(0,1.971,-.011,2.48,.477,1.29,BED,False)
        for k in range(10):
            t,u=k*pi/10,(k+1)*pi/10
            f.prism([(.913*cos(t),1.241+.482*sin(t)),(.913*cos(u),1.241+.482*sin(u)),
                     (.913*cos(u),1.862),(.913*cos(t),1.862)],-.012,1.313,CREAM)
        for s in (-1,1):
            for i in range(4):
                c=STONE if not i else tone(CREAM,.916+.076*sin(7*i+s))
                f.cut(s*1.032,.367+i*.242,-.021,.434,.238,1.308,c,b=.016,ch=.086)
            f.cut(s*1.033,1.191,-.044,.484,.127,1.39,CREAM,b=.018,ch=.065)
            f.cut(s*1.047,1.561,-.021,.412,.579,1.299,STONE,b=.013,ch=.052)
        f.voussoirs(0,1.244,-.039,.795,.397,.227,1.355,11)
        f.cut(0,1.964,-.046,2.598,.176,1.406,LIGHTSTONE,b=.023,ch=.063)
        f.cut(0,2.077,-.077,2.678,.097,1.435,STONE,b=.017,ch=.047)
        f.prism([(-1.161,2.094),(-.556,3.077),(.556,3.077),(1.161,2.094)],-.031,1.216,WASH)
        f.cut(0,3.084,.016,1.163,.132,1.241,STONE,b=.017,ch=.051)
        f.seal(0,2.493,-.669,.277)
        f.cut(0,2.211,-.656,2.188,.058,.096,LAPIS,b=.006)
        if not f.near:return
        # Refractory liner, iron pot crane and the two soot-darkened andirons.
        for j in range(6):
            f.courses(-.83,.83,.249+.199*j,.199,.286,.149,tone(POT,.54),
                      f'hearth {j}',.363,.041)
        for x in (-.41,.41):
            f.rod((x,.386,-.67),(x,.386,.135),.027,PEWTER)
            for z in (-.611,.121):
                f.rod((x,.237,z),(x,.484,z),.036,PEWTER)
                f.lathe(x,z,[(.472,.033),(.512,.055),(.556,.011)],BRONZE,7)
        for i in range(6):
            x=(-1)**i*(.191+.044*i)
            f.rod((x,.301,-.617),(-x,.374+i*.013,.143),.055+.002*i,CHAR,8)
            f.rod((x,.301,-.618),(-x,.376+i*.013,.14),.049,OLD,8)
        for i in range(11):
            x=sin(i*7.19)*.341;z=cos(i*8.9)*.221-.239
            h=.507+.075*sin(i*1.47)
            f.lathe(x,z,[(.306,.047),(.412,.078),(h,.009)],TILE,7)
            f.lathe(x,z-.024,[(.345,.044),(.414,.049),(h-.028,.001)],light,7)
        f.rod((.681,1.451,-.261),(-.256,1.451,-.261),.024,PEWTER)
        f.rod((.681,.314,-.261),(.681,1.496,-.261),.037,PEWTER)
        f.rod((0,1.401,-.261),(0,1.448,-.261),.027,BRONZE)
        f.loop(0,1.37,-.261,.068,.012,BRASS)
        f.loop(0,1.264,-.261,.062,.011,PEWTER)
        f.loop(0,.914,-.26,.309,.013,PEWTER,16,5,(0,pi))
        f.lathe(0,-.26,[(.608,.018),(.638,.193),(.734,.283),(.856,.29),(.943,.254),
                         (.965,.214),(.992,.26),(1.013,.248),(1.024,.016)],BRONZE,16)
        f.lathe(0,-.26,[(.924,.271),(.958,.241),(.959,.218)],GILT,16)
        f.lathe(0,-.26,[(1.022,.026),(1.074,.056),(1.094,.011)],BRASS,9)
        for s in (-1,1):
            f.rod((s*1.032,.489,-.682),(s*1.032,1.021,-.682),.022,LAPIS)
            for i in range(3):
                x=s*1.032
                y=.539+i*.141
                for k in (-1,1):
                    f.prism([(x,y),(x+.082*k,y+.027),(x+.134*k,y+.132),(x+.042*k,y+.107)],-.691,.018,AZURE)
        _jar(f,.871,2.128,-.566,.777,POT,'jug')
        _jar(f,-.889,2.128,-.516,.747,STONE,'pot')
        _jar(f,-.597,2.128,-.593,.631,CROCK,'jug')


def _dining(f):
    with f.mount(3.17,0,8.87,7.9):
        _table(f,2.463,1.003,.822)
        _bowl(f,-.099,.831,-.03)
        _jar(f,.567,.825,.171,1.141,CROCK,'jug')
        _jar(f,-.867,.825,-.172,.841,CROCK,'bowl')
        _jar(f,.866,.825,-.149,.441,LAPIS,'jug')
        if f.near:
            # The indigo woven strip turns the worn edge of the harvest table.
            for x,w,c in ((0,.412,INDIGO),(-.227,.044,IVORY),(.227,.044,IVORY),
                          (.167,.024,AMBER),(-.167,.024,AMBER)):
                h=.827 if c!=AMBER else .832
                f.box(x,h,0,w,.009,1.012,c,False)
                for s in (-1,1):
                    f.box(x,.657,s*(.506 if c!=AMBER else .51),w,.348,.008,c,False)
            for i in range(13):
                x=(i-6)*.037
                f.rod((x,.488,-.507),(x+.006,.425+.009*sin(i),-.511),.009,AMBER,5)
            for s in (-1,1):
                f.rod((s*.572,.851,-.303),(s*.746,.852,-.314),.012,OILED)
                f.rod((s*.745,.851,-.314),(s*.801,.851,-.322),.028,BRASS)
        for z,a in ((-.918,-1.9),(.919,3.2)):
            with f.mount(0,0,z,a):
                _table(f,1.924,.331,.464)
    f.cut(3.17,4.137,8.87,.141,.171,3.108,OAK)
    f.cut(3.17,4.295,7.5,.153,.281,.259,OAK)
    f.cut(3.17,4.295,10.501,.153,.281,.259,OAK)
    _chandelier(f)


def _hutch(f,w=1.5,produce=True):
    f.hit(0,1,0,w,1.994,.552)
    f.box(0,.987,.223,w-.061,1.92,.087,OAK,False)
    for x in (-w*.5+.057,w*.5-.057):
        for z in (-.223,.22):
            f.cut(x,.998,z,.113,1.996,.106,OILED)
    for i,y in enumerate((.153,.641,1.194,1.698,1.95)):
        f.cut(0,y,0,w,.082,.55,tone(PINE,1-.03*i))
        if not f.near:continue
        for s in (-1,1):
            f.cut(s*(w/2-.114),y,-.284,.224,.081,.023,BRONZE,b=.005)
            f.tack(s*(w/2-.082),y,-.295,.015,BRASS)
            f.tack(s*(w/2-.19),y,-.295,.013,BRASS)
    if not f.near:return
    for i in range(4):
        c=(POT,CROCK,AZURE,ink('#bd5e1a','enamel'))[i]
        _jar(f,(i-1.5)*w*.206,1.236,-.052,1.017+.121*sin(7*i),c,'preserve' if produce else 'jug')
    for i in range(3):
        _jar(f,(i-1)*w*.274,.682,-.033,1.233,
             (AZURE,CROCK,POT)[i],'jug' if i==1 else 'pot')
    if produce:
        for s in (-1,1):
            _bowl(f,s*.306,.196,-.036)
            f.cut(s*.229,1.794,-.04,.334,.114,.283,IVORY,b=.02)
    else:
        for s in (-1,1):
            f.cut(s*.286,.354,-.042,.478,.317,.371,PINE)
            f.cut(s*.286,.358,-.231,.22,.023,.039,OAK)
        for k in range(6):
            f.cut(-.433+k*.148,1.784,-.03,.117,.08,.237,INDIGO if k%2 else AMBER)


def _barrel(f,x,z,s=1):
    f.hit(x,.44*s,z,.708*s,.881*s,.709*s)
    f.lathe(x,z,[(y*s,r*s)for y,r in ((0,.321),(.31,.379),(.561,.38),(.901,.324))],OAK,14)
    for y,r in ((.059,.349),(.271,.387),(.737,.363),(.857,.343)):
        f.lathe(x,z,[(s*(y-.029),r*s),(s*(y+.031),r*s)],PEWTER,14)
    f.rod((x,.877*s,z),(x,.902*s,z),.321*s,PINE,14)
    if not f.near:return
    for j in range(14):
        a=TWOPI*j/14
        def row(y,r):
            return (x+cos(a)*r*s,y*s,z+sin(a)*r*s)
        for p,q in zip(((.014,.324),(.309,.381),(.561,.382)),((.309,.381),(.561,.382),(.9,.323))):
            f.rod(row(*p),row(*q),.006*s,OLD,4,False)


def _pantry(f):
    with f.mount(9.348,0,.579,180):_hutch(f)
    with f.mount(11.856,0,8.527):_hutch(f)
    with f.mount(10.341,0,8.532):_hutch(f,1.318,False)
    for x,z,s in ((11.42,.75,1.184),(12.459,.808,1.04),(12.294,1.743,.9),
                  (8.133,8.227,.732),(8.126,7.477,.665)):_barrel(f,x,z,s)
    with f.mount(12.79,0,4.526,90):
        _table(f,2.85,.801,.852)
        _jar(f,.72,.852,.128,1.19,POT)
        _jar(f,.203,.852,-.048,.946,CROCK,'jug')
        _bowl(f,-.579,.852,-.031)
    # A lowered pantry pendant through the ridge purlin.
    f.cut(10.47,3.879,5.89,.123,.17,6.321,OAK)
    _chain(f,10.47,2.49,5.89,3.826)


def _cushion(f,x,y,z,w,h,d,c):
    """Hand-fitted, slightly pinched linen corners around a stuffed centre."""
    if not f.near:
        f.box(x,y,z,w,h,d,c,False)
        return
    n=16
    def signed(t):return (-1 if t<0 else 1)*abs(t)**.522
    circles=[]
    for k,(a,b) in enumerate(((-.476,.652),(-.344,.892),(0,1.0),(.321,.922),(.481,.706))):
        ring=[]
        for i in range(n):
            u,v=sin(TWOPI*i/n),cos(TWOPI*i/n)
            ring.append((x+signed(u)*b*w*.5,y+h*(a+.023*cos(i*3+k)),z+signed(v)*b*d*.5))
        if circles:f.plate(ring,circles[-1],c,False,False)
        circles.append(ring)
    f.face(circles[-1],c,False)
    f.face(circles[0][::-1],c,False)


def _rug(f,x,z,w,d,yaw):
    with f.mount(x,.013,z,yaw):
        f.cut(0,0,0,w,.023,d,INDIGO,b=.005)
        if not f.near:return
        for s in (-1,1):
            for offset,t,c in ((.045,.031,AMBER),(.112,.054,IVORY),(.219,.018,AMBER)):
                f.box(s*(w/2-offset),.013,0,t,.004,d-2*offset,c,False)
                f.box(0,.013,s*(d/2-offset),w-2*offset,.004,t,c,False)
            for i in range(28):
                u=(i-13.5)*(w-.09)/28
                f.rod((u,.004,s*d*.498),(u+.011*sin(i),-.006,s*(d*.5+.076+.021*cos(i))),
                      .009,IVORY,4,False)
        for i in (-1,1):
            for j in (-1,1):
                for a,c,y in ((.217,AMBER,.017),(.154,INDIGO,.021),(.083,IVORY,.024)):
                    f.box(i*(w/2-.221),y,j*(d/2-.221),a,.005,a,c,False,45)


def _bedroom(f):
    _rug(f,10.77,12.36,3.719,3.932,1.3)
    with f.mount(10.771,.014,13.34):
        f.hit(0,.362,0,1.518,.721,2.237)
        f.cut(0,.321,0,1.538,.247,2.173,OAK,b=.026)
        f.cut(0,.506,0,1.429,.201,2.035,IVORY,b=.055)
        f.cut(0,.646,.056,1.516,.104,2.067,IVORY,b=.026)
        f.cut(0,.716,1.063,1.499,1.035,.116,OILED,b=.017)
        f.cut(0,.425,-1.077,1.441,.453,.121,PINE,b=.017)
        for s in (-1,1):
            for q in (-1,1):
                h=1.168 if q==1 else .727
                x=s*.752;z=q*1.066
                f.cut(x,h*.5,z,.147,h,.146,OAK,b=.015)
                f.cut(x,.066,z,.179,.122,.179,PINE,b=.016)
                f.cut(x,h-.021,z,.172,.071,.179,OILED,b=.005)
                f.lathe(x,z,[(h,.051),(h+.069,.061),(h+.13,.099),(h+.181,.076),(h+.22,.023)],BRASS,9)
            _cushion(f,s*.384,.767,.711,.716,.213,.566,IVORY)
            _cushion(f,s*.348,.795,.413,.403,.213,.325,INDIGO)
        f.band(0,1.151,1.037,.608,.369,.126,.129,PINE,16)
        f.band(0,1.151,.965,.607,.371,.031,.033,BRASS,16)
        for i in range(12):
            u=pi*i/12;v=u+pi/12
            f.prism([(.69*cos(u),1.113),(.69*cos(v),1.113),
                     (.69*cos(v),1.162+.421*sin(v)),(.69*cos(u),1.162+.421*sin(u))],
                    1.063,.102,OAK)
        f.seal(0,1.246,.962,.206,False)
        f.seal(0,.462,-1.163,.146,False)
        # The blue blanket sits across the foot and folds down both sides.
        for z,d,c,y in ((-.512,.616,INDIGO,.718),(-.231,.037,AMBER,.731),
                         (-.304,.047,IVORY,.73),(-.765,.042,AMBER,.729)):
            f.cut(0,y,z,1.602,.022,d,c,b=.004)
            for s in (-1,1):
                f.box(s*(.791 if c==INDIGO else .806),.543,z,.022,.367,d,c,False)
        if f.near:
            for s in (-1,1):
                for k in range(9):
                    z=-.781+k*.067
                    f.rod((s*.79,.364,z),(s*.804,.291+.012*cos(k*4),z),.011,AMBER,5)
                for i in range(3):
                    u=s*(.243+.119*i)
                    f.prism([(u,.356),(u+.027*s,.46),(u+.132*s,.524),(u+.101*s,.438)],-1.142,.014,GILT)
    with f.mount(11.15,0,11.512,-7):
        _chest(f,0,0,1.016,.543,.542,True)
    for x in (9.482,12.056):
        with f.mount(x,0,14.094):
            _table(f,.726,.581,.659)
            if x>10:_jar(f,.029,.66,.009,.852,CROCK,'jug')
            else:
                for i in range(3):
                    f.cut(.036,.692+.065*i,-.024,.311,.067,.214,
                          (INDIGO,AMBER,OAK)[i],yaw=sin(i*9)*16,b=.007)
    for x in (12.056,9.482):
        f.cut(x,2.207,14.741,.271,.554,.218,OILED,b=.019)
    f.lamp_hook(12.056,2.337,14.627)
    f.lamp_hook(9.482,2.337,14.627)
    # Paired simple curtains folded into the carved tiebacks leave the glass visible.
    if f.near:
        with f.mount(13.182,0,13.5,90):
            f.rod((-1.272,3.111,-.091),(1.272,3.111,-.091),.031,BRONZE)
            for s in (-1,1):
                f.rod((s*.877,3.111,.167),(s*.877,3.111,-.11),.029,BRONZE)
                f.rod((s*1.186,3.111,-.092),(s*1.299,3.111,-.092),.073,GILT,9,True,.031)
                prior=None
                for i,(h,u,w,d) in enumerate(((.271,.922,.48,.118),(.56,.952,.43,.101),
                                              (1.154,.886,.191,.052),(1.674,.831,.336,.112),
                                              (2.32,.721,.589,.161),(3.106,.646,.783,.088))):
                    edge=[(s*(u+w*(k/12-.5)),h+.021*sin(k*.627+i),-.154-d*cos(k*pi*.49+i*.31))
                          for k in range(13)]
                    if prior:
                        for k in range(12):f.face([prior[k],prior[k+1],edge[k+1],edge[k]],IVORY,False)
                    prior=edge
                f.cut(s*.894,1.144,-.169,.264,.091,.161,AMBER,b=.011)
    with f.mount(8.104,0,11.616,-90):
        _cabinet(f,1.882)
        _herbs(f,0,1.971,.302)


def _tapestry(f,x,y,z):
    """Hanging banner over the seed ledger, with two full ears and a split sun."""
    with f.mount(x,y,z):
        f.rod((-1.031,.047,.031),(1.031,.047,.031),.033,BRONZE)
        for s in (-1,1):
            f.rod((s*.816,.049,.161),(s*.816,.047,.026),.037,BRASS)
            f.rod((s*.936,.047,.031),(s*1.068,.047,.031),.063,GILT,9,True,.031)
            f.prism([(0,.081),(s*.786,.081),(s*.786,-2.137),(0,-1.687)],.0,.042,INDIGO)
            f.cut(s*.744,-.998,-.029,.033,2.105,.024,AMBER,b=.003)
            f.beam((0,-1.667,-.026),(s*.754,-2.106,-.026),.031,.062,AMBER)
        f.seal(0,-.781,-.04,.468)
        if f.near:
            for s in (-1,1):
                for k in range(7):
                    a=-1.37+.281*k
                    u=s*.637*cos(a);v=-.761+.694*sin(a)
                    f.prism([(u,v),(u-.038*s,v+.061),(u+.054*s,v+.123),(u+.037*s,v+.042)],-.047,.016,AMBER)


def _stores(f):
    f.cut(-.45,2.45,14.73,.228,.583,.206,STONE)
    f.lamp_hook(-.45,2.595,14.627)
    with f.mount(-2.396,0,14.418):_hutch(f,1.932)
    with f.mount(1.974,0,14.34):
        _cabinet(f,2.812)
        _herbs(f,0,2.154,.314)
    with f.mount(4.986,0,14.29):
        _table(f,2.44,.82,.877)
        _jar(f,-.842,.877,0,1.442,CROCK,'jug')
        _bowl(f,.619,.877,-.053)
        _tapestry(f,0,3.286,.331)
    with f.mount(6.902,0,7.571,90):
        _hutch(f,1.796,False)
        with f.mount(-2.13,0,-.166):_chest(f,0,0)
    with f.mount(6.76,0,1.396,90):
        _table(f,1.819,.745,.825)
        _jar(f,.379,.827,.042,.92,POT)
        _jar(f,-.083,.827,.056,1.14,CROCK,'jug')
    with f.mount(-3.86,0,5.23,-90):
        _cabinet(f,2.1)
        _herbs(f,0,1.967,.313)
    _barrel(f,-3.647,6.833,1.097)
    _barrel(f,-3.544,7.833,.798)
    with f.mount(-3.536,0,2.05,-90):
        _chest(f,0,0,1.473,.626,.636)
    # A standing ladder to the slatted drying rack, independent of the truss.
    with f.mount(-2.181,0,9.416):
        for s in (-1,1):
            f.beam((s*.29,.009,-.967),(s*.29,5.141,.328),.077,.088,OILED)
        for i in range(16):
            y=.277+i*.304
            f.rod((-.336,y,-.967+y*.252),(.336,y,-.967+y*.252),.028,PINE,8)
        f.hit(0,2.386,-.336,.58,4.772,1.221)
    for z in (9.611,12.011,14.481):
        f.cut(1.061,5.296,z,.096,.929,.109,OAK)
    f.cut(1.061,5.756,12.084,.103,.092,4.997,PINE)
    f.cut(1.061,5.206,12.084,.066,.071,4.997,OAK)


def _cabinet(f,w):
    """The sink and cobalt doors of the older orchard's wash dresser."""
    f.hit(0,.479,0,w,.958,.733)
    f.cut(0,.461,0,w,.826,.676,OAK,b=.016)
    f.cut(0,.099,0,w+.068,.126,.717,OLD,b=.014)
    f.cut(0,.889,0,w+.103,.108,.759,PINE,b=.011)
    f.cut(0,.846,-.373,w+.039,.022,.024,BRASS,b=.004)
    for i in range(4):
        x=w*(i-1.5)*.25
        for y,h in ((.404,.504),(.746,.149)):
            f.cut(x,y,-.352,w*.25-.019,h,.049,BLUE,b=.007)
            if not f.near:continue
            for s in (-1,1):
                f.cut(x,y+s*(h/2-.021),-.377,w*.25-.064,.014,.013,BRASS,b=.002)
                f.cut(x+s*(w*.125-.033),y,-.377,.012,h-.036,.014,BRASS,b=.002)
            if y>.6:
                for s in (-1,1):
                    f.rod((x+s*.087,y,-.372),(x+s*.087,y,-.422),.014,GILT)
                f.rod((x-.094,y,-.423),(x+.094,y,-.423),.016,BRASS)
            else:f.tack(x+(-1)**i*(w*.125-.073),y+.166,-.399,.031,GILT)
    # Hollow ceramic wash basin and a cast brass swan neck.
    with f.mount(w*.23,.952,0):
        f.cut(0,.036,0,.837,.096,.596,CROCK,b=.023)
        for s in (-1,1):
            f.cut(0,.121,s*.281,.837,.151,.071,CROCK,b=.016)
            f.cut(s*.391,.121,0,.059,.151,.567,CROCK,b=.013)
        f.cut(0,.086,0,.708,.014,.467,ink('#739093','wet'))
        if f.near:
            with f.mount(0,.197,.233,90):
                f.rod((0,-.178,0),(0,.214,0),.026,BRASS)
                f.loop(.091,.213,0,.092,.023,BRASS,10,7,(0,pi))
                f.rod((.183,.204,0),(.183,.149,0),.023,GILT)
                for s in (-1,1):
                    f.lathe(0,s*.141,[(-.021,.043),(.05,.019),(.072,.025)],BRASS,9)
                    f.rod((0,.063,s*.141),(0,.063,s*.224),.013,BRASS)
                    f.rod((0,.063,s*.22),(0,.063,s*.244),.021,LAPIS)
    _jar(f,-w*.28,.946,.089,1.123,CROCK,'jug')
    _jar(f,-w*.136,.946,-.104,.756,AZURE,'bowl')


def _herbs(f,x,y,z):
    with f.mount(x,y,z):
        f.cut(0,.022,0,1.993,.076,.311,OAK)
        f.cut(0,.035,-.152,1.995,.018,.018,BRASS,b=.002)
        for s in (-1,1):
            f.cut(s*.719,-.122,.105,.081,.301,.077,OLD)
            f.beam((s*.719,-.245,.086),(s*.719,-.028,-.113),.059,.062,OAK)
        if not f.near:return
        for i in range(4):
            u=(i-1.5)*.388
            f.loop(u,-.019,-.169,.053,.011,BRONZE,9,4)
            f.rod((u,-.039,-.174),(u,-.203,-.174),.018,CORD,5)
            for k in range(7):
                a=2.4*k
                p=(u,-.149,-.174)
                q=(u+.126*cos(a),-.451+.067*sin(k*i+.4),-.174+.093*sin(a))
                f.rod(p,q,.006,LEAF,4,False)
                for h in (0,.31,.57):
                    x0,y0,z0=[v+(w-v)*h for v,w in zip(p,q)]
                    f.face([(x0,y0,z0),(x0+.067*cos(a),y0-.026,z0+.051*sin(a)),
                            (x0+.129*cos(a),y0-.099,z0+.057*sin(a)),
                            (x0+.069*cos(a),y0-.079,z0+.034*sin(a))],
                           LEAF if k%2 else NEW_LEAF,False)
                if i%2==0:
                    u0,qy,v0=q
                    f.lathe(u0,v0,[(qy-.061,.007),(qy-.021,.019),(qy,.017),(qy+.032,.012)],
                            ink('#a671cb','moss'),5)
        _jar(f,-.679,.061,-.009,.691,CROCK,'jug')
        _jar(f,-.354,.061,.01,.811,POT)
        for i in range(4):
            u=.389+i*.109;h=.187+.077*sin(i*1.7)
            f.cut(u,.062+h*.5,0,.101,h,.176,(NAVY,OAK,LAPIS,PINE)[i],b=.005)
            f.tack(u,.061+h*.69,-.089,.014,BRASS)


def _chandelier(f):
    """The Wheel of the Seasons over the family supper table."""
    with f.mount(3.17,2.477,8.87):
        # A longitudinal stretcher bridges the two nearest transverse ties.
        f.cut(0,2.063,.129,.194,.227,3.156,OILED,b=.015)
        f.rod((0,.327,0),(0,1.978,0),.018,BRONZE,9)
        f.lathe(0,0,[(1.862,.044),(1.91,.053),(1.921,.096),(1.952,.103)],BRASS,12)
        f.lathe(0,0,[(-.18,.01),(-.13,.063),(-.054,.034),(.026,.101),
                     (.127,.096),(.323,.036),(.531,.052),(.637,.14),
                     (.736,.063),(.821,.067),(.839,.029)],BRASS,12)
        f.lathe(0,0,[(.593,.124),(.652,.134),(.668,.132)],LAPIS,12)
        f.lathe(0,0,[(-.058,.597),(-.042,.636),(.046,.636),(.071,.617),
                     (.069,.573),(-.041,.573),(-.061,.599)],BRASS,32)
        if f.near:
            f.lathe(0,0,[(-.032,.637),(-.017,.646),(.023,.648),(.041,.631)],PINE,32)
            f.lathe(0,0,[(.011,.296),(.066,.308),(.077,.287),(.028,.279)],GILT,24)
        for i in range(8):
            a=i*pi/4;u=.598*sin(a);v=.598*cos(a)
            f.rod((0,.034,0),(u,.013,v),.017,BRASS,7)
            if not i%2:
                f.rod((0,.662,0),(u,.041,v),.012,BRONZE,7)
            f.lathe(u,v,[(.054,.026),(.072,.073),(.095,.071),(.107,.043)],BRONZE,8)
            f.rod((u,.1,v),(u,.221+.037*cos(i*2),v),.032,IVORY,9)
            f.lathe(u,v,[(.219+.037*cos(i*2),.009),(.264+.037*cos(i*2),.025),(.334+.037*cos(i*2),.004)],light,7)


def _joinery(f):
    # The wall battens and stone dados are lined up to the survey bays.
    for x,z,angle,w,h,at in ((1.5,14.811,0,11.674,4.548,(-4.687,-2.14,.42,2.395,4.661)),
                             (10.46,14.811,0,5.581,3.619,(-2.126,-.615,.961,2.196)),
                             (13.311,7.49,90,14.491,3.449,(-4.518,-1.504,1.504,4.518)),
                             (-4.314,7.49,-90,14.643,4.411,(-5.847,-3.193,-1.503,1.66,4.411)),
                             (7.367,10.03,90,9.288,4.396,(-3.271,1.266,2.773))):
        with f.mount(x,0,z,angle):
            f.cut(0,.691,-.047,w,.092,.089,OAK,b=.01)
            f.cut(0,h-.092,-.056,w,.157,.116,OAK,b=.013)
            f.cut(0,.09,-.037,w,.178,.093,STONE,b=.011,ch=.044)
            for u in at:
                f.cut(u,(.732+h)*.5,-.049,.112,h-.731,.087,OILED,b=.011)
                f.cut(u,h-.247,-.052,.156,.121,.112,PINE,b=.009)
                f.tack(u,h-.259,-.119,.024,BRASS)
    if f.near:
        # Little gilt, four-point stars at the centres of the leaded panes.
        for x,z,yaw in ((-3,.156,180),(3,.156,180),(9,.156,180)) + tuple((13.346,1.5+i*3,90)for i in range(5)):
            with f.mount(x,2.266,z,yaw):
                for s in (-1,1):
                    f.prism([(0,.046),(s*.099,0),(0,-.046)],0,.026,GILT)
                    f.prism([(.041,0),(0,.112*s),(-.041,0)],0,.026,GILT)
                f.tack(0,0,-.016,.024,BRASS)


def furnish(f):
    if f.far:return
    _floor(f)
    _grafting(f)
    _hearth(f)
    _dining(f)
    _pantry(f)
    _bedroom(f)
    _stores(f)
    _joinery(f)
