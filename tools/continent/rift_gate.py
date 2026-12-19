"""The gate terrace, regulator and wheel on the dry ledge above the Rift pool."""
from math import cos, sin, pi, sqrt
import numpy as np
from fabric import ash, sand, milk, chalk, basalt, glass, gold, polish, blue, water, light, oak, wood, tone
from roads import clear, vec, links, road, height
from rift_masonry import (Work, archivolt, fascia, pier, vault, beacon, panel, handrail, heading,
                          dark, lime, bronze, tufa, indigo, jade, sky, marl)


from rift_geology import shoulders, overdoor


def blue_gate(f):
    # Surveyed spring and axis of Refresh ST07. The old carved relief remains
    # visible through the applied tile bands and the removable brass armature.
    f.frame(1568,197.63,-296.75,180)
    archivolt(f,0,0,.09,5.54,7.47,1.94,ash,43,stagger=.83)
    archivolt(f,0,0,-.89,5.63,7.34,.21,indigo,55)
    for r,w in [(5.66,.087),(6.05,.041),(7.04,.044),(7.28,.086)]:
        archivolt(f,0,0,-1.029,r,r+w,.072,gold,55)
    for k in range(33):
        a=(k+.5)*pi/33
        def radial(t,r):
            return r*cos(t),r*sin(t)
        color=polish if k%4==0 else sky
        fascia(f,[radial(a,6.12),radial(a-.038,6.53),radial(a,6.99),radial(a+.038,6.53)],-1.049,.07,color)
        if k%2:
            fascia(f,[radial(a,6.27),radial(a-.014,6.53),radial(a,6.85),radial(a+.014,6.53)],-1.086,.045,gold)
    for side in (-1,1):
        x=side*6.54
        f.box(x,-2.47,0,1.87,5.28,1.8,sand,True)
        f.box(x,-2.29,-.985,1.13,4.37,.23,blue,False)
        for dx in (-.52,.52):
            f.box(x+dx,-2.29,-1.11,.036,4.37,.075,gold,False)
        f.box(x,-.11,-.12,2.22,.34,2.31,milk,False)
        f.box(x,-.35,-.12,2.06,.08,2.18,gold,False)
        panel(f,x,-1.46,-1.18,.46)
        f.box(x,-4.48,-.24,2.36,1.11,2.38,ash,True)
        f.item('CorbelLamp',x,-3.31,-1.24,1.46,far=205)
        f.item('BellwallIvy',side*8.77,6.16,-.22,2.64,far=217)
        f.item('Wisteria',side*9.91,6.64,-.34,1.98,far=174)
    # The high sun above the arch and the flooded crescent by the regulator
    # share a split axis. The rays pierce the darker stone behind the gate.
    old_y=10.14
    archivolt(f,0,old_y,-.72,.96,1.25,.47,gold,39,0,pi*2)
    for side in (-1,1):
        disk=[(side*.89*sin(a),old_y+.89*cos(a)) for a in np.linspace(.085,pi-.085,17)]
        fascia(f,disk,-.99,.26,polish)
    for k in range(20):
        a=pi*k/10
        tip=2.23 if k%2 else 2.88
        def ray(t,h):
            return h*cos(t),old_y+h*sin(t)
        fascia(f,[ray(a-.087,1.19),ray(a,tip),ray(a+.087,1.19)],-.74,.38,gold)
    f.box(0,old_y,.11,.32,.42,2.25,bronze,False)
    f.frame()


def seal(f):
    # The Blue Arch interaction remains at X 1566.1, Z -276.2. Set the shallow
    # head box to its right, leaving the centreline and the working wheel free.
    f.frame(1564.24,191.16,-276.51,180)
    f.box(0,.17,0,2.42,.41,1.69,ash,True)
    f.box(0,.375,0,2.13,.065,1.45,indigo,False)
    for side in (-1,1):
        f.box(side*1.118,.56,0,.214,.48,1.76,milk,True)
        f.box(0,.57,side*.775,2.13,.424,.203,sand,True)
        f.box(side*1.112,.792,0,.22,.051,1.71,gold,False)
    f.box(0,.503,0,2.04,.043,1.35,water,False)
    # The lower half disappears below the transparent skin. A second arc
    # higher on the back plate is split exactly on the high-water mark.
    f.box(0,.569,0,2.01,.02,1.33,glass,False)
    f.box(0,1.019,.815,1.47,1.36,.22,blue,True)
    archivolt(f,0,1.035,.68,.386,.493,.064,polish,22,.021,pi-.021)
    for j in range(22):
        def at(t,r):
            return (r*cos(t),.535,.33+r*sin(t))
        a=pi+j*pi/22
        b=a+pi/22
        f.face([at(a,.39),at(b,.39),at(b,.51),at(a,.51)],polish,False)
    f.box(0,.712,.43,.06,.381,.29,bronze,False)
    f.box(0,.717,-.8,1.87,.096,.231,gold,False)
    f.item('BrassDipper',.77,.818,-.777,.72,25,78)
    # The supply descends from the return gate. It lies inside the coping
    # and terminates in a little spout above the seal.
    f.beam((1.08,1.02,.62),(1.08,1.02,.17),.16,.16,gold)
    f.beam((1.08,1.02,.17),(.63,1.02,.17),.16,.16,gold)
    f.box(.64,.767,.17,.059,.52,.052,water,False)
    f.beam((1.08,.17,.63),(1.08,1.04,.63),.174,.174,bronze)
    f.frame()


def wheel(f):
    # The terrace projects beyond the raised bedrock. Face the wheel across
    # the channel so its bronze axle is visible throughout the last crossing.
    f.frame(1529,191.13,-274,90)
    for j in range(3):
        u=(j-1)*12
        vault(f,u,-7.54,0,12,4.62,-.84,wet=True)
    for u in (-18,-6,6,18):
        pier(f,u,0,height(1529,-274-u)-194,-7.54,3.16,5.34,True)
    f.box(0,-.51,8.35,37.5,1.02,21.51,tufa,True)
    f.box(0,-.114,8.34,37.7,.24,21.5,ash,True)
    # Buttresses reach the natural shelf at the back of the vaults.
    for u in (-18,-6,6,18):
        f.box(u,-4.28,6.23,2.91,7.72,10.55,tufa,True)
    for u in (-17.5,-9.35,-3.3,3.3,9.35,17.5):
        beacon(f,u,0,-2.12,abs(u)>8)
    for a,b in zip((-17.5,-9.35,-3.3,3.3,9.35),(-9.35,-3.3,3.3,9.35,17.5)):
        handrail(f,(a,0,-2.12),(b,0,-2.12))
        for t in np.linspace(a+.65,b-.65,8):
            f.box(t,.55,-2.12,.16,.7,.16,ash,False)
    # Two outboard bearings over a catch trough carry the old race wheel.
    f.item('RaceWheel',0,-7.74,-5.78,4.21,0,425,'mill')
    f.box(0,-7.74,-6.45,.46,.46,8.52,bronze,False)
    for z in (-10.3,-1.94):
        f.box(0,-7.74,z,1.52,1.31,.56,gold,False)
        for side in (-1,1):
            f.beam((side*4.7,-16,z),(0,-7.64,z),.71,.74,oak)
            f.box(side*4.7,-21,z,1.26,11,1.13,oak,False)
    f.box(0,-15.69,-6.12,12.76,.77,9.31,wood,False)
    f.box(0,-15.26,-6.12,12.61,.09,8.49,water,False)
    for side in (-1,1):
        f.box(0,-15,side*4.52-6.12,12.76,.92,.29,cedar_color,False)
    for k in (-15,12):
        f.item('Wisteria',k,-.06,-2.47,2.32,far=227)
        f.item('BellwallIvy',k+1.76,-.06,-2.47,2.74,far=246)
    f.frame()


cedar_color='#915235'


def gate():
    shoulders()
    overdoor()
    f=Work('R4-Court',(1568,191,-256),'R4')
    wheel(f)
    # A common floor under the temple walk and the silt-trap approach.
    f.box(1566.96,190.79,-259,48.5,.64,26.06,tufa,True)
    f.box(1568,190.969,-271.5,12.35,.218,17.45,ash,True)
    for side in (-1,1):
        f.box(1568+side*3.06,191.121,-266,.177,.039,27.1,indigo,False)
        f.box(1568+side*3.2,191.12,-266,.047,.037,27.1,gold,False)
    for r,w,c in [(4.3,.13,indigo),(4.07,.051,gold),(3.46,.37,blue),(3.36,.075,polish)]:
        for k in range(64):
            def p(j,rad):
                a=j*pi/32
                return (1568+rad*cos(a),191.143,-256+rad*sin(a))
            f.face([p(k,r),p(k+1,r),p(k+1,r+w),p(k,r+w)],c,False)
    blue_gate(f)
    seal(f)
    for x,z in [(1545,-268),(1545,-284),(1582,-271),(1582,-284)]:
        f.box(x,191.29,z,3.12,.69,3.13,sand,True)
        f.box(x,191.7,z,3.35,.21,3.35,milk,True)
        f.box(x,191.81,z,2.97,.09,2.97,dark,False)
        f.item('SunCypress',x,191.77,z,1.26,20,365)
        f.item('WatchFern',x-.9,191.84,z+.71,1.4,64,128)
        f.item('LanternHydrangea',x+.79,191.8,z+.62,1.13,88,131)
    for x,z,turn in [(1556,-267,90),(1579,-286.5,-90)]:
        f.frame(x,191.11,z,turn)
        for j in range(4):
            a=j*6.5
            f.pillar(a,-.27,0,5.44,.41,1)
            if j<3:f.arc(a+3.25,5.17,0,2.84,.58,.87,milk,15,True)
            f.item('BellwallIvy',a,8.87,-.59,1.74,far=177)
            if j%2==0:f.item('Wisteria',a+1,8.77,-.58,2.08,far=211)
            f.item('CorbelLamp',a,2.39,-.43,1.08,far=146)
        f.box(9.75,8.73,0,20.88,.446,1.22,ash,False)
        f.box(9.75,8.991,0,21.07,.14,1.35,milk,False)
        f.frame()
    # Both ends share their actual floor heights with the adjoining meshes.
    # The mouth is an aperture in Waterworks.cs. Sampling the uncut height
    # there would create a false 1.5 m step at the start of the tunnel.
    path=np.array([(1568,191.13,-256),(1568,191.13,-246),(1568,191.42,-227)],float)
    links['R4-Court']=path.tolist()
    road(path[:,[0,2]],6)
    for (x,y,z),(u,h,v) in zip(path,path[1:]):
        walk=[(x-3,y,z),(u-3,h,v),(u+3,h,v),(x+3,y,z)]
        f.plate(walk,[(a,b-.48,c)for a,b,c in walk],chalk,True)
    for dx in (-1,1):
        x=1568+dx*3.14
        handrail(f,(x,191.13,-245),(x,191.41,-228))
        for j in range(5):
            beacon(f,x,191.13+j*.07,-245+j*4.25,j%2==0)
    for x in range(1528,1596,3):
        for z in range(-292,-239,3):
            clear.append(vec(x,0,z))
    f.publish()
