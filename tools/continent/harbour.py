"""Bellwake. A cut stone quay, a second city on the vaults, then the bell."""
from arcades import *
import port_wards as wards
from port_rigging import quayside
from port_traders import fleet
from port_exchange import shops,shopfronts
import port_terraces
import port_gardens
from relief import patch,fade,shelf,incline
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
waterlevel=363.994
quayline=[(-3056,367,288),(-3040,366,305),(-3037,365.74,334),(-3038,365.74,395),
          (-3036,365.74,433),(-3026,365.74,464),(-3009,365.74,490),(-2986,365.74,511),
          (-2962,365.74,523),(-2934,365.74,530),(-2905,365.74,531),(-2884,365.74,538),(-2860,366,557)]
def curve(points,span):
    xyz=np.array(points)
    s=np.cumsum(np.r_[0,np.linalg.norm(np.diff(xyz[:,[0,2]],axis=0),axis=1)])
    dx=np.linspace(0,s[-1],ceil(s[-1]/span)+1)
    spine=CubicSpline(s,xyz,axis=0)
    coords=spine(dx);normal=spine(dx,1)[:,[2,0]]*[1,-1]
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    return coords,normal
def excavate():
    samples,normal=curve(quayline,.62)
    u,v,h,_=patch(-2930,414,178,194)
    world=np.stack([u-2930,v+414],axis=-1)
    d,i=cKDTree(samples[:,[0,2]]).query(world)
    sign=np.sign(((world-samples[i][:,:,[0,2]])*normal[i]).sum(axis=2))
    signed=d*sign
    # Put the shore under the coping. The berth drops six metres below stage.
    bed=samples[i,1]-1.44-6.92*fade((signed+4.2)/11)
    mix=1-fade((d-11)/9)
    mix=np.maximum(mix,(sign>0)*(1-fade((d-68)/19)))
    mix*=fade((v+139)/19)*fade((136-u)/45)
    h+=mix*(np.minimum(h,bed)-h)
    # Street and arcade backs, with a dry passage below residential terraces.
    for p in [(-3054,358,365.6,14,39,12,0),(-3055,425,365.55,16,31,11,0),
              (-2970,551,365.56,27,11,6,0),(-2900,551,365.56,42,10,6,0),
              (-2986,571,373,39,9,9,0),(-2902,572,373,47,10,12,0),
              (-2997,669,389,13,30,12,19),(-2894,674,390,37,16,13,-6),
              (-3050,628,381.8,28,11,9,33),(-3023,655,386.5,23,12,9,10),
              (-3084,473,374.8,16,33,13,12),(-3062,506,376,25,10,11,33),
              (-3079,381,373,9,45,12,0),(-3025,531,372.95,27,14,9,31),
              (-3045,567,376,16,19,14,28),(-2956,696,396,28,18,23,17)]:
        shelf(*p)
    incline([(-2947,365.6,528),(-2947,365.6,539),(-2947,373,558),(-2947,373,593)],6,4)
    incline([(-3056,367,288),(-3056,365.55,336),(-3056,365.55,438),(-3047,368,479),(-3022,373,523)],4,4)
    incline([(-2879,365.57,543),(-2867,366,550),(-2864,366,568)],6,4)
    incline([(-3041,365.56,432),(-3060,365.56,432),(-3090,367,432),(-3136,367,432)],6,6)
    # Keep the yard on a dry datum and the water-side edge clean.
    for p in [(-3032,304,366.7,8,7,5,0),(-3054,394,365.67,13,21,8,0)]:shelf(*p)
    wards.grade()
    port_terraces.cut()
    # Cap soil at the paving line wherever it was lifted by a neighbouring
    # terrace. Leave the submerged channel as deep as the sounding survey.
    edge=fade((signed+12.5)/3.3)*fade((v+132)/13)*fade((145-u)/29)
    h+=edge*np.minimum(0,samples[i,1]-.237-h)*(d<12.5)
    # Keep the original approach to the berth on land.
    incline([(-2881,373,582),(-2867,366,575),(-2864,366,568),(-2866,366,554)],4.1,2.8)
    # Cells left dry on the earlier survey are now part of the dredged
    # basin. Grass, talus and fir trees must not poke up through the water.
    for x in range(-3090,-2804,4):
        for z in range(288,595,4):
            if height(x,z)<waterlevel+.88:clear.append(vec(x,0,z))

def quay():
    pts,norm=curve(quayline,3.6)
    links['B5-B1']=pts[::-1].tolist()
    road(pts[:,[0,2]],13)
    x0,y0,z0=-2990,365.74,410
    f=Fabric('Stone-Quay')
    def coord(i,u,dh=0):
        x,y,z=pts[i]
        return x+u*norm[i,0]-x0,y+dh-y0,z+u*norm[i,1]-z0
    def slab(i,left,right,top,base,c,solid=True):
        def face(h):return [coord(i,left,h),coord(i+1,left,h),coord(i+1,right,h),coord(i,right,h)]
        f.plate(face(top),face(base),c,solid)
    def item(i,u,model,angle=0,s=1,delta=.04,dist=122,motion=''):
        a,b,c=coord(i,u,delta)
        rot=degrees(atan2(-norm[i,1],norm[i,0]))
        prop(model,a+x0,b+y0,c+z0,rot+angle,s,dist,motion)
    for i in range(len(pts)-1):
        slab(i,-9.6,5.5,0,-4.62,tone(sand,.98+.11*f.rng.random()))
        slab(i,4.75,5.64,.063,-.38,ash)
        slab(i,4.91,5.71,-.39,-.58,tone(milk,.93))
        slab(i,-9.2,4.78,.022,-.12,tone(chalk,.87+.093*f.rng.random()),False)
        a,b,c=coord(i,5.72)
        angle=degrees(atan2(-norm[i,1],norm[i,0]))
        if i%2==0:
            f.box(a,b-1.95,c,.46,5.41,.49,oak,True,angle)
            f.box(a,b+.59,c,.5,.135,.54,gold,False,angle)
        if i in (9,26,36,50,72,87):
            item(i,9.15,'BellwakeSkiff',90,1.55,waterlevel-y0,405,'bob')
    district(f,x0,y0,z0,211,'B1')
    quayside(pts,norm)
    fleet(pts,norm,waterlevel)
    raised('B2-Yard',[pt('B2'),(-3090,367,432),(-3061,365.8,432),(-3036,365.85,432)],8.3,stairs=True,rail=False)
    raised('B3-B5',[pt('B3'),(-2902,373,591),(-2881,373,582),(-2867,366,575),(-2864,366,568)],5.25,stairs=True)
    raised('B3-Tide',[(-2947,365.81,528),(-2947,365.82,539),(-2947,373.19,559),(-2947,373.19,566)],9.59,stairs=True)
    wards.pave()
    # The vaulted lower streets intersect the steps up to each roof terrace.
    for mark,x,z,a,n,pitch,h,depth in wards.fronts:
        f=Fabric('Salt-'+mark)
        # -90 degrees points local X north and its sheltered side west.
        def vines(base,u,y,v,j):
            X,Z=pos(x,z,a,u,v)
            for r in [-1,0,1]:
                xx,zz=pos(X,Z,a,r*.77,.01)
                prop('Wisteria',xx,365.74+y+.28,zz,a,1.59+.47*cos(j+r),175)
        portico(f,n,pitch,h,depth,True,'harbour',True,vines)
        wards.backfill(f,n,pitch,h,depth)
        shops(mark,f,x,z,a,n,pitch,depth)
        district(f,x,365.74,z,91,'B4')
        places[-1]['yaw']=a
        for j in range(n*2+1):
            for k in range(0,int(depth)+9,3):
                xx,zz=pos(x,z,a,j*pitch/2,k)
                clear.append(vec(xx,0,zz))
    wards.settle()
    shopfronts()
    port_terraces.terraces()
    port_gardens.gardens()
