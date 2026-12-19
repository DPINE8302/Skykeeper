"""Assemble the playable edition of Watershed 9 from the two local production libraries."""
from gardens import *
from fittings import assembly
from harbour import excavate,quay
from relief import shape,shelf,commit_terrain,patch,fade
import struct

def watercourse(name,p):
    p=np.asarray(p)
    with open(ROOT/(name+'.rill'),'wb') as f:
        f.write(struct.pack('<i',len(p)))
        p.astype('<f4').tofile(f)

def monument(id,model,title,site,x,y,z,yaw,step,extent,scale=1):
    u,v=pos(x,z,yaw,0,step*scale)
    place(id,model,site,title,(x,y+.08,z),yaw,(u,y+.08,v),scale,extent)
    for i in range(-extent,extent+1,5):
        for k in range(-extent,extent+1,5):
            if i*i+k*k<extent*extent:clear.append(vec(x+i,0,z+k))
def retreat():
    monument('Meridian','LM04','Hall of the First Boat','S2',-1109,694,1558,15,-79,91)
    monument('Lens','LM05','The tide observatory','M5',1334,404.9,-1030,0,-29.8,31)
    monument('Everwatch','LM06','The upper sanctuary','K4',1456,713,1182,0,-78.6,95)
    # One unbroken way to each dais. The tide observatory is approached over water.
    raised('M5-Lens',[pt('M5'),(1335,404.85,-1077),(1334,404.99,-1059.8)],5.1)
    raised('S2-Meridian',[pt('S2'),(-1151,672.6,1426),(-1140,684,1447),(-1134,694,1466),(-1129.45,694,1481.7)],8,stairs=True)
    for t in [-1,1]:
        raised('Sanctuary-'+str(t),[(1456+t*52,670,1018),(1456+t*54,671,1052),(1456+t*46,688,1088),(1456+t*36,713,1128),(1456+t*15,713,1120)],6.3,stairs=True)
    raised('K3-Procession',[(1456,624.8,832),(1456,625,844),(1456,643,878),(1456,643,890),(1456,663,931),(1456,663,948),(1456,670,967),(1456,670.08,976)],16,stairs=True)
    raised('K3-West',[pt('K3'),(1286,623,794),(1360,622,803),(1410,625,814),(1456,625,825),(1456,625,833)],9,stairs=True)
    # Main wharf and lower stair are built in harbour.py.
    raised('L2-Twin',[(-2463,314,-589),(-2447,314.5,-595),(-2424,315.48,-600),(-2398,314,-606),(-2388,313,-610)],5.45)
    raised('C4-Heart',[pt('C4'),(-969,450,247),(-989,454,269),(-995,460,307),(-1019,464,337),(-1025,466,388),(-1016,474,423),pt('C5')],4.33,stairs=True)
    raised('C4-Flume',[(-985,455,278),(-971,458,284),(-952,458.4,289),(-929,459,296),(-917,458,313)],3.92)
    raised('S4-Tower',[(-810,727,1672),(-804,728,1672),(-795,732,1672),(-793,732.1,1672)],8.6,stairs=True,rail=False)

def build():
    brook,fall=shape()
    excavate()
    watercourse('Sill',brook);watercourse('Breath',fall)
    fit();construct(False);build_roads();retreat();assembly();quay();decorate()
    from orchard import orchard, bake_lane
    from yard import bake_yard
    from homestead import bake_home
    from homestead_scion import bake_reader
    from daylight import bounce
    from roads import mask
    bake_home();bake_reader();bake_yard();bake_lane()
    orchard(mask)
    from plants import herbarium
    herbarium()
    commit_terrain()
    from divide import exposure
    exposure(ROOT)
    finish();save()
    bounce()
if __name__=='__main__':build()
