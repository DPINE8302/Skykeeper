"""The old gravity line, from the office to two ends severed by the fault."""
from math import atan2, degrees, hypot, pi, sin, cos
from fabric import ash, sand, chalk, milk, oak, cedar, wood, water, blue, gold, polish, tone
from roads import height
from rift_masonry import (Work, archivolt, heading, pier, vault, fascia, panel, tufa, marl,
                          dark, lime, umber, verdigris, bronze)

# First two stations follow the dying shelf at the office. The long arches
# carry two tiers over the main river and give way to a lower, older crossing.
WEST=[(289,151,4),(345,130,3),(410,111,4),(548,66,4),(698,47,4),(841,43,0)]
SPUR=[(977,30,6),(1125,1,5),(1250,-39,5),(1380,-73,0)]
EAST=[(1470,-85,2),(1518,-97,0)]


def channel(f,length,pitch):
    """The drained conduit preserves a coherent lining between pale tide marks."""
    f.box(0,-.43,0,length,.86,5.26,sand,True)
    f.box(0,-.06,0,length,.23,2.76,marl,False)
    n=round(length/3.2)
    for side in (-1,1):
        f.box(0,-.69,side*2.65,length,.34,.33,ash,False)
        f.box(0,.52,side*1.62,length,1.16,.61,tufa,True)
        f.box(0,.68,side*1.29,length,.18,.08,lime,False)
        f.box(0,.97,side*1.94,length,.08,.08,umber,False)
        for i in range(n):
            x=length*((i+.5)/n-.5)
            f.box(x,1.22,side*1.62,length/n-.03,.31,.764,tone(chalk,f.rng.uniform(.83,1.012)),False)
    # A streak of pale gravel remains in the dry race between inspection bays.
    for i in range(round(length/6)):
        x=f.rng.uniform(-.49,.49)*length
        f.box(x,.064,f.rng.uniform(-1.18,1.18),f.rng.uniform(.25,1.7),.07,.31,lime,False,14)


def collar(f,x,number):
    f.box(x,-1.8,0,2.74,2.1,5.42,sand,False)
    f.box(x,-2.89,0,2.97,.33,5.82,ash,False)
    if number%2==0:
        panel(f,x,-1.86,-2.81,.67)
        f.item('BellwallIvy',x-1.56,-.32,-2.76,2.97,far=310)
        f.item('BellwallIvy',x-2.7,-.4,-2.74,2.09,far=276)
    else:
        f.box(x,-1.8,-2.76,1.1,1.56,.149,lime,False)
    if number%3==1:
        f.item('MossLip',x,.025,-2.16,1.22,far=173)


def remnant(f,x,z,y,angle,hand,offset):
    """Broken spring and transverse section of the channel at the last buttress.

    Local +X points into the missing span. The opposite end has dropped,
    leaving courses with matching joint heights on the two sides of the break.
    """
    f.frame(x,y-offset,z,angle if hand==1 else angle+180)
    toe=min(height(x+dx,z+dz)for dx in (-4,0,4) for dz in (-4,0,4))-y+offset-2.4
    pier(f,0,0,toe,-.77,7.7,7.66,toe<-35)
    for h in (-2.6,-6.25,-18.6):
        if toe<h:
            f.box(0,h,0,8.56,.57,8.4,ash,False)
    spring=-15.8
    for j,side in enumerate((-1,1)):
        # The arch broke at its haunch. Only the three locked spring courses
        # survive beyond the pier, with the upper courses ending unevenly.
        angle0=pi-(.62 if j==0 else .49)
        archivolt(f,15.3,spring,side*2.87,11.6,13.45,1.42,ash,4,angle0,pi,.89)
        f.box(2.36,-4.42,side*2.93,3.85,7.2,1.28,tufa,False)
        for k in range(4):
            end=5.6-.51*k+f.rng.uniform(-.41,.24)
            f.box(end*.5,-1.17-k*1.2,side*2.8,end,1.16,1.31,tone(sand,.92+.03*k),False)
        f.box(.19,.59,side*1.63,8.29,1.32,.69,marl,True)
        f.box(.54,1.3,side*1.63,7.98,.23,.79,lime,False)
        f.item('BellwallIvy',1.69,-.38,side*3.82,3.04,180 if side>0 else 0,250)
    f.box(.47,-.43,0,9.47,.86,7.45,sand,True)
    # Newly mortared transverse stop-log inside the broad dry race.
    for rail in (-1,1):
        f.box(2.11,.88,rail*1.34,.42,1.76,.46,oak,True)
    for j in range(4):
        f.box(2.33,j*.32+.18,0,.23,.294,2.56,cedar,True)
    f.box(1,-5.06,-3.91,2.86,4.58,.22,blue,False)
    panel(f,1,-4.76,-4.09,1.09)
    f.item('TideEnsign',-1.58,-.76,-4.24,1.55,far=290)


def flume(f,span,n,base):
    """The lower timber bypass sits on brackets let into the surviving piers."""
    f.box(0,base,-4.31,span,.37,2.08,oak,False)
    for side in (-1,1):
        f.box(0,base+.49,-4.31+side*.93,span,.76,.23,wood,False)
        f.box(0,base+.93,-4.31+side*.93,span,.112,.28,cedar,False)
    f.box(0,base+.609,-4.31,span-.04,.06,1.65,water,False)
    f.box(0,base+.28,-5.95,span,.29,1.23,cedar,False)
    for j in range(n*3+1):
        x=span*(j/(n*3)-.5)
        f.box(x,base-.27,-4.63,.39,.49,4.12,oak,False)
        f.box(x,base+.98,-6.44,.17,1.44,.17,oak,False)
        f.beam((x,base-.31,-6.29),(x,base-3.8,-3.01),.33,.34,wood)
        f.beam((x,base-.26,-6.14),(x,-.84,-2.28),.084,.084,bronze)
        if j%3==0:
            f.box(x,base-.06,-3.13,.86,1.06,.88,ash,False)
        if j%3==1:
            f.item('BellwallIvy',x,base-.13,-6.56,1.85,far=184)
    f.box(0,base+1.56,-6.44,span,.107,.139,cedar,False)


def run(f,line,station):
    for i,((x,z,n),(u,v,_))in enumerate(zip(line,line[1:])):
        dx,dz=u-x,v-z
        length=hypot(dx,dz)
        pitch=length/n
        y=498.18+(.5*(u+x)-289)*.00025
        bearing=heading(dx,dz)
        f.frame((x+u)/2,y,(z+v)/2,bearing)
        channel(f,length,pitch)
        tall=station=='R1' and i>=2
        crown=-13.57 if tall else -.87
        spring=crown-.5*pitch-.51
        for j in range(n+1):
            px,pz=x+dx*j/n,z+dz*j/n
            foot=min(height(px+a,pz+b)for a in (-2.3,0,2.3)for b in (-2.3,0,2.3))-y-2.25
            centre=pitch*j-length/2
            if foot<spring:
                pier(f,centre,0,foot,spring+.075,pitch*.208,6.23 if tall else 4.76,foot<-59)
            if j==n:continue
            c=centre+pitch*.5
            vault(f,c,spring,0,pitch,5.94 if tall else 4.52,crown,jamb=.207)
            if tall:
                # More closely spaced arches support the conduit itself.
                for side in (-1,1):
                    middle=c+side*pitch/4
                    pitch2=pitch/2
                    high=-.51*pitch2-1.16
                    vault(f,middle,high,0,pitch2,4.47,-.84)
                    pier(f,middle-pitch2/2,0,crown,high+.15,pitch2*.19,4.61)
                if j==n-1:
                    pier(f,c+pitch/2,0,crown,high+.15,pitch*.095,4.61)
            collar(f,centre,j+i)
        if tall and i==3:
            flume(f,length,n,crown+.31)
            for x0 in (-1,1):
                # The race enters and leaves the inspection bays behind the cutwaters.
                at=x0*(length/2-.94)
                f.box(at,crown+1.05,-4.25,2.04,2.5,3.2,tufa,True)
                f.box(at,crown+2.36,-4.25,2.56,.28,3.64,lime,True)
                f.item('PluvialGrate',at,crown+1,-5.9,.87,far=180)
                f.item('RegulatorGate',at,crown+2.51,-4.6,1.37,far=154)
    if station=='R1':
        remnant(f,841,43,498.32,5.5,1,0)
    elif station=='R3':
        remnant(f,977,30,498.35,5.5,-1,2.35)
        remnant(f,1380,-73,498.45,7.6,1,0)
    else:
        remnant(f,1470,-85,498.47,7.6,-1,1.24)
    f.publish()


def old_line():
    run(Work('Aqueduct-Office',(567,457,76),'R1'),WEST,'R1')
    run(Work('Aqueduct-Witness',(1177,478,-24),'R3'),SPUR,'R3')
    run(Work('Aqueduct-Intake',(1494,486,-90),'R6'),EAST,'R6')
