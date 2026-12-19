"""Street trees, domestic gardens and the small signs of a working port."""
from port_terraces import *
from port_wards import dims

# These plantings belong to named places. A few older trees have outgrown
# the roofs, new ones follow the repaired alleys and the high pass stairs.
avenues={
 'Rope':[
    (-3081,306,1.23),(-3079,319,.97),(-3110,341,1.44),(-3095,353,1.21),
    (-3086,357,.97),(-3078,365,1.47),(-3081,366,1.17),(-3093,381,1.65),
    (-3095,386,1.31),(-3072,404,1.29),(-3105,404,1.29),(-3102,399,1.04),
    (-3129,384,1.47),(-3133,379,1.14),(-3135,416,.89)],
 'Slip':[
    (-3088,447,1.45),(-3087,444,1.02),(-3099,451,1.24),(-3100,483,1.49),
    (-3094,490,.86),(-3097,490,1.08),(-3078,496,1.52),(-3070,500,1.27),
    (-3056,500,1.24),(-3052,464,1.48),(-3054,471,.93),(-3057,477,1.22),
    (-3050,526,1.32),(-3043,520,1.4),(-3045,518,.98),(-3040,550,1.28)],
 'Market':[
    (-3148,492,1.18),(-3154,491,1.24),(-3174,517,1.46),(-3178,523,1.12),
    (-3167,563,1.37),(-3140,593,1.04),(-3148,592,1.21),(-3120,600,1.43),
    (-3116,598,1.08),(-3095,590,1.24),(-3096,597,1.46),(-3080,566,1.28),
    (-3073,534,1.48),(-3071,531,.95),(-3086,516,1.3),(-3077,552,1.14),
    (-3098,519,1.63),(-3102,506,1.52)],
 'Bath':[
    (-3072,601,1.14),(-3054,608,1.1),(-3057,613,.87),(-3038,605,1.46),
    (-3024,609,1.34),(-3018,613,1.49),(-3013,617,1.23),(-3002,542,1.3),
    (-3033,573,1.16),(-3038,587,.96),(-3001,573,1.41),(-3005,558,1.09),
    (-2980,560,1.43),(-2982,561,.94),(-2961,578,1.44),(-2966,580,.87)],
 'School':[
    (-2926,585,1.18),(-2918,584,.99),(-2906,569,1.22),(-2887,572,1.27),
    (-2875,570,1.06),(-2896,598,1.25),(-2877,602,1.02),(-2863,599,1.47),
    (-2899,619,1.31),(-2885,619,.94),(-2876,629,1.48),(-2873,637,1.08),
    (-2858,660,1.32),(-2872,664,1.46),(-2904,664,1.11),(-2922,689,1.3)],
 'Belfry':[
    (-2974,603,1.74),(-2978,607,1.13),(-2980,620,1.48),(-2959,603,1.16),
    (-2934,603,1.02),(-2923,606,1.68),(-2919,610,1.08),(-2915,613,1.4),
    (-2911,622,1.26),(-2985,653,1.22),(-2988,662,1.31),(-2989,668,1.36),
    (-3019,637,1.15),(-3015,641,1.27),(-3042,660,1.24),(-3047,652,1.32),
    (-3058,644,1.65),(-2981,694,1.49),(-2958,705,1.53),(-2944,702,1.28)]
}
copse=[
    ('SunOlive',-3078,319,1.32),('BellOak',-3133,362,1.31),('RibbonFig',-3099,371,1.03),
    ('OrchardGold',-3072,367,1.29),('SunOlive',-3083,448,1.18),('RibbonFig',-3098,467,1.06),
    ('ArchLinden',-3088,501,1.21),('SunOlive',-3078,516,1.38),('SaffronMaple',-3053,515,1.34),
    ('BellOak',-3059,598,1.12),('SunOlive',-3068,574,1.26),('OrchardGold',-3056,549,1.21),
    ('SunOlive',-3041,567,.91),('SaffronMaple',-3086,592,1.34),('BellOak',-3109,611,1.56),
    ('SunOlive',-2995,588,1.11),('PetalCrown',-2963,587,.927),('SunOlive',-2968,566,1.07),
    ('RibbonFig',-2919,605,1.1),('SunOlive',-2881,568,1.18),('SaffronMaple',-2863,625,1.6),
    ('BellOak',-2926,705,1.42),('PetalCrown',-3026,677,1.22),('ArchLinden',-3067,652,1.23),
    ('SunOlive',-3127,549,1.13),('SunOlive',-3148,540,1.28),('BellOak',-3194,593,1.49),
    ('SaffronMaple',-3154,616,1.44),('PetalCrown',-3118,489,1.35),('BellOak',-3187,446,1.06)
]

def grove():
    f=Fabric('Harbour-groves')
    for name,x,z,s in [('SunCypress',*p)for row in avenues.values()for p in row]+copse:
        y=height(x,z)
        f.frame(x,y,z,f.rng.uniform(-180,180))
        item(f,name,0,-.059,0,0,s,582,False)
        f.box(0,.876,0,.35*s,2.47,.35*s,None)
        if name!='SunCypress':
            for j in range(5):
                xx=x+1.21*sin(1.241*j);zz=z+.941*cos(1.241*j)
                plant(('MoorsongLavender','DawnDaisy','LanternHydrangea','Sunberry','Goldseed')[j],
                      xx,zz,j*87,.784+.43*f.rng.random(),137)
    # An old iron and stone wellhead at the turn into the toll yard.
    f.frame(-2963.21,373,591.32,12)
    f.lathe(0,0,[(-.121,1.376),(.165,1.394),(.237,1.128),(.847,1.05),(.883,1.203),
                  (1.057,1.21),(1.057,.922),(.18,.922)],ash,18,True)
    f.lathe(0,0,[(.502,.95),(.503,.002)],water,24)
    for sign in (-1,1):
        f.box(sign,1.79,0,.161,2.583,.189,wood)
        f.beam((sign,2.241,0),(sign*.478,3.,0),.108,.158,cedar)
    f.box(0,3.02,0,2.591,.171,.257,wood)
    taper(f,(-1.2,2,0),(1.44,2,0),.131,cedar,n=12)
    f.box(1.389,1.741,0,.152,.53,.128,iron)
    taper(f,(1.37,1.52,0),(1.7,1.52,0),.074,wood)
    item(f,'CoopersTub',0,.688,0,14,.864)
    rope(f,(0,1.115,0),(0,1.99,0),0,.063)
    finish_block(f,'B3',-3017,370,499,255)

def ledges():
    # Roof gardens can be crossed from end to end through the clear strip
    # between the arcades' parapets and the shaded doors.
    f=Fabric('Ward-balconies')
    for side,x,z,a,s in [
        ('OrchardGold',-2979.72,544.04,0,.899),('SunCypress',-2966,544.81,0,1.221),
        ('SunCypress',-2927,546.217,0,.989),('OrchardGold',-2914.2,546.47,0,.93),
        ('SunCypress',-2885.6,546.43,0,1.17),
        ('OrchardGold',-3049.3,344,-90,.82),('SunCypress',-3049.3,357.77,-90,1.12),
        ('SunCypress',-3049.28,373.57,-90,.96),('OrchardGold',-3049.21,404,-90,.921),
        ('SunCypress',-3046.4,451.2,-69,.883),('OrchardGold',-3040.1,462.83,-69,.915),
        ('SunCypress',-3021.41,495.24,-45,1.137)]:
        f.frame(x,gallery,z,a)
        planted(f,0,0,0,side,s)
    for group,court in ((lots,False),(balconies,True)):
        for _,lot,rows in group:
            for title,model,x,z,a,s in rows:
                if model not in types:continue
                w,d,levels,base,shutter,shop,style,flat=types[model]
                y=gallery+.012 if court else lot+.063
                f.frame(x,y,z,a)
                if court or shop:
                    item(f,'FlowerCoffer',-w*.377*s,-.023,-.611*s,27,.929,108)
                    item(f,'TeaRose' if shop else 'ThimbleBox',-w*.377*s,.604,-.611*s,4,.983,109,False)
                    if shop:item(f,'CorbelLamp',w*.41*s,1.62*s,-.075*s,0,.882,132,False)
                if style=='sun' and levels>=2:
                    # Aged vines rooted in the sill of the western balcony.
                    item(f,'BellwallIvy',-w*.372*s,3.781*s,-1.409*s,0,1.27,170,False)
                    item(f,'Wisteria',-w*.227*s,3.728*s,-1.413*s,0,1.014,166,False)
                    if court:
                        item(f,'TideEnsign',w*.296*s,5.974*s,-.522*s,0,.84,184,False)
                        f.box(w*.296*s,5.989*s,-.268*s,.13,.099,.522*s,wood,False)
                if flat:
                    # The storm terraces were converted to small lookout gardens.
                    item(f,'HarborPennant',w*.266*s,(levels*3.62+.281)*s,d*.634*s,-8,s,302,False)
                    for j in range(3):
                        item(f,'ThimbleBox',(-w*.365+j*1.032)*s,(levels*3.62+.257)*s,.729*s,
                             j*110,1.053*s,160,False)
                if title in ('Dusk watch','Couriers','Spice readers','Seamarks','The copper pot','Warehouse accounts','Harbour lodge'):
                    # Half-dried fabric still hangs between the rear shutters.
                    for k in (-1,1):f.beam((k*w*.37*s,4.042*s,d*s),(k*w*.37*s,4.042*s,d*s+.945),.127,.134,cedar)
                    rope(f,(-w*.37*s,4.041*s,d*s+.905),(w*.37*s,4.041*s,d*s+.905),.243,.042,tar)
                    dyes=[canvas,redpaint,blue,pearl,greenpaint]
                    f.rng.shuffle(dyes)
                    for j,c in enumerate(dyes):
                        u=(j-2)*w*.12*s
                        t=.5+(j-2)*.12/.74
                        h=4.041*s-.243*4*t*(1-t)
                        v=d*s+.905
                        drop=f.rng.uniform(.743,1.392)
                        f.face([(u-.431,h,v),(u+.431,h,v),(u+.4,h-drop,v+.114),(u-.361,h-drop,v+.217)],c,False)
    finish_block(f,'B3',-3017,375,499,255)

def gardens():
    grove()
    ledges()
