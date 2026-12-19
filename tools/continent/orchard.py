"""The warm threshold to Lantern Isle, fitted to the existing L1 survey."""
from world import *
from flags import Craft,fieldstones,drainage

def bake_lane():
    for level in range(3):
        f=Craft('OrchardLane')
        fieldstones(f,level);drainage(f,level)
        f.save(level=level)

def orchard(mask):
    x,y,z,yaw=real('L-02')
    # Preserve the surviving scion quest, arrival transform and room register.
    cottage=entries['L-02']
    cottage.update(model='Hearth',p=vec(x,y+.12,z),entrance=vec(x,y+.12,z),radius=19.)
    def add(model,radius,solid=True,reach=520):
        place(model,model,'L1','Apple Lane',(x,y,z),yaw,radius=radius,solid=solid)
        entries[model]['reach']=reach
    add('Croft',22)
    add('OrchardLane',22)
    def keep(p):
        a,c=rot(p['p']['x']-x,p['p']['z']-z,-yaw)
        return not (-9<a<16 and -8<c<16)
    props[:]=[p for p in props if keep(p)]
    # Retire the old paint under the fitted road.
    cols=np.arange(int(x)+4096-82,int(x)+4096+82)
    rows=np.arange(int(z)+2304-82,int(z)+2304+82)
    a,b=np.meshgrid(cols-4095.5-x,rows-2303.5-z)
    u,v=rot(a,b,-yaw)
    covered=(u>=-5)&(u<=5)&(v>=-22)&(v<2)
    mask[rows[:,None],cols[None,:]]=np.where(covered,0,mask[rows[:,None],cols[None,:]])
    fruit_walk()


def fruit_walk():
    from yard_plot import APPLE
    x,y,z,heading=real('L-02')
    def at(kind,u,v,a=0,s=1.,h=None,trunk=0,draw=184):
        e,n=pos(x,z,heading,u,v)
        base=height(e,n)-.021 if h is None else y+h
        prop(kind,e,base,n,heading+a,s,draw)
        if trunk:
            props[-1]['bole']=trunk
            props[-1]['rise']=round((s[1] if isinstance(s,tuple) else s)*(
                1.56 if kind=='OrchardGold' else 1.26 if kind=='SunOlive' else 3.8),3)

    # Two generations of grafts. The older pair bend towards the afternoon light.
    for (e,h,n),(angle,s,r) in zip(APPLE,[(57,1.472,.176),(-122,1.148,.138),(164,1.322,.17),(-55,1.192,.141)]):
        at('OrchardGold',e,n,angle,s,h-.014,r,387)
    # Shelter belt. Tall crowns overhang the turning space for the fruit cart.
    for tree,u,v,angle,s,r in [
        ('LightOakA',-6.12,-6.16,-38,1.058,.48),('SunOlive',-8.91,-.74,93,1.137,.194),
        ('OrchardGold',-6.71,-11.38,48,1.46,.198),('SunCypress',-6.94,5.53,-32,1.176,.214),
        ('SunCypress',-8.11,7.81,118,.862,.165),('LightCherry',-8.99,13.29,-112,1.053,.237),
        ('ArchLinden',4.96,21.67,33,1.292,.523),('SunCypress',11.31,19.53,16,.924,.197),
        ('PetalCrown',15.67,13.33,-58,.815,.21),('SunCypress',16.96,7.47,42,1.157,.208),
        ('SunCypress',17.49,5.12,-71,.839,.164),('LightOakB',20.86,1.99,42,.91,.34),
        ('LightCherry',17.926,-5.228,-49,.652,.222),('SunCypress',19.33,-10.22,-120,.915,.177),
        ('SunCypress',17.78,-13.29,14,1.147,.234),('SunOlive',12.17,-15.46,-150,.871,.167),
        ('LightSapling',5.53,-16.12,34,1.013,.098),('SunCypress',-8.87,-13.71,-114,1.034,.187),
        ('SunCypress',-10.34,-12.48,79,.752,.16),('LightWillow',-17.74,-1.75,119,1.032,.42),
        ('SunOlive',-15.58,-5.12,32,.884,.168),('LightOakA',-16.46,-20.74,-4,.841,.39),
        ('SunCypress',-12.82,-24.34,71,.882,.172),('SunCypress',-15.73,-25.71,71,1.03,.174),
        ('OrchardGold',-8.42,-30.52,-117,1.52,.19),('OrchardGold',-9.2,-36.33,-72,1.42,.171),
        ('OrchardGold',-9.24,-42.55,72,1.21,.16),('ArchLinden',-3.73,-45.06,82,1.23,.52),
        ('SunCypress',-15.94,-37.44,167,.96,.178),('SunCypress',-19.64,-39.33,-31,1.14,.204),
        ('LightOakB',10.53,-31.48,78,.897,.31),('SunOlive',16.41,-25.92,47,1.125,.19),
        ('SunCypress',14.44,-38.23,85,.882,.162),('SunCypress',16.02,-41,33,1.16,.184)]:
        at(tree,u,v,angle,s,trunk=r,draw=555)
    # The loggia supports wisteria. Hang stems from the fascia, keep the
    # pediment, three entrances and the centre of each arch open to the sky.
    for u,v,h,angle,s in [
        (-1.05,-2.065,3.671,-2,(.936,.776,.719)),(.286,-2.059,3.69,1,(.752,.46,.75)),
        (1.79,-2.047,3.66,0,(.911,.876,.941)),(3.231,-2.031,3.68,-3,(.74,.495,.8)),
        (4.851,-2.077,3.64,2,(.838,.726,1)),(6.82,-2.061,3.674,-1,(1.105,1.123,.87))]:
        at('Wisteria',u,v,angle,s,h)
    # Keep a clear gap beside the drainage flume and the orchard stile.
    for kind,u,v,a,s in [
        ('TeaRose',-2.69,-2.61,75,1.13),('LanternHydrangea',-3.42,-2.68,-37,.882),
        ('LightMaythorn',-4.39,-3.08,53,.738),('LightShrub',-5.56,-3.62,-12,1.034),
        ('DawnDaisy',-2.51,-3.52,58,.916),('MoorsongLavender',-2.93,-3.74,108,1.133),
        ('LightShrub',-3.89,-4.93,-140,.846),('SummerLupin',-3.21,-5.13,-21,.863),
        ('TeaRose',-5.31,-8.91,62,1.24),('Sunberry',-4.37,-10.19,-17,.913),
        ('LightMaythorn',-4.34,-11.34,84,.954),('LanternHydrangea',-3.56,-11.88,43,.961),
        ('LightShrub',-4.17,-12.99,73,.679),('WindThyme',-3.16,-14.77,-19,.852),
        ('LightMaythorn',-4.25,-16.89,-118,.866),('SunThistle',-2.67,-16.93,84,.711),
        ('LightShrub',3.86,-15.51,163,.767),('Sunberry',4.31,-16.47,-74,.964),
        ('TeaRose',6.23,-16.24,39,1.046),('DawnDaisy',3.39,-16.97,-28,1.166),
        ('LightMaythorn',8.79,-14.74,62,.94),('LightShrub',10.33,-14.69,-11,.884),
        ('Sunberry',13.91,-14.67,-81,.86),('LightMaythorn',16.21,-14.19,91,1.13),
        ('LightShrub',17.35,-11.67,133,.81),('LanternHydrangea',9.03,-1.12,88,1.161),
        ('LightMaythorn',13.07,-1.1,-74,.888),('TeaRose',14.25,-.68,-148,1.083),
        ('LightMaythorn',-5.04,1.38,14,.784),('LanternHydrangea',-4.96,2.64,82,1.015),
        ('TeaRose',-5.13,7.83,15,1.155),('LightShrub',-5.47,9.65,-39,.883)]:
        at(kind,u,v,a,s)
    # Each group follows a corner or rock, with high flower heads furthest
    # from the walking line and bright thyme at the foot of the stone.
    rng=random.Random(28713)
    for u,v,dx,dz,r in [
        (-2.46,-3.11,-.49,-2.03,.78),(-2.86,-4.91,-.372,-.84,.87),
        (-2.51,-8.92,-.44,-2.36,.71),(-2.54,-11.98,-.79,-1.81,.91),
        (-2.84,-14.65,-.58,-2.13,.69),(2.76,-14.14,.56,-1.596,.67),
        (3.71,-16.14,3.948,-.99,1.0),(10.86,-14.95,4.46,-.14,.894),
        (8.96,-.62,4.85,-.27,.65),(-4.96,.64,-.26,3.317,1.18),(-4.86,7.1,-.95,4.42,1.038)]:
        length=hypot(dx,dz)
        for j in range(round(length*15)):
            t=rng.random()
            spread=rng.gauss(0,.183)
            e=u+t*dx-dz*spread/length
            n=v+t*dz+dx*spread/length
            kind='LightGrass'
            if j%8==2:kind='LightLupine'
            elif j%6==3:kind='LightFlowers'
            elif j%16==5:kind='LightFern'
            s=rng.uniform(.45,1.05)*r if kind!='LightGrass' else rng.uniform(.31,.79)*r
            at(kind,e,n,rng.uniform(-180,180),s,draw=88)
