"""Stonework that carries Bellwake's streets across the older shoreline."""
from port_exchange import *
from relief import patch,fade,incline

def finish_block(f,site,x,y,z,radius):
    # Work directly with survey coordinates where the stonework has to meet
    # several existing buildings. Keep the mesh local to preserve precision.
    f.polys=[(tuple((u-x,v-y,w-z) for u,v,w in poly),c,b)for poly,c,b in f.polys]
    district(f,x,y,z,radius,site)

def cut():
    # Take the ledge on the east end of the old repairing slip back to its
    # retaining wall. This opens the public diagonal up to the fish arcade.
    u,v,h,_=patch(-2974,529,32,24)
    amount=fade((u+23.1)/3.4)*fade((22.12-u)/3.4)*fade((v+16.2)/4)*fade((16-v)/2)
    h[:]-=amount*np.maximum(0,h-sea+.259)
    # Leave the market steps and the entrance to the building yard clear
    # from post to post. The slope starts behind the new abutments.
    incline([(-2953.8,365.48,529),(-2953.8,365.47,546)],2.67,1.68)
    incline([(-3080,366.4,432),(-3063,365.54,432),(-3036,365.48,432)],5.39,1.69)
    incline([(-2877,372.96,580),(-2867,365.92,575),(-2864,365.92,568)],4.7,1.55)

def bridge():
    f=Fabric('Rigging-gallery')
    # One wide, clear span over the shipyard road, one over the hauliers'
    # lane. A carpenter's gallery bridges the two roof streets.
    f.frame(-3049.86,sea,427.19,-90)
    portico(f,2,9.61,7.4,5.8,True,'harbour',True)
    balcony(f,.3,9.25,7.4,5.87)
    balcony(f,9.96,18.93,7.4,5.87)
    for x,d in [(-1.418,3.225),(21.073,4.09)]:
        f.box(x,7.088,2.915,d,.582,6.32,milk)
        f.box(x,3.212,2.915,d-.38,7.3,5.85,sand)
        balcony(f,x-d/2,x+d/2,7.397,.063)
        balcony(f,x-d/2,x+d/2,7.397,5.75)
    for i in (0,9.61,19.22):
        for k in (-1,0,1):
            item(f,'Wisteria' if k else 'BellwallIvy',i+k*.812,7.57,-1.145,0,1.63-.3*k,168,False)
        f.box(i,1.635,5.91,1.262,3.29,.775,sand)
    for i in (4.82,14.41):
        f.box(i,6.91,2.883,.217,.92,.197,oak,False)
        item(f,'MeridianLamp',i,6.498,2.883,0,1.91,180,False)
    for x in (-3047,-3054,-3061,-3068,-3076,-3086):
        for z in (427,437):clear.append(vec(x,0,z))
    finish_block(f,'B2',-3053,sea,437,26)

def bank(f,x,y,z,a,length,h,depth,n,style='arches',balustrade=True):
    # Local X is the run of the retaining wall. A blind arcade, smaller
    # re-used keystones and a line of tie rods hold the uphill courses.
    f.frame(x,y,z,a)
    pitch=length/n
    f.box(length*.5,h*.5-.984,depth*.5,length+.211,h+1.357,depth,sand)
    f.box(length*.5,h-.183,depth*.5,length+.296,.356,depth+.482,milk)
    f.box(length*.5,h-.62,-.166,length+.321,.179,.462,ash,False)
    f.box(length*.5,.391,-.174,length+.129,.829,.371,basalt)
    for j in range(n+1):
        u=j*pitch
        f.box(u,h*.5-.19,-.116,.542,h+.3,.819,ash,True)
        f.box(u,.706,-.319,.987,1.412,.77,sand)
        f.box(u,1.478,-.319,1.037,.208,.877,milk)
        f.box(u,h-.541,-.261,.823,.711,.902,milk,False)
        for v in (h-1.64,2.07):
            if v>=h-.74:continue
            f.box(u,v,-.562,.437,.459,.121,oak,False)
            disc(f,u,v,-.637,.078,bronze_color,.046,8)
        if balustrade:
            f.box(u,h+.516,.02,.648,1.193,.664,sand)
            f.box(u,h+1.138,.011,.85,.164,.832,milk,False)
            if j%3==1:f.lamp(u,h+1.22,.007,1.07)
            if j<n:balcony(f,u+.252,u+pitch-.252,h,-.07,1.041)
        if j==n:break
        if style=='arches':
            rr=min(pitch*.366,h*.43)
            spring=h-rr-1.528
            f.arc(u+pitch*.5,spring,-.152,rr,.413,.62,ash,13)
            for side in [-1,1]:
                p=u+pitch*.5+side*(rr+.204)
                f.box(p,spring*.5,-.199,.482,spring,.591,milk,True)
                f.box(p,spring-.093,-.156,.754,.251,.824,ash,True)
            if j%3==0:
                sundisk(f,u+pitch*.5,spring+.423,-.063,min(rr*.641,1.263))
            else:
                f.box(u+pitch*.5,1.392,-.037,rr*1.341,1.21,.122,ink,False)
                for i in range(-4,5):
                    f.box(u+pitch*.5+i*.138*rr,1.392,-.159,.089,1.254,.161,iron,False)
                f.box(u+pitch*.5,2.079,-.123,rr*1.509,.234,.352,chalk,False)
        if j%3!=1:
            for i in range(3):
                item(f,'BellwallIvy' if i!=1 else 'Wisteria',u+.868+i*.843,h+.205,-.548,0,
                     (1.381,1.951,1.539)[i],205,False)

bronze_color='#a76e3b'

def fish_corner():
    f=Fabric('Orchard-cistern')
    # The old cistern now supplies drinking troughs for the market.
    bank(f,-2994.65,sea,518.1,-90,23.91,7.4,6.07,3)
    for u in (4.04,11.956):
        f.box(u,.293,-1.23,4.488,.664,1.796,sand)
        f.box(u,.676,-1.219,4.61,.207,1.974,milk)
        f.box(u,.781,-1.241,4.298,.033,1.578,water if u<5 else green,False)
        if u<5:
            f.box(u,1.603,-.443,.187,.211,.833,gold,False)
            f.box(u,1.198,-.869,.06,.811,.068,water,False)
        else:
            for j in range(8):
                item(f,'LanternHydrangea' if j%2 else 'TeaRose',u+(j-3.5)*.529,.794,-1.17-.256*sin(j),j*42,1.191,130,False)
    planted(f,19.715,.04,-1.679,'SunCypress',1.037)
    planted(f,16.318,7.428,1.275,'SunCypress',1.282)
    f.frame(-2994.634,sea,518.06,-49)
    # Closed return between the two walls, where the cliff changes direction.
    f.box(-3.124,3.14,2,6.917,7.96,4.48,sand)
    f.box(-3.1,7.209,2,7.146,.361,4.536,milk)
    balcony(f,-6.52,-.13,7.391,-.131)
    f.box(-3.211,3.75,-.297,2.451,4.246,.16,cobalt,False)
    sundisk(f,-3.211,3.792,-.433,1.08)
    for u in (-5.351,-.849):planted(f,u,.032,-1.182,'OrchardGold',.991)
    for x in range(-2999,-2950,4):
        for z in range(517,545,4):clear.append(vec(x,0,z))
    finish_block(f,'B3',-2992,sea,531,33)

def yards():
    f=Fabric('Loft-retainers')
    # Protect the flat work bay and support the high south end of the ropewalk.
    bank(f,-3078.563,366.163,437.381,0,18.03,6.912,7.89,3)
    bank(f,-3056.817,365.813,426.96,180,8.4,7.286,6.883,1)
    bank(f,-3101.704,366.951,438.623,-5,12.609,6.574,5.663,2)
    # This return protects the navigators' slate and the school road.
    bank(f,-2877.7,365.8,583.88,28,16.061,6.935,4.76,2)
    finish_block(f,'B2',-2985,367,498,180)

def high_wall():
    f=Fabric('Last-landing')
    # Behind the campanile the old city's tiers carry the pass road. The
    # top street runs out at the back of the high kitchen and the school.
    bank(f,-2979.03,373,668.79,0,17.248,19.78,6.965,3)
    bank(f,-2961.77,373,669.736,0,29.78,23.113,6.524,5,'wall')
    bank(f,-2931.99,373,668.889,0,16.73,17.082,5.51,3)
    for x,z,h in [(-2978.65,625.38,9.09),(-2978.65,640.94,14.052),(-2978.65,656.493,16.911)]:
        bank(f,x,373,z,-90,15.508,h,4.09,2)
    bank(f,-2915.538,373,669.5,90,21.04,16.43,4.218,3)
    for u in range(4):
        x=-2979.31+u*5.545
        f.frame(x,373,668.97,0)
        for k in (0,1):
            f.box(.817,6.317+k*5.237,-.413,.911,1.414,.918,ash)
            f.lamp(.817,7.025+k*5.237,-.42,1.46)
    finish_block(f,'B3',-2946,381,652,68)
    f=Fabric('Scholars-ledge')
    bank(f,-3052.21,373.986,599.181,-13,23.29,7.912,6.741,4)
    finish_block(f,'B4',-3048,374,599,39)

def terraces():
    bridge()
    fish_corner()
    yards()
    high_wall()
