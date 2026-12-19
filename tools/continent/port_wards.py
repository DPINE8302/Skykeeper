"""Bellwake's streets above and behind the working quay.

The coordinates refer to front doors. The trade under the vaults and the
residential promenade above them share a footprint but have separate access.
"""
from arcades import *
from terraces import types
from relief import shelf,incline

# Segments of the port's stone balcony, at the original shore datum. The two
# short facets turn the corner on either side of the fleet's repair stairs.
sea=365.74
gallery=sea+7.4
fronts=[
    ('Fish',-2994,542,0,5,8.31,7.4,12),
    ('Custom',-2941,544,0,9,7.96,7.4,12),
    ('Rope',-3047,331,-90,10,7.61,7.4,9),
    ('Sail',-3048,409,-90,2,7.52,7.4,9),
    ('Pitch',-3044.6,446,-69,4,7.92,7.4,10),
    ('Keel',-3022,491.2,-45,4,8.09,7.4,11),
]

# The two streets fork at the landing. After the Fracture the lower road
# still links the baths to the arcade, above it the post takes the school road.
bathway=[(-3144,370,560),(-3127,370,570),(-3106,370,575),(-3087,371,576),
         (-3068,374,571),(-3052,376,563),(-3030,375,560),(-2999,373,564),
         (-2978,373,570),(-2947,373,573)]
west=[(-3144,370,560),(-3127,370,570),(-3107,370,577),(-3088,371,583),
      (-3073,372,584),(-3059,373,589),(-3040,374,597),(-3022,374,602),
      (-3008,374,604),(-2990,373,599),(-2972,373,595),(-2947,373,597)]
east=[(-2947,373,597),(-2930,373,599),(-2912,373,598),(-2908,373,601),(-2907,373,615),
      (-2906.5,377,630),(-2907,378,641),(-2902,378,652),(-2886,378,655),
      (-2863,376,650),(-2844,375,649)]
loom=[(-3077,365.65,432),(-3070,366,424),(-3066,373,404),(-3066,373,392),
      (-3065,373,355),(-3067,373,334),(-3068,366,313)]
wheel=[(-3013,365.74,487),(-3024,365.8,479),(-3030,367,481),(-3047,373,493),
       (-3047,374,506),(-3034,373,524),(-3012,373,543),(-3001,373,550),
       (-2996,373,564)]
hill=[(-3062,373,588),(-3070,375,599),(-3064,379,614),(-3054,381.8,621),
      (-3035,381.8,631),(-3020,386.4,644),(-3027,386.4,662),(-3041,383,673)]
spire=[(-2990,373,599),(-2985,373,612),(-2986,378,629),(-2987,382,640),
       (-2998,386,651),(-3014,386.4,649),(-3020,386.4,644)]
school=[(-2887,378,655),(-2897,384,665),(-2912,390,673),(-2929,395,680),
        (-2942,396,682),(-2965,396,688),(-2987,394,690)]
streets=[
    ('B4-Baths',bathway,5.1),('B4-B3',west,5.8),('B3-B6',east,5.4),
    ('B2-Roof',loom,4.5),('B3-West',wheel,5.1),('B3-Steps',hill,3.9),
    ('B3-Timer',spire,3.8),('B3-School',school,4.6),
    ('B3-Chart',[(-3045,374,494),(-3065,374.8,481),(-3075,374.8,459),
                 (-3085,367,432)],4.8),
    ('B2-Court',[(-3118,367,349),(-3100,367,349),(-3094,373,365),(-3080,373,371),
                 (-3065,373,373)],4.1),
    ('B3-Rise',[(-3010,373,544),(-3032,373,541),(-3050,376,552),(-3052,376,563)],4),
    ('B3-Fisher',[(-2947,373,565),(-2915,373,565),(-2893,373,564),(-2875,373,561)],4),
    ('B1-Haul',[(-3056,367,288),(-3050,366,306),(-3068,366,313),(-3093,367,310)],4.6),
    ('B3-Lamp',[(-2958,373,572),(-2988,373,575),(-2993,373,590),(-2990,373,599)],4),
]
# Each row is (use, source, x, z, yaw in degrees, footprint scale). Named
# rooms need a clear approach, so neighbouring roofs have independent eaves.
# Deck houses rest on built vaults; stamping terrain here would bury the market.
balconies=[
    ('B3','Fish',[
        ('Pilots bakery','Baker',-2986.7,546.1,1,.99),
        ('Net menders','Guest',-2972.7,546.6,-4,.95),
        ('Seamarks','Baker',-2959.4,546,0,.921)]),
    ('B3','Custom',[
        ('Tariff register','Record',-2934.2,548.45,0,1),
        ('Sundry goods','Porter',-2921.35,549.4,1,1),
        ('Storm watch','Watcher',-2906.4,548.3,-5,.96),
        ('Customs quarters','Guest',-2894.4,548.8,0,1),
        ('The west wind','Sage',-2876.15,548.13,1,1)]),
    ('B2','Rope',[
        ('Salvage watch','Watcher',-3051.32,337.5,-90,.93),
        ('Line walkers','Guest',-3052.12,351,-93,.99),
        ('The copper pot','Baker',-3051.2,365,-90,1),
        ('Marine store','Porter',-3052.2,382,-87,1.03),
        ('Coopers house','Press',-3051.45,396,-90,1.06)]),
    ('B2','Sail',[('Sail makers','Guest',-3052.45,416.5,-90,.92)]),
    ('B2','Pitch',[
        ('Foreman','Guest',-3046.32,455.3,-69,.95),
        ('Brasswright','Porter',-3041.18,469.65,-69,1.02)]),
    ('B3','Keel',[
        ('Beacon keepers','Porter',-3019.2,499.9,-45,1.02),
        ('The Blue Pennant','VillageMarket',-3008.37,510.84,-45,1)]),
]
# Shore elevation here is the grade, measured at the threshold.
lots=[
    ('B1',367,[
        ('West pier cottages','FarmHome',-3078,266,91,.98),
        ('Sail loft yard','Workshop',-3076,296,139,1),
        ('Tar and flax','Sage',-3090,325,-165,.96)]),
    ('B2',367,[
        ('Master rigger','Guest',-3126,333,90,.93),
        ('Cable clerk','Press',-3129,349,90,1),
        ('Lamp maker','Workshop',-3109,366,-90,.97),
        ('Repair plan registry','Porter',-3109,384,-90,1.04),
        ('Salvage store','Warehouse',-3108,420,-90,1),
        ('Mast room','Keel',-3095,425,180,.83)]),
    ('B2',373,[
        ('Coppersmith','Guest',-3073,341,-77,1.05),
        ('Weighers','Press',-3070,355,-90,.89),
        ('Cordage merchant','LanternHome',-3075,383,-88,.97),
        ('Rope inspector','Guest',-3072,397,-92,.93),
        ('Tide tender','Watcher',-3085,390,8,.91)]),
    ('B2',374.8,[
        ('Salvagers rest','LakeInn',-3086,455,-107,1.06),
        ('The sail school','Record',-3080,471,-73,1.07),
        ('The sailmaster','Guest',-3072,485,-54,1.1),
    ]),
    ('B2',373,[('The saw sheds','Workshop',-3064,464,102,.89)]),
    ('B4',370,[
        ('Small traders court','Arcade',-3152,573,15,1.08),
        ('Salters exchange','VillageMarket',-3133,605,13,1.11),
        ('Spice store','Workshop',-3104,588,18,1.06),
        ('The salmon pink','Guest',-3157,596,22,1.11),
        ('Makers hall','Porter',-3175,578,12,1.05),
        ('Net loft','Press',-3163,506,183,1.03)]),
    ('B4',371,[
        ('Stevedores','Guest',-3092,566,-143,.86),
        ('Hops house','FarmHome',-3093,542,-83,.87),
        ('Kettle market','VillageMarket',-3084,554,-62,.97),
        ('Barge clerk','Watcher',-3093,527,-75,.94)]),
    ('B4',376,[
        ('Split mast lodge','LakeInn',-3062,559,146,.85),
        ('Warehouse accounts','Guest',-3053,575,14,.99),
        ('Harbour lodge','Press',-3040,574,31,.96),
        ('Coopers lane','Watcher',-3066,543,-28,1),
        ('Foresters','Guest',-3062,529,-22,.97),
        ('Guild quarters','LanternHome',-3061,510,-35,1.05)]),
    ('B3',373,[
        ('The moon jar','Apothecary',-3038,530,-39,.92),
        ('Dyers rooms','Watcher',-3017,547,-35,.9),
        ('Heralds','Guest',-3003,534,-47,.89),
        ('The covered market','VillageMarket',-2978,580,-15,1.07),
        ('Bath fountain','WashCourt',-2995,610,0,.82),
        ('Chapel of weights','Record',-2869,606,12,.94),
        ('Couriers','Guest',-2927,575,176,.96),
        ('Spice readers','Press',-2915,575,180,.95),
        ('Dusk watch','Watcher',-2896,575,-170,.94),
        ('Pilots quarters','LanternHome',-2886,602,-10,1),
        ('Mast signals','Guest',-2898,604,-9,.91)]),
    ('B3',381.8,[
        ('Bell founders','Guest',-3059,626,-38,1.02),
        ('Bronze worker','Workshop',-3048,631,-38,.95),
        ('Stair rental','Watcher',-3046,615,151,.92),
        ('Flax dyers','Press',-3030,622,146,1.03)]),
    ('B3',386.4,[
        ('Wind rose','Guest',-3038,649,-63,.97),
        ('Tide callers','Watcher',-3017,658,-7,1),
        ('High kitchen','Baker',-3004,662,-16,.94)]),
    ('B3',390,[
        ('Foundry steward','Press',-2909,680,22,.98),
        ('Keel pilot','LanternHome',-2896,676,10,1),
        ('Letter keeper','Guest',-2882,670,18,1.17),
        ('High watch','Watcher',-2867,669,13,1.09)]),
    ('B3',396,[
        ('Horizon watch','Guest',-2970,699,17,1.07),
        ('The rosemary room','Sage',-2952,694,23,1),
        ('Old dispatch house','Watcher',-2935,691,11,1.06)]),
]

# Sources outside the street kit. Width, full depth and local front threshold.
custom={
    'FarmHome':(9.3,8,-4.4),'Workshop':(10.1,8.76,-4.98),
    'LanternHome':(10.1,8.54,-4.77),'LakeInn':(10.1,8.82,-4.93),
    'Apothecary':(10.1,9.77,-6.02),'VillageMarket':(9.42,7.52,-3.73),
    'WashCourt':(7.52,5.11,-2.71),'Warehouse':(17.9,15.8,-8.01),
    'Keel':(15.6,23.4,-7.34),'Arcade':(16.04,8.08,-4.01),
}
def dims(model):
    if model in custom:return custom[model]
    return *types[model][:2],0

def grade():
    for path in (loom,wheel,hill,spire,east,bathway,west,school):
        incline(path,3.5,4)
    for _,y,rows in lots:
        for _,model,x,z,a,s in rows:
            w,d,_=dims(model)
            u,v=pos(x,z,a,0,(d*.5-.1)*s)
            shelf(u,v,y,w*s*.5+2.5,d*s*.5+2.5,3.8,a)
    # Keep the surveyed thresholds of the bath, signal school, timekeeper
    # and front of the bell clear of the higher garden terraces.
    for k in ('B-16','B-10','B-11','B-02','B-03','B-05'):
        b=plans[k]
        shelf(*b['centre'],b['y'],b['width']/2+2,b['depth']/2+2,4,b['yawIn'])
    shelf(-2947,636,373,33,34,4)
    for _,x,z,a,n,p,h,d in fronts:
        u,v=pos(x,z,a,n*p*.5,d+12.5)
        shelf(u,v,373,n*p*.5+.3,5.3,4,a)
    # Last cut is the lower storey of each arcade. Allow room behind the
    # pillars to keep stone, plaster and timber out of the hillside.
    for _,x,z,a,n,p,h,d in fronts:
        u,v=pos(x,z,a,n*p*.5,d*.5-2)
        shelf(u,v,sea-.25,n*p*.5+1,d*.5+3,2,a)
    for key,path,width in streets:
        incline(path,width*.54,2.22)
    incline([(-2947,365.52,529),(-2947,365.52,539),(-2947,372.98,558),(-2947,373,579)],5.12,2)

def pave():
    # The original navigation survey pre-dates the bell repositioning. The
    # west road ends at the square and the east road continues to the pass.
    tail=[p for p in links['B3-B6'] if p[0]>east[-1][0]+1]
    for key,path,width in streets:
        roads=[point(x,z,.05) for x,_,z in resample(path,2.8)]
        if key=='B3-B6':roads+=tail
        links[key]=roads
        road([(x,z) for x,y,z in roads],round(width),239)
    for key,path,width in [('B2-Roof',loom[:4],4),('B3-West',wheel[:5],4.55),
                            ('B3-School',school,4.25),('B3-Timer',spire[1:6],3.7)]:
        full=links[key]
        raised(key,path,width,stairs=True,rail=False)
        links[key]=full

def settle():
    for group,court in ((lots,False),(balconies,True)):
        for site,lot,rows in group:
            for title,model,x,z,a,s in rows:
                w,d,step=dims(model)
                u,v=pos(x,z,a,0,-step*s)
                y=gallery+.012 if court else lot+.063
                key='Haven-'+title.replace(' ','-')
                place(key,model,site,title,(u,y,v),a,(x,y+.04,z),s,max(w,d)*s+1)
                if not court:
                    u,v=pos(x,z,a,0,-3.14)
                    road([(u,v),(x,z)],3)

def backfill(f,n,pitch,h,d):
    # The lower street is carved into the hill. Extend the promenade all the
    # way to the high contour and retain the fill behind the vaulted shops.
    w=n*pitch
    f.box(w/2,h*.5-.89,d+4.47,w+1.03,h+.98,7.65,sand)
    f.box(w/2,h-.21,d+4.54,w+1.18,.42,7.24,milk)
    for i in range(n):
        x=pitch*(i+.5)
        # Old tide doors, a stone drain course and a clerestory vent. Some
        # warehouses have been secured with boards since trade fell away.
        f.box(x,1.765,d+.55,2.97,3.52,.29,ink)
        f.box(x,.24,d+.347,3.62,.466,.47,basalt)
        for j in range(11):
            f.box(x+(j-5)*.235,1.837,d+.383,.217,3.073,.16,
                  tone(teal if i%3 else cedar,f.rng.uniform(.61,.96)),False)
        for sign in (-1,1):
            f.box(x+sign*1.53,1.73,d+.315,.342,3.48,.45,milk)
            f.box(x+sign*.612,1.57,d+.24,.09,.235,.126,gold,False)
        for y in (.78,2.815):f.box(x,y,d+.26,2.69,.107,.145,oak,False)
        if i%3==0:
            f.beam((x-1.45,.66,d+.134),(x+1.453,2.555,d+.134),.14,.221,cedar)
        f.box(x,3.58,d+.33,3.66,.33,.72,milk)
        f.box(x,4.37,d+.543,2.08,.91,.245,ink,False)
        for j in range(7):f.box(x+(j-3)*.265,4.37,d+.37,.054,.93,.13,cedar,False)
        f.box(x,4.864,d+.404,2.66,.188,.59,sand,False)
