"""Exposed calcarenite and perched gardens lining the fracture.

The broad wall is cut along one bedding plane. Splinters at the toe and
softer submerged stone break along the same joints at a different scale.
"""
from math import sin, cos, floor, ceil
import numpy as np
from fabric import tone, finish as finishes
from roads import height
from rift_masonry import Work

ROCKS=('#9b9585','#b4a78d','#ada18d','#8a887c','#867f74','#a49580','#787f74','#c2b59b')
for color in ROCKS:
    finishes[color]=245


def stratum(f,xc,width,sections,base,shift,depth=15,sign=1,solid=False):
    """Loft a continuous, rough fault face with setbacks at the bedding planes.

    Each section gives metres above datum, front Z, relative width and lean.
    Project the two end returns and cap into the adjacent wall.
    """
    n=max(10,round(width/.95))
    previous=None
    courses=[]
    for a,b in zip(sections,sections[1:]):
        steps=max(1,ceil((b[0]-a[0])/3.1))
        courses.extend(np.linspace(a,b,steps,endpoint=False).tolist())
    courses.append(sections[-1])
    for k,(y,z,r,lean) in enumerate(courses):
        row=[]
        for i in range(n+1):
            u=2*i/n-1
            x=xc+lean+u*.5*width*r
            # Columns of resistant rock protrude from the cliff. Let individual
            # beds dip across several columns before the next exposed seam.
            t=x+.132*y+shift
            fault=abs(sin(.51*t+.33*sin(.32*t)))*.76+.36*abs(sin(1.35*t+.04*y))
            tooth=(.28*cos(x*2.33+y*.52)+.59*sin(.69*x-y*.124)+.31*sin(1.3*x-y*.043))
            scar=.31*sin(x*.48+.17*y)+.17*cos(x*1.13+y*.056)
            edge=(1-abs(u)**8)
            exposure=(2.16*fault+tooth+.136*sin(2.7*x+6*y))*edge
            a=x+.129*sin(1.8*x+k)+.076*cos(5*k-1.11*x)
            h=y+.79*sin((x-xc)*.16)+.043*(x-xc)+.19*sin(.42*x+k*.29)+.11*sin(5*x+k)
            front=z+sign*(exposure-1.08+scar-(1-edge)*min(.35*width,depth*.71))
            row.append((a,h,front))
        if previous is not None:
            for j in range(n):
                a,b,c,d=previous[j],previous[j+1],row[j+1],row[j]
                # Patchy iron staining, moist fractures and white beds use the
                # cliff material, never the dressed stone of the neighbouring piers.
                stain=.055*sin(a[0]*.41+.11*y)+.024*cos(k*2.33+j*.68)
                dye=tone(base,.985+stain+.038*sin(k*.975))
                f.face((a,b,c) if sign>0 else (a,c,b),dye,solid)
                f.face((a,c,d) if sign>0 else (a,d,c),tone(dye,1+.023*sin(j*3+k)),solid)
            for j in (0,n):
                a,b=previous[j],row[j]
                f.face([a,b,(b[0],b[1],b[2]-sign*depth),(a[0],a[1],a[2]-sign*depth)],base,solid)
        previous=row
    for a,b in zip(previous,previous[1:]):
        f.face([a,b,(b[0],b[1],b[2]-sign*depth),(a[0],a[1],a[2]-sign*depth)],base,solid)


def shelf(f,x,y,z,width,plants,face=1):
    """Give a ledge a chipped soil lip and bind the roots to its level top."""
    n=max(6,round(width/1.25))
    turn=180 if face>0 else 0
    for j in range(n):
        left=x-width*.5+j*width/n
        right=left+width/n
        def rim(k,u):
            return u,y,z+face*(.28*sin(k*.9)+.081*cos(k*2))
        a,b=rim(j,left),rim(j+1,right)
        f.face([a,b,(right,y,z-face*3.37),(left,y,z-face*3.37)],'#495730',False)
        c,d=(right,y-1.6-.62*cos(j+1),z-face*1.54),(left,y-1.6-.62*cos(j),z-face*1.54)
        f.face([a,b,c,d],tone(ROCKS[6],.97+.12*sin(j*1.33)),False)
    for model,offset,s in plants:
        front='Ivy' in model or model in ('Wisteria','VaultRaceme')
        f.item(model,x+offset,y-(.11 if not front else .04),z+face*(.03 if front else -1.3),
               s,turn if front else 27*offset,370 if 'Cypress' in model or 'Birch' in model else 210)


def shoulders():
    """Continue the southern face into the carved gate without an exposed plug."""
    f=Work('Arch-Shoulders',(1568,223,-327),'R4')
    stratum(f,1564,97,[(158,-331,.93,2),(194,-326,.94,3),(223,-333,1,-2),
            (232,-333,.97,-3),(233,-339,.97,-3),(277,-350,1,-8),(289,-359,1,-9),
            (305,-372,.99,-10)],ROCKS[4],1,32)
    # A dipping back wall overlies the carved roof. Leave the old mineral ridge
    # above the sun exposed to daylight and tuck the fresh cut well behind it.
    stratum(f,1567,56,[(210,-305,.79,0),(216,-309,.94,-1),(217,-315,.93,-1),
            (220,-315,.96,-1),(234,-321,1,-3),(236,-330,1,-4),(263,-353,.9,-10),
            (273,-363,.92,-11)],ROCKS[2],4,29)
    # Weathered west shoulder and the broken teeth east of the mill.
    stratum(f,1540,27,[(158,-294,.95,-3),(190,-295,1.07,-1),(200,-297,1,1),
            (202,-299,.98,.7),(210,-300,.9,1),(211,-304,.91,1),(225,-309,1,-1),
            (226,-313,1,-1),(249,-338,.84,-3),(255,-354,.94,-4)],ROCKS[0],7,35,solid=True)
    stratum(f,1599,30,[(158,-302,1.04,3),(188,-299,1.08,0),(199,-298,.97,-1),
            (200,-301,.94,-1),(207,-306,.88,-4),(210,-313,1,-6),(223,-321,.82,-4),
            (229,-328,.85,-2),(235,-341,.91,-4),(246,-356,.91,-3)],ROCKS[1],4,29,solid=True)
    for x,w,y,z,c in [(1532,11,198,-293,3),(1545,7,205,-291,5),(1551,5,200,-294,1),
                      (1586,6,202,-296,4),(1594,11,195,-293,5),(1604,12,186,-292,3)]:
        stratum(f,x,w,[(166,z+1,1,-1),(y-8,z+1,.96,0),(y-2,z,.9,.4),
                (y,z-2,.86,.1),(y+3,z-7,.61,-.4)],ROCKS[c],x,13,solid=True)
    # Camera-facing soil lips repeat the irregular ledges of the rock above.
    shelf(f,1542,202.8,-297.3,10,[('SunCypress',-2.55,1.2),('MossLip',1.1,1.5),
          ('WatchFern',-.6,1.53),('BellwallIvy',-1.7,2.51),('BellwallIvy',.31,1.7),('Wisteria',2.4,1.32)])
    shelf(f,1542,211.55,-301,11,[('SunCypress',-1.17,1.41),('SunCypress',-3.5,1.01),
          ('Crowberry',.52,2.16),('BellwallIvy',.36,3.7),('Wisteria',3.13,2.37)])
    shelf(f,1596,200.57,-298.34,11,[('PennantBirch',-.66,.97),('WatchFern',-2.41,1.5),
          ('BellwallIvy',-1.21,2.88),('BellwallIvy',1.73,1.88),('Wisteria',2.8,1.92)])
    shelf(f,1589,210.07,-308,12,[('SunCypress',.56,1.67),('SunCypress',3.03,1.19),
          ('MossLip',-2.51,2.05),('BellwallIvy',-3.72,3.94),('Wisteria',-.5,1.82)])
    shelf(f,1561,217.5,-309.91,16,[('GalePine',.2,1.5),('SunCypress',-4,1.25),
          ('SunCypress',-6.14,.79),('BellwallIvy',-3.66,3.07),('BellwallIvy',2.43,1.82),
          ('Wisteria',.08,2.11),('ThimbleBox',5.03,1.26)])
    f.publish()


def overdoor():
    """Natural backing over the full 8 m terrain aperture from the soffit up."""
    f=Work('Arch-Cut',(1568,218,-217),'R4')
    stratum(f,1568,28,[(197.8,-225.2,1,0),(202,-225.6,1.08,.21),(203,-224.1,1.06,.22),
            (211,-223,.98,-.1),(219,-221.29,.94,-.7),(220,-219.9,.92,-.71),
            (232,-217.81,1,.1),(243,-214,1.05,.39),(247,-209,1.1,.68)],
            ROCKS[3],2.7,9,sign=-1,solid=True)
    shelf(f,1565,203.24,-226.3,10,[('BellwallIvy',-2.53,2.7),('WatchFern',-.04,1.28),
          ('BellwallIvy',1.8,2.32),('Wisteria',3.48,1.96)],face=-1)
    f.publish()
