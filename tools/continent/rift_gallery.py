"""The lower water court, its two vaulted galleries and the lift thresholds."""
from math import atan2, ceil, degrees, hypot, pi, cos, sin
import numpy as np
from fabric import ash, sand, milk, chalk, basalt, glass, gold, polish, blue, water, light, oak, wood, tone
from roads import links, resample
from rift_masonry import (Work, archivolt, fascia, pier, beacon, panel, handrail, heading,
                          dark, lime, bronze, tufa, indigo, jade, sky, marl)

INLET=[(1568,191.42,-227),(1568,190,-198),(1586,186,-113),(1616,180,-45),(1616,180,24)]
# The hall occupies the break in the barrel vault. R-08 has a 12 m frontage
# across the old straight line. Pass its eastern eave with room for a dry walk.
HALL=[INLET[-1],(1616,180,40),(1628,180,52),(1628,180,86)]
RETURN=[HALL[-1],(1628,180,90),(1611,180,123),(1625,180,213),(1656,180,264),(1656,180,275),(1656,180.13,276.1)]


def entrance(f):
    f.frame(1568,191.42,-226)
    for side in (-1,1):
        x=4.36*side
        f.box(x,1.23,0,2.02,3.45,2.68,tufa,True)
        f.box(x,2.62,0,2.27,.39,3.07,ash,True)
        f.box(x,.31,0,2.31,.76,2.89,marl,True)
        f.item('CorbelLamp',x,1.52,-1.43,1.16,far=145)
        f.item('BellwallIvy',side*5.1,4.53,-.8,1.67,far=175)
        f.box(side*5,4.52,1,1.24,3.7,3.97,basalt,True)
    archivolt(f,0,2.76,-.47,3.18,4.32,2.56,ash,23,stagger=.92)
    archivolt(f,0,2.76,-1.78,3.23,3.54,.146,blue)
    archivolt(f,0,2.76,-1.86,3.49,3.57,.084,gold)
    f.box(0,7.22,.18,10.48,.59,3.38,sand,True)
    f.box(0,7.65,.18,11.17,.28,3.79,milk,True)
    panel(f,0,6.89,-1.84,.66)
    # Fill the outline where the terrain hole meets the slightly wider portal.
    for sign in (-1,1):
        for k in range(9):
            a,b=pi*.5*k/9,pi*.5*(k+1)/9
            u,h=sign*4.19*cos(a),2.76+4.19*sin(a)
            v,g=sign*4.19*cos(b),2.76+4.19*sin(b)
            fascia(f,[(u,h),(v,g),(v,7.34),(u,7.34)],0,2.57,marl)
        f.box(sign*3.85,4.57,6,.93,8.73,12,dark,False)
    f.box(0,7.39,6,8.57,1.16,12,dark,False)
    f.frame()


def run(key,controls,site):
    """A vaulted barrel follows the actual bend and fall of the channel bed."""
    points=resample(controls,5.75)
    f=Work(key,tuple(points[len(points)//2]),site)
    if key=='R4-R5':
        entrance(f)
    p=points[:,[0,2]]
    d=np.diff(p,axis=0)
    d/=np.linalg.norm(d,axis=1)[:,None]
    r=d[:,::-1]*[1,-1]
    sides=np.vstack([r[0],r[1:]+r[:-1],r[-1]])
    sides/=np.sum(sides*np.vstack((r,r[-1])),axis=1)[:,None]
    def at(i,u,h):
        x,y,z=points[i]
        a,b=sides[i]
        return x+a*u,y+h,z+b*u
    def strip(i,left,right,h,c):
        f.face([at(i,left,h),at(i+1,left,h),at(i+1,right,h),at(i,right,h)],c,False)
    radius=3.42
    for i in range(len(points)-1):
        top=[at(i,-radius,0),at(i+1,-radius,0),at(i+1,radius,0),at(i,radius,0)]
        f.plate(top,[(x,y-.48,z) for x,y,z in top],tone(tufa,.91+.041*(i%4)),True)
        for side in (-1,1):
            u=side*radius
            quad=[at(i,u,-.35),at(i+1,u,-.35),at(i+1,u,2.8),at(i,u,2.8)]
            f.face(quad if side==1 else quad[::-1],marl,True)
            f.beam(at(i,u,.3),at(i+1,u,.3),.41,.63,dark,True)
            f.beam(at(i,u,2.71),at(i+1,u,2.71),.56,.32,lime)
            strip(i,side*1.82,side*1.97,.016,blue)
            strip(i,side*2,side*2.06,.018,gold)
        strip(i,-2.96,-2.39,.091,water)
        f.beam(at(i,-2.35,.107),at(i+1,-2.35,.107),.07,.221,bronze)
        f.beam(at(i,3.119,1.12),at(i+1,3.119,1.12),.142,.135,bronze)
        # A true curved soffit. Narrow radial brick bands mark the cast ribs.
        def arch(j,a):
            return at(j,radius*cos(a),2.8+radius*sin(a))
        for k in range(14):
            a,b=k*pi/14,(k+1)*pi/14
            f.face([arch(i,a),arch(i+1,a),arch(i+1,b),arch(i,b)],tone(basalt,.869+.035*(k%4)),False)
        if i%2 or i==0 or i>=len(points)-2:continue
        x,y,z=points[i]
        angle=degrees(atan2(-sides[i,1],sides[i,0]))
        f.frame(x,y,z,angle)
        archivolt(f,0,2.8,0,3.11,3.48,.54,ash,15,stagger=.4)
        f.box(0,5.995,0,.56,.394,.79,indigo,False)
        for s in (-1,1):
            f.box(s*3.24,1.38,0,.426,2.88,.633,sand,True)
            f.box(s*3.236,2.641,0,.671,.322,.774,milk,True)
            f.box(s*3.12,1.87,0,.29,.61,.69,blue,False)
        sign=1 if (i//2)%2 else -1
        f.lamp(sign*2.91,1.77,.31,.96)
        f.box(sign*3,1.721,.28,.52,.102,.41,bronze,False)
        if i%8==2:
            f.box(0,5.64,0,.055,.71,.05,bronze,False)
            f.lamp(0,4.34,0,1.17)
        f.frame()
    f.publish()


def hall():
    """A dry workshop and the mirror chamber share a columned distribution court."""
    f=Work('R5-Distribution',(1632,180,53),'R5')
    # Leave the chamber well open below its own stair, and retain both room
    # meshes in their entirety. The refuge and chamber have independent floors.
    f.box(1621.25,179.64,55,42.5,.72,62,tufa,True)
    f.box(1656.25,179.64,28,27.5,.72,8,marl,True)
    f.box(1656.25,179.64,71.5,27.5,.72,29,marl,True)
    f.box(1666,179.64,44.5,8,.72,25,marl,True)
    f.box(1641.64,179.96,40,4.17,.38,4.85,ash,True)
    # Tall reservoir walls and two openings to the incoming and return barrels.
    for z,hole in [(24,1616),(86,1628)]:
        for left,right in [(1600,hole-3.41),(hole+3.41,1670)]:
            f.box((left+right)/2,187.42,z,right-left,15,.61,basalt,True)
        f.box(hole,190.49,z,6.82,8.75,.61,basalt,True)
        f.frame(hole,180,z,180 if z==24 else 0)
        archivolt(f,0,2.8,-.35,3.34,3.87,.63,ash,17,stagger=.44)
        for side in (-1,1):
            f.box(3.56*side,1.45,-.35,.52,3.03,.7,sand,True)
            f.lamp(4.13*side,1.88,-.55)
            f.box(4.13*side,1.77,-.44,.66,.23,.54,ash,False)
        f.frame()
    for x in (1600,1670):f.box(x,187.42,55,.67,15,62,basalt,True)
    f.box(1635,194.76,55,70.3,.81,62.6,dark,True)
    for row,x in enumerate([1602.4,1623,1634,1667.6]):
        stations=[26,35,47,57,68,80,84]
        # Keep the crossing in front of the mirror chamber clear.
        if x==1623:stations=[26,34,54,68,80,84]
        for j,z in enumerate(stations):
            f.pillar(x,179.73,z,8.12,.54,(row+j)%3)
            f.box(x,191,z,1.14,6.46,1.19,tufa,False)
            f.box(x,187.86,z,2,.51,2.08,sand,True)
            if j:
                pitch=z-stations[j-1]
                f.frame(x,187.94,z-pitch/2,90)
                if pitch<13:
                    archivolt(f,0,0,0,pitch*.44,pitch*.44+.694,1.15,ash,15,stagger=.42)
                else:
                    f.box(0,5.66,0,pitch,.86,1.76,ash,False)
                    for s in (-1,1):f.beam((s*9.54,.16,0),(s*5.26,5.66,0),.68,.74,sand)
                f.frame()
            f.box(x,182.8,z,1.14,.19,1.14,gold,False)
            f.lamp(x,182.32,z-.82,1.11)
            f.box(x,182.25,z-.63,.44,.165,.85,bronze,False)
        f.box(x,193.96,55,1.93,.82,62,ash,False)
    for z in (26,47,57,80,84):
        f.box(1635,193.76,z,70,1.29,1.22,marl,False)
        for x in (1613,1628,1647,1658):
            f.box(x,192.37,z,.072,2.14,.073,bronze,False)
            f.lamp(x,190.19,z,2.55)
    # The return line turns through this small court before passing R-08.
    for x,z,u,v in [(1616,24,1616,40),(1616,40,1628,52),(1628,52,1628,86),
                    (1616,40,1639.52,40),(1616,40,1616,63.84)]:
        a=heading(u-x,v-z)
        d=hypot(u-x,v-z)
        f.frame((x+u)*.5,180,(z+v)*.5,a)
        for side in (-1,1):
            f.box(0,.013,1.745*side,d,.027,.22,blue,False)
            f.box(0,.021,1.561*side,d,.03,.05,gold,False)
    f.frame()
    # The cistern has its own reflecting trough and maintenance parapet.
    for side in (-1,1):
        f.box(1605.38+side*1.27,180.39,43,.34,.77,27,sand,True)
        f.box(1605.38+side*1.27,180.83,43,.47,.148,27.3,milk,True)
        f.box(1605.38,180.4,43+side*13.43,2.59,.8,.44,sand,True)
    f.box(1605.38,180.59,43,2.32,.065,26.8,water,False)
    f.box(1605.38,180.65,43,2.3,.03,26.8,glass,False)
    for z in (36,48):
        f.item('RegulatorGate',1606.6,180.93,z,1.1,90,97)
        f.item('PluvialGrate',1600.42,181.31,z,1.37,-90,99)
    for z in (64,74,79):
        f.item('ServiceOiler',1636.6,180.06,z,1,18,89)
        f.item('RelayCabinet',1637.7,180.01,z+.74,1.18,270,112)
    f.item('StoneBench',1631.42,180,68,1,-90,103)
    f.item('FixingBench',1632.5,180,80,1.12,-90,107)
    f.publish()


def shaft():
    """Bridge the remaining metre to the moving car. Keep the call point open."""
    f=Work('R6-Sluice',(1656,180,275),'R5')
    f.frame(1656,180,275)
    f.box(0,-.12,.52,6.65,.42,1.18,ash,True)
    f.box(0,.117,.9,6.55,.042,.23,gold,False)
    for side in (-1,1):
        f.box(2.83*side,1.68,-.41,.71,3.4,.88,oak,True)
        f.box(2.83*side,1.68,-.95,.57,.32,.24,gold,False)
        f.lamp(2.83*side,1.87,-.99,1.14)
    archivolt(f,0,3.34,-.46,2.52,2.93,.68,sand,17,stagger=.78)
    panel(f,0,5.48,-.99,.53)
    f.publish()
    f=Work('R6-Head',(1656,524,280),'R6')
    f.frame(1656,524,280)
    for side in (-1,1):
        # The shaft is open above the car so that the cutter can be summoned.
        f.box(side*6.35,-.22,0,4.61,.72,16,ash,True)
        f.box(0,-.19,side*6.01,8.35,.65,3.89,ash,True)
        f.box(0,.162,side*4.21,7.98,.075,.22,bronze,False)
        handrail(f,(side*4.44,.14,-3.98),(side*4.44,.14,3.98))
        for k in (-1,1):
            beacon(f,side*4.44,.11,3.96*k,True)
        # Pulley frames stand to either side of the open sky directly above R6.
        x=side*5.69
        for z in (-1.61,1.61):
            f.box(x,2.12,z,.46,4.19,.49,oak,True)
            f.beam((x,3.94,z),(x+side*1.91,.22,z),.336,.42,wood)
            f.box(x,4.03,z,.67,.43,.75,bronze,False)
        f.box(x,4.07,0,.33,.34,4.18,gold,False)
        f.item('RaceWheel',x,4.07,0,1.18,0,249)
        f.box(side*4.159,2.03,0,.112,4.1,.133,oak,False)
        f.box(side*7.13,2.03,0,.114,4.1,.134,oak,False)
        f.box(side*7.13,1.236,0,.76,1.84,1.18,dark,True)
        f.box(side*7.13,1.96,0,.79,.18,1.21,bronze,False)
    f.publish()


def gallery():
    links['R4-R5']=resample(INLET+HALL[1:2]).tolist()
    links['R5-R6']=resample(HALL[1:]+RETURN[1:]).tolist()
    run('R4-R5',INLET,'R4')
    hall()
    run('R5-R6',RETURN,'R5')
    shaft()
