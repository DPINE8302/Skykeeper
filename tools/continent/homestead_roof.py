"""Orchard cottage. Timber frame, clay roof, rainwater leaders and curing loft."""
from homestead_joinery import *


def _tiles(f,width,length,rise,seed,flue=None):
    """An interlocking S profile. Each row laps over the high end of the row
    below it. Separate pierced eave mouths and rake returns close the edges."""
    pitch=rise/length
    n=round(width/.311)
    courses=ceil(length/.388)
    w=width/n
    run=length/courses
    rng=Random(seed)
    if not f.near:
        f.beam((0,.069,-.053),(0,rise+.069,length),width,.118,TILE)
        if not f.far:
            for i in range(n):
                x=-width*.5+(i+.74)*w
                f.beam((x,.116,-.052),(x,rise+.116,length),.099,.083,
                       tone(TILE,1.05+.122*cos(52*i)))
        return
    # Fabricating the real stepped mouths leaves the window reveal in shadow.
    cross=((-0.50,.045),(-.41,.014),(-.24,.009),(-.055,.019),
           (.057,.048),(.137,.098),(.247,.115),(.36,.102),(.43,.068),(.502,.045))
    for i in range(n):
        centre=-width/2+(i+.5)*w
        for j in range(courses):
            if seed=='west' and 30<=i<39 and 4<=j<10:continue
            toe=j*run-.068+rng.uniform(-.011,.009)
            heel=min(length+.014,(j+1)*run+.005)
            if flue and abs(centre-flue[0])<.315 and abs((toe+heel)*.5-flue[1])<.296:
                continue
            # Different firings laid in batches with a few replacements.
            age=.982+.092*sin(3.42*i+.39*j)+.038*cos(.31*i+1.43*j)
            c=rng.choice((TILE,TILE,TILE,ink('#c66438','tile'),ink('#bc4b28','tile')))
            if i in (2,3) and j<3:c=ink('#ab562e','tile')
            c=tone(c,age*rng.uniform(.917,1.094))
            tint=tone(c,.809)
            lean=rng.uniform(-.004,.004)
            def rim(t,upper):
                return [(centre+x*w,t*pitch+y*(.95 if upper else 1.05)
                         +(.0 if upper else .034+lean*x),t) for x,y in cross]
            t=rim(toe,False)
            h=rim(heel,True)
            u=[(x,y-.021,z+.001)for x,y,z in t]
            # Each front return has physical clay thickness; back edges are
            # hidden by the next course. Ragged verge tiles have a side return.
            for k in range(1,len(t)):
                f.face([t[k-1],h[k-1],h[k],t[k]],c,False)
                f.face([t[k-1],t[k],u[k],u[k-1]],tint,False)
                if not j:
                    f.face([u[k-1],u[k],h[k],h[k-1]],tint,False)
            for k in (0,-1):
                if (k==0 and not i) or (k==-1 and i==n-1):
                    q=[t[k],u[k],(h[k][0],h[k][1]-.049,h[k][2]),h[k]]
                    f.face(q if k==0 else q[::-1],tint,False)


def _pitch(f,width,length,base,top,label,flue=None):
    rise=top-base
    with f.mount(0,base,0):
        skylight=label=='west' and not f.far
        def board(x0,x1,z0,z1):
            u=(x0+x1)*.5
            f.beam((u,z0*rise/length-.053,z0),(u,z1*rise/length-.053,z1),x1-x0,.092,OAK)
        if skylight:
            left,right=4*width/52,13*width/52
            bottom,head=4*length/17,10*length/17
            board(-width/2+.035,left,0,length)
            board(right,width/2-.035,0,length)
            board(left,right,0,bottom)
            board(left,right,head,length)
            def baton(x,u,v,w,d,h,c):
                f.beam((x,u*rise/length+h,u),(x,v*rise/length+h,v),w,d,c)
            for i in range(5):
                x=left+i*(right-left)/4
                if not i%4:
                    baton(x,bottom-.103,head+.109,.181,.317,.071,OLD)
                    baton(x,bottom-.132,head+.121,.215,.044,.224,BRASS)
                else:
                    baton(x,bottom,head,.071,.11,.126,BRONZE)
                    baton(x,bottom,head,.048,.023,.187,GILT)
            for i in range(4):
                z=bottom+i*(head-bottom)/3
                if not i%3:
                    f.cut((left+right)*.5,z*rise/length+.061,z,right-left+.137,.319,.171,OLD)
                    f.cut((left+right)*.5,z*rise/length+.216,z,right-left+.26,.052,.216,BRASS)
                else:
                    f.cut((left+right)*.5,z*rise/length+.133,z,right-left,.109,.047,BRASS)
            f.face([(x,z*rise/length+.143,z)for x,z in
                    ((left,bottom),(left,head),(right,head),(right,bottom))],glass,False)
        else:board(-width/2+.035,width/2-.035,0,length)
        # The collision roof follows the actual slope. No individual clay edges
        # are exposed to a falling capsule or a low approach.
        if f.near:
            f.beam((0,.048,0),(0,rise+.048,length),width-.044,.124,None,True)
        if skylight and not f.near:
            f.beam(((left+right)/2,.182+rise*4/17,bottom),((left+right)/2,.182+rise*10/17,head),
                   right-left,.039,AZURE)
        _tiles(f,width,length,rise,label,flue)
        if f.far:return
        f.cut(0,-.116,.08,width-.068,.173,.173,OAK,b=.015)
        f.cut(0,-.096,-.009,width-.084,.044,.033,PINE,b=.005)
        # Cedar outriggers through the fascia support the verge past the wall.
        nr=round(width/.676)
        for k in range(nr):
            x=(-.5+(k+.5)/nr)*width
            f.beam((x,-.188,-.023),(x,rise-.188,length),.113,.197,
                   ink('#8f5027','oak',(0,rise,length)))
            if f.near:
                f.cut(x,-.184,.031,.152,.196,.169,PINE,b=.017)
                f.tack(x,-.189,-.051,.022,PEWTER)
        if f.near:
            count=round(length/.315)
            for k in range(count-1):
                y=(k+1)/count
                if skylight and bottom<length*y<head:
                    for a,b in ((-width/2+.051,left),(right,width/2-.051)):
                        f.box((a+b)/2,rise*y-.106,length*y,b-a,.017,.024,OLD,False)
                else:f.box(0,rise*y-.106,length*y,width-.101,.017,.024,OLD,False)
        for s in (-1,1):
            x=s*(width/2-.079)
            f.beam((x,-.139,-.008),(x,rise-.139,length),.142,.19,OILED)
            f.beam((x,-.029,-.015),(x,rise-.029,length),.18,.063,PINE)


def _gables(f):
    for z,yaw in ((0,0),(15,180)):
        with f.mount(1.5,0,z,yaw):
            f.prism([(-6.197,4.967),(-6.197,5.23),(0,7.469),
                     (6.197,5.23),(6.197,4.967)],0,.416,LIME)
            f.box(0,5.07,-.198,12.31,.154,.237,STONE,False)
            if not f.far:
                f.cut(0,5.14,-.292,12.437,.054,.163,LIGHTSTONE,b=.01,ch=.055)
                for s in (-1,1):
                    f.beam((0,7.191,-.259),(s*6.062,5.049,-.259),.183,.121,STONE)
                    for k in (0,1):
                        x=s*(2.267+.566*k)
                        f.cut(x,5.588,-.214,.211,.544,.051,OLD,b=.013)
                        f.cut(x,5.319,-.233,.326,.084,.157,CREAM,b=.008)
                        if f.near:
                            for h in range(5):f.cut(x,5.391+.093*h,-.226,.196,.04,.062,OILED,b=.004)
                f.cut(0,6.948,-.257,.297,.317,.197,CREAM,b=.011,ch=.092)
                f.voussoirs(0,5.99,-.25,.659,.659,.136,.204,13,CREAM)
                with f.mount(0,5.99,-.258):
                    for k in range(12):
                        a=pi+(k+.5)*pi/12
                        pts=[(cos(t)*r,sin(t)*r)for t,r in ((a-.123,.658),(a+.123,.658),(a+.123,.786),(a-.123,.786))]
                        f.prism(pts,0,.181,tone(STONE,.994+.053*sin(k)))
            f.seal(0,5.99,-.345,.681)
        with f.mount(10.5,0,z):
            f.prism([(-3.18,3.578),(-3.18,4.796),(3.17,3.722),(3.17,3.578)],0,.414,WASH)


def _truss(f):
    if f.far:return
    # The room has full height to the beams. Five transverse ties support
    # the pitched frame. Longitudinal plates are let into both ends.
    for x in (-4.468,7.449):
        f.cut(x,5.091,7.5,.347,.329,15.56,OLD)
    for x,y in ((-1.69,6.012),(4.69,6.012),(1.50,7.105)):
        f.cut(x,y,7.5,.226,.263,15.796,OAK)
    for z in (1.5,3.019,7.5,10.501,13.502):
        f.cut(1.5,4.556,z,12.04,.287,.267,OILED,b=.018)
        f.cut(1.5,5.781,z,.199,2.866,.224,OAK,b=.015)
        for s in (-1,1):
            x=1.5+s*5.84
            f.cut(x,2.304,z,.197,4.628,.252,OAK,b=.016)
            f.cut(x,.254,z,.391,.511,.403,RUBBLE,b=.019,ch=.101)
            f.cut(x,.538,z,.422,.096,.428,CREAM,b=.015,ch=.079)
            f.hit(x,2.021,z,.293,4.041,.322)
            f.beam((x,4.928,z),(1.50,7.149,z),.246,.216,OILED)
            f.beam((x,3.201,z),(x-s*1.351,4.502,z),.172,.213,PINE)
            f.beam((1.5,4.555,z),(1.5+s*3.06,6.013,z),.153,.161,PINE)
            if f.near:
                f.cut(x,4.519,z,.302,.363,.286,OLD,b=.012)
                for p in (-1,1):
                    f.rod((x,4.541,z+p*.106),(x,4.541,z+p*.198),.044,PEWTER,6)
                    f.rod((1.5,4.541,z+p*.106),(1.5,4.541,z+p*.198),.043,BRONZE,6)
    # The older human-scale bays support a partial rack for drying fruit.
    for z in (9.886,11.286,12.669,14.16):
        f.cut(-1.552,4.709,z,5.736,.107,.147,OAK)
    for j in range(16):
        f.cut(-4.16+.351*j,4.81,12.16,.319,.092,5.337,tone(PINE,.86+.082*sin(j)),b=.006)
    for z in (2.991,6.002,8.992,12.034):
        f.beam((7.499,4.511,z),(13.507,3.484,z),.18,.217,OAK)


def _chimney(f):
    # The firebox sits inside the west wall. The masonry stack is continuous
    # through the roof, with a lead apron and two hollow, flared chimney pots.
    with f.mount(-3.613,0,11.89):
        f.box(0,4.587,0,.922,5.322,1.116,STONE,False)
        f.hit(0,4.68,0,.936,5.431,1.102)
        f.cut(0,7.211,0,1.066,.213,1.261,LIGHTSTONE,b=.023,ch=.052)
        f.cut(0,7.337,0,1.133,.082,1.296,CREAM,b=.019,ch=.072)
        f.cut(0,6.888,0,.979,.22,1.134,LAPIS,b=.005)
        if not f.far:
            f.beam((-.62,5.478,0),(.639,5.921,0),1.372,.065,PEWTER)
            for k in range(4):
                f.cut(0,5.953+k*.236,0,.955,.228,1.13,
                      tone(CREAM,.899+.041*sin(k*8)),b=.012,ch=.121)
            for i in range(4):
                with f.mount(0,6.885,0,90*i):
                    f.seal(0,0,(-.566 if i%2==0 else -.491),.099,False)
        for s in (-1,1):
            n=10 if f.near else 6
            f.lathe(0,s*.291,[(7.367,.24),(7.439,.242),(7.455,.216),
                (7.692,.174),(7.704,.212),(7.776,.209),(7.779,.144),(7.639,.137)],POT,n)
            f.rod((0,7.594,s*.291),(0,7.671,s*.291),.146,CHAR,n)


def _gutter(f,a,b,h,z,drain):
    """Shallow hammered copper valley, exterior pipe and individual straps."""
    if f.far:return
    def point(x,y,theta):
        return x,y+.099*sin(theta),z+.099*cos(theta)
    for j in range(7):
        t=pi+pi*j/7;u=t+pi/7
        f.face([point(a,h,t),point(b,h+.043,t),point(b,h+.043,u),point(a,h,u)],BRONZE,False)
    for p in (0,pi):f.rod(point(a,h,pi+p),point(b,h+.043,pi+p),.013,BRASS,6)
    if f.near:
        count=round((b-a)/1.586)
        for i in range(count+1):
            x=a+(b-a)*i/count
            with f.mount(x,h+.043*i/count,z,-90):
                f.loop(0,0,0,.106,.013,PATINA,9,5,(pi,2*pi))
                f.cut(.149,-.037,0,.156,.039,.052,PEWTER,b=.004)
    wall=drain-.203*(1 if drain>0 else -1)
    path=[(drain,h-.036,z),(drain,h-.259,z),(wall,h-.523,z+.222),
          (wall,.579,z+.222),(drain,.259,z+.222),(drain*1.038,.086,z+.222)]
    f.drain(path,.055)
    for y in (.607,h-.627,h*.49):
        f.lathe(wall,z+.222,[(y-.051,.061),(y-.036,.071),(y+.036,.071),(y+.044,.062)],BRASS,10)
        f.cut(wall,y,z+.343,.068,.045,.271,PEWTER,b=.006)
    f.lathe(drain,z,[(h-.22,.058),(h-.167,.082),(h-.122,.13),(h-.08,.13)],PATINA,10)


def slopes(f):
    _gables(f)
    _truss(f)
    with f.mount(-5.071,0,7.5,90):
        _pitch(f,16.066,6.571,5.114,7.468,'west',(-4.39,1.458))
        _gutter(f,-7.88,7.937,5.067,-.073,7.899)
    with f.mount(8.071,0,7.5,-90):
        _pitch(f,16.066,6.571,5.114,7.468,'inner')
    with f.mount(14.028,0,7.5,-90):
        _pitch(f,16.067,6.584,3.674,4.809,'pantry')
        _gutter(f,-7.936,7.879,3.601,-.072,-7.917)
    f.cut(1.5,7.476,7.50,.171,.117,16.095,POT)
    if f.far:
        f.box(1.5,7.558,7.5,.378,.162,16.186,POT,False)
    else:
        for k in range(39):
            z=-.421+k*.417
            f.band(1.5,7.455,z,.161,.154,.053,.459,tone(TILE,1.115+sin(k*8.36)*.107),10 if f.near else 5)
            if f.near:f.band(1.5,7.455,z-.207,.16,.156,.072,.047,POT,10)
    _chimney(f)
