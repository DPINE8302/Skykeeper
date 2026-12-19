"""First Light collection planting plans. Boundaries in this file are metres
in the house frame or the survey. The game only picks screen-size detail.
"""
from world import *
from yard_plot import surface,path,furrows,APPLE
from math import floor

def catalog():
    return json.loads((ROOT/'herbarium.json').read_text())['species']

class Planting:
    def __init__(self):
        self.species=catalog()
        self.patches=defaultdict(list)
        self.used=set()

    def add(self,index,x,y,z,yaw,s,r=0):
        idx=index-1
        entry=self.species[idx]
        assert entry['slice']==idx
        m=entry['meshes'][0]
        sx,sy,sz=(s if isinstance(s,tuple) else (s,s,s))
        a=max(abs(q[k]) for q in [m['lo'],m['hi']] for k in ('x','z'))*1.415*max(sx,sz)
        h=entry['height_m']*sy
        key=(floor(x/24),floor(z/24),h>2)
        self.used.add(idx)
        self.patches[key].append(((idx,x,y,z,yaw,sx,sy,sz,h,r),
                                  (x-a,y+m['lo']['y']*sy-.12,z-a),
                                  (x+a,y+h+.18,z+a)))

    def save(self):
        with (ROOT/'Beds.instances').open('wb') as b:
            b.write(struct.pack('<4sii',b'BED1',len(self.used),len(self.patches)))
            for i in sorted(self.used):b.write(struct.pack('<i3f',i,*self.species[i]['lod_screen_heights']))
            for k,patch in sorted(self.patches.items()):
                rows,lower,upper=zip(*patch)
                lo=np.min(lower,axis=0)
                hi=np.max(upper,axis=0)
                b.write(struct.pack('<6fi',*lo,*hi,len(rows)))
                for row in rows:b.write(struct.pack('<i9f',*row))
        print(len(self.used),'First Light species in',len(self.patches),'beds',sum(map(len,self.patches.values())),'individuals')


def nursery(beds):
    """Fruiting golds and a white apple blossom garden in front of the wood."""
    x,y,z,yaw=real('L-02')
    def plant_at(index,u,v,turn,s,raised=True,r=0):
        e,n=pos(x,z,yaw,u,v)
        a=y+surface(u,v) if raised else height(e,n)
        beds.add(index,e,a-.013,n,yaw+turn,s,r)
    # White bells below the nursery trees, tall spikes at the rear so the
    # working trail, apples and bench can be read from the landing.
    for index,u,v,angle,factor in (
        (41,5.09,-10.953,4,.764),(49,5.27,-9.966,93,.813),
        (41,6.912,-12.061,97,.654),(37,6.768,-10.846,-121,.917),
        (53,7.377,-11.57,-55,.873),(53,7.691,-11.923,66,.643),
        (57,7.282,-10.744,42,.941),(87,7.944,-10.126,-134,.895),
        (66,8.495,-10.414,-80,.848),(49,8.475,-10.816,116,.718),
        (27,8.458,-11.986,102,.898),(41,8.847,-11.43,-115,.872),
        (48,9.01,-12.639,90,.686),(36,11.714,-11.767,70,.751),
        (66,10.733,-11.206,43,.512),(66,11.122,-11.15,93,.717),
        (49,11.575,-10.47,176,.798),(87,11.938,-10.673,128,.645),
        (37,12.781,-10.609,77,.782),(36,13.523,-11.275,0,.942),
        (35,14.531,-11.112,21,1.017),(53,14.01,-11.231,54,.965),
        (53,15.283,-10.615,84,.791),(41,15.116,-9.941,56,.973),
        (48,15.569,-7.62,9,.785),(27,15.369,-8.675,114,.923),
        (37,14.715,-9.001,67,.915),(57,14.191,-8.135,92,.878),
        (87,14.164,-9.576,36,.716),(49,14.28,-10.265,58,.939),
        (41,13.423,-6.798,0,.894),(97,12.785,-6.631,119,1.04),
        (27,12.128,-6.246,61,.804),(49,11.92,-7.027,34,.914),
        (53,11.482,-6.114,56,1.063),(87,11.364,-7.398,44,1.181),
        (66,10.973,-7.496,67,.75),(57,10.266,-7.12,38,.952),
        (41,9.36,-6.851,113,.813),(97,9.849,-6.248,56,.787),
        (36,8.659,-6.63,86,.677),(57,8.44,-6.884,31,.873),
        (41,7.423,-5.491,26,.953),(49,7.22,-6.681,82,.801),
        (37,6.626,-5.809,-143,.63),(43,6.591,-6.644,-25,.939),
        (43,6.899,-6.422,121,.804),(41,5.187,-5.252,35,.795)):
        plant_at(index,u,v,angle,factor)
    # Cultivars closest to the house give way to woodland species around
    # the rear apron and finally the wild broadleaves of the lower swale.
    for index,u,v,angle,factor,r in (
        (9,15.163,-1.211,127,.787,.114),
        (19,15.672,-18.991,21,.96,.19),
        (9,-10.759,1.963,-117,1.12,.131),
        (13,-12.397,10.971,117,1.17,.413),
        (24,-18.532,6.17,18,1.017,.213),
        (11,-19.16,3.082,116,.936,.188),
        (11,-21.411,4.812,69,.779,.166),
        (11,6.281,26.874,25,1.076,.231),
        (13,14.81,24.858,-112,1.219,.432),
        (11,15.556,17.942,171,1.111,.262),
        (12,-12.736,-3.11,41,.962,.179)):
        plant_at(index,u,v,angle,factor,False,r)
    for index,u,v,theta,s in (
        (41,-2.346,-2.574,-71,.632),(41,-3.19,-3.218,62,.73),
        (48,-4.652,-1.51,81,.924),(48,-4.921,-2.312,22,.735),
        (27,-4.795,-4.592,18,.825),(37,-3.951,-5.623,-34,.897),
        (36,-5.79,-7.159,130,.917),(49,-5.67,-7.858,-119,.896),
        (41,-4.71,-7.943,48,.964),(97,-4.383,-8.777,-65,.822),
        (53,-3.79,-9.681,18,.981),(53,-3.57,-10.154,89,.781),
        (57,-2.647,-10.29,91,.845),(27,-5.449,-11.313,176,.767),
        (36,-5.26,-12.886,-113,.933),(37,-3.772,-13.581,29,.877),
        (97,-4.52,-15.493,-46,1.052),(43,-3.48,-15.258,93,.931),
        (43,-3.292,-15.813,-16,.693),(87,-3.025,-17.118,121,.985),
        (41,3.278,-14.521,65,.953),(53,4.531,-14.934,46,.914),
        (49,2.932,-15.747,91,.859),(97,5.296,-16.05,47,.864),
        (48,10.274,-14.421,62,.872),(27,13.276,-14.689,52,.747),
        (37,14.982,-14.243,144,.937),(36,16.622,-13.235,-22,1.091)):
        plant_at(index,u,v,theta,s,False)
    # Dense short clumps along defined root runs. Inside a larger patch there
    # are bare pockets for picking, runoff and roots. Keep paths legible.
    rng=random.Random('The blue bridle path')
    for u,v,ru,rv,number in [
        (5.642,-10.567,1.143,.69,38),(7.382,-10.816,1.6,.723,54),
        (8.68,-11.025,.826,1.063,35),(9.81,-12.483,.77,.365,19),
        (11.741,-10.978,.832,.876,45),(13.938,-10.82,1.596,.764,67),
        (14.52,-9.433,1.31,.522,28),(15.238,-8.157,.49,.716,24),
        (12.69,-7.067,1.617,.717,42),(10.853,-6.831,1.122,1.216,58),
        (8.11,-6.859,1.26,.637,42),(5.604,-6.194,1.029,.806,35)]:
        for j in range(number):
            a=rng.random()*6.28318
            r=rng.random()**.543
            e=u+r*ru*cos(a)
            n=v+r*rv*sin(a)
            h,wear,roots=furrows(e,n)
            if wear>.64 or roots>.883 or (9.18<e<10.96 and -12.38<n<-11.043):continue
            choice=81 if j%7==0 else 87 if j%13==0 else 0
            s=rng.uniform(.38,.82)*(1-.55*wear)
            if choice:
                plant_at(choice,e,n,rng.uniform(-180,180),s)
            else:
                i,k=pos(x,z,yaw,e,n)
                prop("LightGrass",i,y+h-.013,k,yaw+rng.uniform(-180,180),s*.61,65)

def herbarium():
    beds=Planting()
    nursery(beds)
    beds.save()
