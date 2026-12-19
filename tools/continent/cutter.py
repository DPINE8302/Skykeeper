"""A shallow-draught coastal cutter with membrane wings and the divided sun."""
from fabric import *
def cutter():
    f=Fabric('Cutter')
    # Transverse sections, from transom to stem. Deck sits 1.14 m above stage.
    stations=[(-5.6,1.08,1.76),(-4.7,1.74,1.47),(-3,2.04,1.24),(-1,2.14,1.19),(1.7,1.93,1.22),(3.6,1.39,1.44),(5,.65,1.94),(5.84,.08,2.48)]
    def hull(j,p,t):
        z,w,h=stations[j]
        return (w*(.11+.89*sin(t*1.78))*p,-1.46+(h+1.46)*t,z)
    for i in range(len(stations)-1):
        z,w,h=stations[i];u,v,k=stations[i+1]
        for side in [-1,1]:
            for j in range(12):
                t=j/12;r=(j+1)/12;c=tone(teal if j<11 else wood,.56+.032*j)
                f.face([hull(i,side,t),hull(i,side,r),hull(i+1,side,r),hull(i+1,side,t)],c,False)
                f.beam(hull(i,side,r),hull(i+1,side,r),.051,.053,gold if j in [5,10] else tone(c,.71))
            f.beam((side*w,h+.54,z),(side*v,k+.54,u),.145,.13,oak)
            f.beam((side*w,h+.6,z),(side*v,k+.6,u),.12,.042,polish)
            f.beam((side*w,h,z),(side*w,h+.53,z),.095,.098,cedar)
        for j in range(-9,9):
            l,r=(j+.028)/9,(j+.972)/9
            f.face([(l*w,h,z),(l*v,k,u),(r*v,k,u),(r*w,h,z)],tone(cedar,f.rng.uniform(.77,1.12)),False)
    for i in [0,7]:
        for j in range(12):
            u,v=j/12,(j+1)/12
            f.face([hull(i,-1,u),hull(i,1,u),hull(i,1,v),hull(i,-1,v)],tone(teal,.65),False)
    f.box(0,.43,-5.67,.41,2.7,.1,oak,False)
    f.lathe(0,.97,[(.93,.31),(2.13,.181),(10.8,.091),(11.79,.061)],wood,14)
    for h,r in [(1.49,.33),(2.13,.23),(5.37,.199),(10.28,.143),(11.05,.12)]:f.lathe(0,.97,[(h,r),(h+.12,r)],gold)
    f.beam((-3.27,3.53,.8),(3.27,3.53,.8),.155,.185,wood)
    f.beam((-1.22,10.38,.95),(1.08,10.38,.95),.135,.155,cedar)
    for side in [-1,1]:
        for rear in [-4.52,-2.97,3.37]:
            f.beam((side*1.68,1.55,rear),(0,10.82,.97),.043,.043,oak)
        f.beam((side*3.1,3.51,.8),(0,11.24,.97),.052,.05,oak)
        f.lamp(side*1.57,2.02,-4.81,.96)
        f.box(side*1.57,1.7,-4.81,.22,.7,.22,wood,False)
        # A divided, slightly canted, wind-filled linen sail. The emblem is woven in.
        def linen(t,s):
            return side*(.049+t*(2.95-2.07*s))-.21*s,3.59+s*6.71+.55*t*t*(1-s),.86+.93*(1-t*t)*sin(s*pi)+.12*s
        for i in range(27):
            for j in range(62):
                a,b=i/27,j/62
                x,y,z=linen(a+.018,b+.008)
                c=gold if ((x+.09)**2+(y-6.45)**2<1.21 and abs(x+.09)>.125) or i in (1,26) else milk
                f.face([linen(a,b),linen(a+1/27,b),linen(a+1/27,b+1/62),linen(a,b+1/62)],tone(c,1-.019*(i%4)),False)
    f.box(0,1.88,-3.87,.35,1.25,.38,oak,False)
    for i in range(12):
        def rim(a,r):return (r*cos(a),2.58+r*sin(a),-4.09)
        a=i*pi/6
        f.beam(rim(a,.08),rim(a,.907),.052,.059,cedar)
        f.beam(rim(a,.69),rim(a+pi/6,.69),.121,.115,wood)
        f.beam(rim(a,.695),rim(a+pi/6,.695),.125,.041,gold)
    f.save()
    for side in [-1,1]:
        f=Fabric('Port' if side<0 else 'Starboard')
        def wing(t,u):return side*(.41+8.77*t),.28+2.6*t-1.04*sin(pi*t)+.36*sin(u*pi),1.92-t*2.61-u*(4.92-4.36*t)
        for j in range(9):
            for i in range(20):
                a,b=i/20,j/9
                f.face([wing(a,b),wing(a+.05,b),wing(a+.05,b+1/9),wing(a,b+1/9)],milk if j>0 else gold,False)
                f.beam(wing(a,b),wing(a+.05,b),.096,.088,cedar if j else gold)
        f.box(.36*side,.27,-.49,1.25,.61,1.08,gold,False)
        f.save()
if __name__=='__main__':cutter()
