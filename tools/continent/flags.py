"""Granular construction of the Orchard cottage's access road.

The transverse coordinate x is positive towards the raised garden. Chainage
s increases from the cottage threshold, downhill to the orchard soakaway.
All measurements are in metres.
"""
from craft import *
from math import exp, copysign
from bisect import bisect_right

def grade(knots,s):
    for (a,p),(b,q) in zip(knots,knots[1:]):
        if s<=b:return p+(q-p)*max(0,(s-a)/(b-a))
    return knots[-1][1]

def smooth(a,b,t):
    t=min(1,max(0,(t-a)/(b-a)))
    return t*t*(3-2*t)

def crown(x,s):
    # The two compressed wheel tracks continue out past the end of paving.
    wear=.012*exp(-((abs(x)-.765)/.24)**2)
    edge=.054*min(1,abs(x/1.87))**1.49
    h=grade([(0,.061),(2.24,.066),(4,.115),(6,.148),(8.4,.155),
             (12,.146),(16,.138),(19,.121),(22,.091)],s)
    return h-(edge+wear)*smooth(1.8,5.2,s)+.0026*sin(1.83*s+x*.86)

def runnel(s):
    return grade([(3,.043),(5,.052),(8,.043),(11.6,.034),(15,.018),(16.8,.012)],s)

def home_width(s):
    return 1.88+.038*sin(.66*s)*smooth(4,9,s)+.069*smooth(14.2,17.8,s)

def earth_tint(rng):
    return rng.choice(['#6b553f','#876746','#796146','#7f684a','#7c5a3b'])

@lru_cache(None)
def heightmap(id):
    # Same source used in Grain.hlsl. Residual relief becomes real height
    # variation at the surface sample points and is never a fake bevel.
    return np.fromfile(CACHE/'scans'/(id+'.height'),dtype='u1').reshape(2048,2048)

def perturb_y(uv,id,strength):
    i,j=(int(2048*v)%2048 for v in uv)
    return (heightmap(id)[j,i]/255-.5)*strength

def split_edge(a,b,f):
    return a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f

def loose(x,s):
    # Shared offsets at the seams keep courses tight even along wavy edges.
    return x+.026*sin(s*.93+x*1.32)+.013*sin(6.4*s-x),s+.032*sin(x*1.6+s*.83)+.018*sin(3.68*x-s*2.61)

def angling(poly,rng,gap):
    p=[]
    for j,b in enumerate(poly):
        a=poly[j-1];d=poly[(j+1)%len(poly)]
        add=.007+rng.random()**1.38*.044
        if rng.random()<.16:add+=rng.random()*.091
        t1=min(.27,add/max(.03,hypot(b[0]-a[0],b[1]-a[1])))
        t2=min(.27,(.008+add*rng.uniform(.56,1.25))/max(.03,hypot(b[0]-d[0],b[1]-d[1])))
        p.extend([split_edge(b,a,t1),split_edge(b,d,t2)])
    return inset(p,gap)

def inset(poly,d):
    u=sum(p[0] for p in poly)/len(poly);v=sum(p[1] for p in poly)/len(poly)
    w=max(.02,max(abs(p[0]-u) for p in poly))
    t=max(.02,max(abs(p[1]-v) for p in poly))
    return [(a+(u-a)*d/w,b+(v-b)*d/t)for a,b in poly]

def seam(poly,rng):
    a,b,c,d=poly
    p=rng.uniform(.23,.68)
    return (split_edge(a,b,p),split_edge(d,c,min(.8,max(.18,p+rng.uniform(-.35,.35)))))

def flag(f,poly,datum,c,rng,level,broken=False,thickness=.122,bevel=.016,coarse=False):
    """A hand split flag. Two arrises turn into the bearing plane. UVs run
    across the full face and into the radius, never along a screen axis.
    """
    if broken and len(poly)==4:
        a,b,c1,d=poly;u,v=seam(poly,rng)
        flag(f,[a,u,v,d],datum,c,rng,level,False,thickness,bevel)
        flag(f,[u,b,c1,v],datum,tone(c,.958),rng,level,False,thickness,bevel)
        return
    gap=rng.uniform(.005,.011)
    outline=angling(poly,rng,gap)
    x=sum(a for a,b in outline)/len(outline);s=sum(b for a,b in outline)/len(outline)
    slope=rng.uniform(-.015,.015);rock=rng.uniform(-.014,.014)
    lift=rng.uniform(-.004,.005)
    theta=rng.uniform(-pi,pi)
    co,si=cos(theta)/c.repeat,sin(theta)/c.repeat
    offset=rng.random(),rng.random()
    def uv(a,b):
        return (co*(a-x)-si*(b-s)+offset[0],si*(a-x)+co*(b-s)+offset[1])
    def pos_y(a,b):
        return datum(a,b)+lift+(a-x)*slope+(b-s)*rock
    def ring(groove,h,nick=0):
        path=inset(outline,groove)
        values=[]
        for i,(a,b)in enumerate(path):
            u,v=uv(a,b)
            hei=pos_y(a,b)+h
            if i//2==scar and not level:hei-=nick
            if h>=-.006:hei+=perturb_y((u,v),id,.016 if coarse else .011)
            values.append((a,hei,-b))
        return values
    id={'wet':'Rock024','rubble':'Rock049','rock':'Rock018'}.get(c.material,'Rock042L')
    scar=rng.randint(-10,3);b=bevel*rng.uniform(.66,1.27);loss=rng.uniform(.004,.022)
    if level>0:
        bottom=ring(0,-thickness);top=ring(.007,0)
        f.plate(top,bottom,c,False)
        return
    bottom=ring(0,-thickness)
    base=ring(0,-1.31*b,loss)
    edge=ring(b*.31,-.39*b,loss*.78)
    top=ring(b,0,loss*.26)
    f.face(bottom[::-1],tone(c,.79),False)
    f.plate(base,bottom,tone(c,.84),False,False)
    edgecol=tone(c,1.035)
    for hi,lo in ((edge,base),(top,edge)):
        for i in range(len(hi)):
            q=(lo[i-1],lo[i],hi[i],hi[i-1])
            f.face(q,edgecol,False)
    # A crown irregularity of millimetres, with slopes consistent across
    # chip boundaries. Contact points retain the same physical datum.
    centre=(x,pos_y(x,s)+perturb_y(uv(x,s),id,.014)+.002,-s)
    for i,bp in enumerate(top):
        ap=top[i-1]
        if i%2==0 and not coarse:
            q=[centre,ap,bp]
            f.face(q,c,False,[uv(a,-d)for a,y,d in q])
        else:
            # Separate sample at the middle of each longer arris, carried
            # inward to protect the seam from T-junctions.
            a=x+(ap[0]+bp[0]-2*x)*.31
            v=s+(-ap[2]-bp[2]-2*s)*.31
            m=(a,pos_y(a,v)+perturb_y(uv(a,v),id,.017)+.001,-v)
            for q in [(centre,ap,m),(ap,bp,m),(m,bp,centre)]:
                f.face(q,c,False,[uv(u,-w)for u,y,w in q])

def course_edges(a,b,rng,step):
    # No slivers at the kerb. The largest leftover joint is taken up across
    # the last three units, as with a measured course on site.
    q=[a]
    while b-q[-1]>1.47*step:
        q.append(q[-1]+rng.uniform(.69,1.25)*step)
    if b-q[-1]<.44*step and len(q)>1:q[-1]=(q[-1]+b-.66*step)/2
    q.append(b)
    return q

def stone_colour(rng,x,s):
    new=(s>6.4 and s<7.56 and x<-.42) or (s>14.64 and s<15.8 and x>1)
    palette=['#dad1b8','#c5bba5','#d5c8b1'] if new else [
        '#bfac92','#b6a086','#c7ae86','#d3be97','#d9c191','#c6af92','#c4a581',
        '#e0c9a0','#bf9976','#d1b48b','#b9a085','#cfb89f','#d8c09f','#bfaa90']
    worn=exp(-((abs(x)-.766)/.293)**2)
    code=rng.choice(palette)
    return ink(code,'ashlar',rough=.678-.267*worn+.073*new)

def layer(f,x0,x1,s0,s1,top,step=.33,bed=.033,c=None,hit=True):
    # Compact base and unobstructed, cambered collision sheet.
    x=np.linspace(x0,x1,1+ceil((x1-x0)/step));s=np.linspace(s0,s1,1+ceil((s1-s0)/step))
    for i,a in enumerate(x[1:]):
        for j,b in enumerate(s[1:]):
            poly=[(x[i],s[j]),(a,s[j]),(a,b),(x[i],b)]
            if c is not None:f.face([(u,top(u,v)-bed,-v)for u,v in poly],c,False)
            if hit:f.face([(u,top(u,v)-.002,-v)for u,v in poly],None,True)

def fieldstones(f,level):
    rng=random.Random('Orchard lane, last repaving west of the drain')
    lining=ink('#795f45','mortar')
    if level==2:
        layer(f,-1.93,1.93,2.18,20,crown,1.22,0,ink('#bea37d','ashlar'),False)
        return
    layer(f,-1.92,1.92,2.16,19.69,crown,.3,.031,lining,not level)
    edges=course_edges(2.185,20.36,rng,.425)
    for j,(a,b)in enumerate(zip(edges,edges[1:])):
        step=rng.choice([.553,.624,.693,.728,.811])
        xs=course_edges(-1,1,rng,step/1.88)
        for i,(l,r)in enumerate(zip(xs,xs[1:])):
            def q(x,s):
                width=home_width(s)
                u,v=loose(x*width,s)
                return (x*width if abs(x)>.99 else u, s if s==edges[0] else v)
            pts=[q(l,a),q(r,a),q(r,b),q(l,b)]
            x=(l+r)*.938;s=(a+b)*.5
            # Discontinuation at the field entrance is a broken, stepped
            # dismantling line. The soil rises between the last stones.
            if s>18.3+.74*sin(x*2.63)+rng.uniform(.08,1.5):continue
            c=stone_colour(rng,x,s)
            flag(f,pts,crown,c,rng,level,(j,i) in [(2,2),(7,3),(14,1),(29,3),(31,5),(40,3)])
    # Continue the old dressed course up to the arcade lip.
    def porch(x,s):return .053+.003*sin(x*2)-.004*cos(s*3)
    for left,right,sa,sb in ((-4.74,-1.87,.05,2.9),(1.88,7.96,2.245,2.985),(7.96,14.23,.05,1.08)):
        if left<-2:right=-1.838
        layer(f,left,right,sa,sb,porch,.47,.023,lining,not level)
        courses=course_edges(sa,sb,rng,.415)
        for a,b in zip(courses,courses[1:]):
            xs=course_edges(left,right,rng,.61)
            for l,r in zip(xs,xs[1:]):

                flag(f,[(l,a),(r,a),(r,b),(l,b)],porch,stone_colour(rng,l,a),rng,level)

def drainage(f,level):
    """Stone channels. An old bronze grate is set into the sill just before
    the garden lane becomes a track. At the stair, three flags span the flow.
    """
    rng=random.Random('north return | the pear cellar has the wet steps')
    iron=ink('#594a39','iron',rough=.492)
    verdigris=ink('#6d8072','brass',rough=.68)
    steel=ink('#99815c','iron',rough=.36)
    lip=ink('#aa9572','ashlar')
    silt=ink('#54412c','loam',rough=.61)
    stone=ink('#988569','wet')
    for side in (-1,1):
        # Each dished block is carved with a trapezoidal waterway and
        # bedded in gritty lime. The opening is continuous through each run.
        def edge(s):return home_width(s)
        def section(s,x):
            a=abs(x)-edge(s)
            h=runnel(s)
            return grade([(-.02,crown(edge(s),s)-.009),
                (.061,crown(edge(s),s)-.017),(.132,h+.009),(.18,h),
                (.31,h+.002),(.42,h+.068),(.478,h+.068)],a)
        start=3.04 if side>0 else 3.10
        edges=course_edges(start,16.85,rng,.72)
        for index,(a,b)in enumerate(zip(edges,edges[1:])):
            c=tone(stone,rng.uniform(.91,1.08))
            if level==2:
                f.box(side*(edge(a)+.236),.012,-(a+b)*.5,.46,.098,b-a,c,False)
                continue
            heights=[]
            for station in (a+.006,b-.006):
                row=[]
                for d in (-.012,.061,.095,.132,.18,.31,.385,.42,.477):
                    x=side*(edge(station)+d)
                    row.append((x,section(station,x),-station))
                heights.append(row)
            u,v=heights
            for j in range(1,len(u)):
                q=[u[j-1],u[j],v[j],v[j-1]][::side]
                bed=1 if j in [4,5] else 0
                f.face(q,tone(c,.76)if bed else c,False)
                for row in (u,v):
                    e,g=row[j-1],row[j]
                    f.face([e,g,(g[0],-.04,g[2]),(e[0],-.04,e[2])],tone(c,.77),False)
            for i in (0,-1):
                e,g=u[i],v[i]
                f.face([e,g,(g[0],-.04,g[2]),(e[0],-.04,e[2])],tone(c,.85),False)
            # A small fall down the centre, disappearing under the stone bridge.
            if (side>0 and a>=11) or (side<0 and b<8.5):
                q=[]
                for s1,direction in [(a,-1),(a,1),(b,1),(b,-1)]:
                    width=.071+.016*sin(s1*6.54)
                    q.append((side*(edge(s1)+.223+direction*width),runnel(s1)+.006,-s1))
                f.face(q[::side],ink('#879891','wet',rough=.155),False)
        if level==2:continue
        # A continuous, forgiving collision envelope across the shallow cut.
        def shoulder(x,s):
            return grade([(1.76,crown(1.76,s)-.003),(2.10,runnel(s)+.037),
                (2.43,.102),(2.57,.108)],abs(x))
        if not level:
            l,r=sorted((side*1.78,side*2.61))
            layer(f,l,r,start,16.81,shoulder,.17,.011,None,True)
        # Kerbs and dished crossing stones. Cut a gap for the scupper.
        stops=[(3.03,7.0),(9.8,11.31),(11.89,16.78)] if side==1 else [(3.04,6.2),(7.64,12.67),(12.66,16.78)]
        for low,hi in stops:
            courses=course_edges(low,hi,rng,.67)
            for a,b in zip(courses,courses[1:]):
                s=(a+b)*.5
                x=side*(edge(s)+.581)
                h=grade([(3,.084),(4.18,.143),(9.4,.137),(13.5,.122),(16.83,.081)],s)+rng.uniform(-.005,.009)
                stone_color=tone(lip,rng.uniform(.85,1.14))
                f.block(x,h-.105,-s,.234,.21,b-a-.009,stone_color,False,yaw=side*.84*cos(s*.66),bevel=.019,chip=.099)
        # The stair approach on the north side and the short landing
        # leading out through the orchard gate on the opposite side.
        lo,hi,outer=(7,9.8,3.13)if side==1 else(6.2,7.64,3.48)
        def stair(x,s):return .095+.006*(outer-abs(x))
        l,r=sorted((side*1.898,side*outer))
        layer(f,l,r,lo,hi,stair,.29,.067,None,not level)
        courses=course_edges(lo,hi,rng,.45)
        for sa,sb in zip(courses,courses[1:]):
            p=sorted((l,r,2.53*side))
            for u,v in zip(p,p[1:]):
                flag(f,[(u,sa),(v,sa),(v,sb),(u,sb)],stair,
                     tone(lip,rng.uniform(.948,1.187)),rng,level,thickness=.055,bevel=.011)
        # Edge stones return into the bed of the raised plot.
        if side==1:
            for p,q in [(3.02,7.0),(9.8,11.33),(11.89,14.67)]:
                steps=course_edges(p,q,rng,.436)
                def return_y(x,s):return .078+.009*sin(s*1.82)-.011*(x-2.7)
                layer(f,2.59,3.11,p,q,return_y,.34,.031,silt,not level)
                for a,b in zip(steps,steps[1:]):
                    flag(f,[(2.59,a),(3.12,a),(3.12,b),(2.59,b)],return_y,tone(lip,rng.uniform(.78,1.05)),rng,level)
            for k in (-1,1):
                for j in range(2):
                    f.block(2.541+.38*j,.044,-11.60+k*.223,.366,.193,.108,tone(lip,.84),False,bevel=.012)
            # Sloping stone chute mates to garden scupper invert at .180 m.
            for za,zb,yy in [(-.18,-.105,.03),(-.105,.105,0),(.105,.18,.03)]:
                f.face([(2.23,.04+yy,-11.6+za),(3.14,.156+yy,-11.6+za),
                        (3.14,.156+yy,-11.6+zb),(2.23,.04+yy,-11.6+zb)][::-1],stone,False)
            f.face([(2.154,.04,-11.68),(2.154,.04,-11.52),(3.104,.159,-11.55),(3.104,.159,-11.65)],
                   ink('#769397','wet',rough=.18),False)
        # Deep soot between metal bars, riveted straps bedded into masonry.
        x=side*(edge(16.48)+.22)
        f.box(x,.017,-16.51,.425,.032,.68,ink('#392b21','loam'),False)
        for k in (-1,1):
            f.block(x+k*.187,.077,-16.51,.036,.051,.647,iron,False,bevel=.003,chip=0)
        for j in range(9):
            z=-16.214-j*.074
            f.block(x,.082,z,.425,.034,.024,verdigris if j in (3,7) else iron,False,bevel=.004,chip=0)
            if level==0:
                for k in (-1,1):
                    f.lathe(x+k*.184,z,[(.099,.009),(.104,.009),(.108,.003)],steel,7)
        f.block(x,.042,-16.925,.53,.127,.2,lip,False,bevel=.016)
    if level==2:return
    # Three spouts empty into dished stone splash plates.
    for x,s in [(-4.922,.699),(7.856,2.192),(13.878,.718)]:
        f.block(x,.001,-s-.201,.593,.139,.753,tone(stone,.94),False,bevel=.018,chip=.08)
        for k in (-1,1):
            f.block(x+k*.254,.063,-s-.18,.076,.107,.641,tone(lip,.88),False,bevel=.014)
        for j in range(13 if level==0 else 4):
            a=x+rng.uniform(-.19,.19);b=-s-rng.uniform(.21,.57)
            f.block(a,.071,b,rng.uniform(.029,.077),rng.uniform(.018,.034),rng.uniform(.023,.063),
                    ink(earth_tint(rng),'wet'),False,rng.uniform(-31,31),.005,.23)
