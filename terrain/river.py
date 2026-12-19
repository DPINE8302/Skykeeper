"""Fit the bed, shore and near-bank terraces to the finished valley in metres."""
import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial import cKDTree
from courses import trunk, mill, falls

STEP = (2.25, 4)


def ramp(t):
    v = np.clip(t, 0., 1.)
    return v*v*(3-2*v)


def line(points):
    a = np.array(points)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a[:,:2], axis=0), axis=1))]
    return s, CubicSpline(s, a[:,:2]), PchipInterpolator(s, a[:,2:])


def inlet_arm(a):
    return PchipInterpolator([-100,-79,-51,-25,12,51,90],
                             [9,1,-15,-34,-37,-29,-7])(np.clip(a,-100,90))


def grade(y):
    # Vary the water-surface grade through short rock steps and longer glides. This
    # remapping preserves order, all lake levels and the mill and arch junctions.
    delta = np.zeros_like(y)
    for lo,hi,period in [(163,290,13.),(295,354,7.),(369,399,9.),(405,434,8.),
                         (468,545,13.),(552,858,34.),(867,1004,21.)]:
        phase = (y-lo)*(2*np.pi/period)
        window = ramp((y-lo)/period)*ramp((hi-y)/period)
        delta += (.018 if lo==163 else .043)*period*window*(np.sin(phase)+.42*np.sin(1.52*phase))
    return delta


def sculpt(xx, zz, h, w, pads):
    # Preserve bridge approaches and the actual fracture. Work on a thin
    # corridor and leave the rest of the country byte-identical.
    wet = w > h
    dry_dist, source = nd.distance_transform_edt(~wet, sampling=STEP, return_indices=True)
    inside = nd.distance_transform_edt(wet, sampling=STEP)
    signed = nd.gaussian_filter(inside-dry_dist, (1.35,.83))
    band = dry_dist<40
    x,z = xx[band], zz[band]
    y = w[band]
    old = h[band]
    shore = signed[band]
    stage = w[tuple(source[:,band])]
    delta = grade(stage)
    y += grade(y)
    original = old+delta*(1-ramp(dry_dist[band]/27))
    # Tangent, curvature, chainage and scale from the closest branch. Curvature
    # is positive at a left bend. Offset the scour towards its outside.
    points = np.column_stack([x,z])
    lines = []
    for route in (trunk, mill, falls):
        s,path,dimensions = line(route)
        u = np.linspace(0,s[-1],int(s[-1])+1)
        centre = path(u)
        t = path(u,1)
        speed = np.linalg.norm(t,axis=1)
        t /= speed[:,None]
        bend = (t[:,0]*path(u,2)[:,1]-t[:,1]*path(u,2)[:,0])/speed**2
        bend = nd.gaussian_filter1d(bend, 12)
        lines.append(np.column_stack((centre,t,bend,u,dimensions(u))))
    channels = np.vstack(lines)
    d, k = cKDTree(channels[:,:2]).query(points)
    cx,cz,tx,tz,curvature,s,level,r = channels[k].T
    across = ((z-cz)*tx-(x-cx)*tz)/r
    bend = np.tanh(6.7*r*curvature)
    inner = np.clip(across*bend,-1,1)
    alpine = ramp((level-467)/290)
    rock = np.maximum(alpine,ramp((level-155)/50)*ramp((300-level)/41))
    reserve = ramp((nd.distance_transform_edt(pads<.5,sampling=STEP)[band]-4)/18)
    fracture = ramp((x-1350)/47)*ramp((1515-x)/57)*ramp((88-z)/62)*ramp((z+345)/70)
    stream = (1-ramp((d-r-10)/18))*(1-fracture)
    stream *= ramp((1008-stage)/16)*ramp((stage-144)/1.3)
    stream *= ramp((np.hypot(x+875,z+279)-26)/42)*ramp((np.hypot(x-1460,z-125)-29)/42)
    # A little extra buried water mesh lets the bank migrate laterally at
    # broad pool exits. Do not extend the plane across a road or a cliff.
    extension = (y==0)&(d<r+19)&(stream>.64)&(reserve>.8)&(level<506)&(old>level+grade(level)+.18)
    y[extension] = (level+grade(level))[extension]
    # Project the lower rapids back onto the spline on both sides. Nearest
    # flooded samples otherwise repeat the same step across the buried edge.
    descent = ramp((level-160)/16)*ramp((295-level)/13)*(d<65)*(y>0)*(x<0)
    y += (level+grade(level)-y)*descent
    # Change spacing and phase between reaches. Constrict the crossings, fan
    # into pools and expose the point bar on the sheltered side of each bend.
    phase = s/37+.89*np.sin(s/99)+.31*np.sin(s/21)
    pools = np.clip(.38+.32*np.sin(phase)+.18*np.sin(s/64+.7)+.41*np.abs(bend),0,1)
    riffle = (1-pools)**1.4
    shift = r*(.52*(pools-.61)-.21*inner+.09*np.sin(s/15+across)+.085*np.sin(.082*x+.063*z))
    # Remnant gravel tongues, bank scallops, and a broader apron where the
    # orchard bend opens out. Stagger the two shores independently.
    shelf = np.sin(.116*x+.14*z+1.7*np.sin(.078*z))+.65*np.cos(.23*x-.042*z)
    shift += (1.35*shelf-4.8*ramp((inner-.26)/.53))*(1-.6*rock)
    shift *= (1-.44*rock)*stream*reserve
    shift += 5.4*ramp((153-stage)/4)*ramp((stage-144)/1.7)*stream*reserve
    # Positive distances are below the free surface. Retain a wet core and a
    # fully buried rim even where a diagonal crosses a coarse height sample.
    bank = shore+shift
    bank = np.maximum(bank, (r*.46-d)*stream-25*(1-stream))
    # The mouth enters a small settling basin. Pin the landing and leave a
    # through channel beside a hooked gravel bar with a submerged downstream tail.
    dx,dz=x+2041,z+1480
    a = -.833*dx-.553*dz
    b = .833*dz-.553*dx
    axis = -15.1+3.7*np.sin((a+11)/20)+.055*a
    bar = np.hypot(a/45,(b-axis)/(8.7+1.1*np.sin(a/13)))
    mouth = (1-ramp((np.hypot(dx,dz)-65)/58))*reserve
    # Uneven submerged spits and coves around the outlet basin. Leave the
    # two arms clear at the head of the bar.
    basin_edge = ramp((144.2-stage)/.17)*ramp((-x-2075)/54)*(1-ramp((z+1430)/27))
    bank += basin_edge*(3.1*shelf-10.2*ramp((np.sin(.051*x+.022*z)-.32)/.68))
    bank = np.minimum(bank,np.where(mouth>.1, (bar-1)*9, 1000))
    # Spill into the western arm before reaching the bar. Broad transitions
    # into the receiving basin drop the secondary arm to lake level.
    branch = inlet_arm(a)
    width = 9.5 + 2.3*np.cos(.065*a) + 4.2*ramp((a-11)/48)
    arm = width-np.abs(b-branch)
    taper = ramp((a+99)/28)*ramp((96-a)/32)
    streambed = (arm>-13)&(taper>0)&(reserve>.95)
    low = 144+1.48*(1-ramp((a+85)/75))
    y[streambed] = np.where(y[streambed]>0,y[streambed],low[streambed])
    y += (low-y)*taper*ramp((arm+12)/14)*(y>0)
    bank = np.maximum(bank, arm-60*(1-taper))
    # Use a common water level at the distributary and at the two junctions.
    # Otherwise the mill arm cuts across downstream samples and rises 60 cm.
    join = ramp((a+115)/28)*ramp((57-a)/17)*ramp((b+26)/19)*ramp((46-b)/16)*(y>0)
    y += (144+1.63*np.maximum(0,46-a)/131-y)*join
    for ox,oz,datum,flat in [(-875,-279,359.,1.2),(1460,125,461.,.49)]:
        pool = 1-ramp((np.hypot(x-ox,z-oz)-67)/44)
        adjustment = (datum-y)*pool*(1-ramp((np.abs(y-datum)-flat)/2.5))
        original += adjustment
        y += adjustment
    w[band] = y
    mesh = nd.binary_erosion(w>0,np.ones((3,3)))
    open_mesh = mesh[band]
    room = nd.distance_transform_edt(mesh,sampling=STEP)[band]
    bank = np.where(open_mesh,np.minimum(bank,room-1),np.minimum(bank,-.85))
    # Vary depth separately from width. Bowl-shaped pools and flatter riffles
    # shift laterally, while rock steps accelerate the upper channel.
    thalweg = -.325*bend+.09*np.sin(s/59)
    lane = np.exp(-((across-thalweg)/(.58+.27*riffle))**2)
    scale = (r/22)**.66
    depth = scale*(1.55+3.95*pools**1.53+1.26*abs(bend)+.48*np.sin(s/17+.4))
    depth *= .54+.64*lane
    depth *= 1-.55*ramp((inner-.21)/.34)*ramp((np.sin(.042*s+.6)+.1)/1.1)
    depth += .14*np.sin(.24*x-.09*z)+.08*np.sin(.18*x+.37*z)
    slope = (.21+.21*pools+.08*rock)*(1-.64*inner)
    slope *= 1+.13*np.sin(.08*s+.93*across)
    orchard = ramp((-x-1870)/127)*ramp((-z-460)/120)*ramp((z+1060)/90)
    slope = np.minimum(slope,.77-.48*orchard)
    channel = np.maximum(.05,depth)*np.tanh(bank.clip(0)*slope/np.maximum(.4,depth))
    # Shore shelves give way to an offset submerged trough in each lake.
    basin = (stage>350)&(stage<410)&((x < -2100)&(z>0)|(x>500)&(z < -720))
    lake = np.where(basin, (27.3+3.1*np.sin(x/137+z/91)),np.where(stage>900,10.,13.))
    trough = .15+.036*np.sin(.017*x-.011*z)+.035*ramp((bank-10)/18)
    lake *= np.tanh(trough*bank.clip(0)/lake)
    lake += .32*np.sin(.064*x+.044*z)*ramp(bank/21)
    weight = np.maximum(stream, ramp((stage-144)/2.2)*ramp((1008-stage)/27)*(~basin))
    depth = lake+(channel-lake)*weight
    depth *= 1-.66*mouth*(1-ramp((bar-1)/1.6))
    depth = np.maximum(depth, taper*2.25*ramp(arm/7.8))
    depth = np.maximum(depth, mouth*2.7*ramp((bank-.2)/5.5)*np.exp(-(across/.54)**2))
    # Roll the dry shoulder into the existing floodplain. The outer bank is
    # shorter and steeper. Ease the transition through the shoreline.
    outer = np.maximum(0,-bank)
    toe = .105-.058*inner+.035*rock+.021*np.sin(.061*s-.55*across)
    apron = outer*(toe+.038*ramp(outer/12))+.45*ramp((outer-9-.87*np.sin(s/29))/9)
    ground = np.where(y>0,y,stage+delta)+apron
    fit = stream*reserve*(1-ramp((dry_dist[band]-5)/(21-8*rock)))
    fit *= np.where(y>0,1.,1-ramp((dry_dist[band]-5)/10))
    ground = original+(ground-original)*fit
    spit = ramp((-bank)/8)*basin_edge*(y>0)
    ground += (y+.13+.61*ramp(outer/9)+.08*shelf-ground)*spit*(original<y)
    ground = np.maximum(ground,y+.065)
    crest = mouth*(1-ramp((bar-.85)/.6))
    ground = np.where(y>0,ground+crest*(y+.08+.81*(1-bar).clip(0)-ground),ground)
    # In the confluences preserve the full width of the connected channel.
    depth = np.where(fracture>.01,depth+(np.maximum(.05,y-old)-depth)*fracture,depth)
    h[band] = np.where((bank>0)&open_mesh, y-np.maximum(depth,.06),ground)
    # Limit cross-slope where the grass bank meets the coarse grid. Work
    # only near the changing shore, only where the surface is close to level.
    soft = (1-ramp((dry_dist[band]-4)/12))*reserve*(1-fracture)*(1-rock*(1-orchard))
    soft *= (1-ramp((np.abs(bank)-4)/10))*(1-basin.astype(float))
    eased = nd.gaussian_filter(h,(1.92,1.08))[band]
    h[band] += (eased-h[band])*soft*(.64+.33*orchard)*(1-.86*mouth)
    h[band] = np.where(open_mesh,h[band],np.maximum(h[band],y+.08))
    # Round the old terrace between the two orchard bends. A broader pool
    # puts this scarp within walking distance of the new strand.
    saddle = np.s_[642:766,448:547]
    x0,z0 = xx[saddle],zz[saddle]
    bench = 1-ramp((np.hypot((x0+2070)*.57,z0+718)-35)/60)
    bench *= ramp((dry_dist[saddle]-32)/29)*(1-ramp(pads[saddle]/.3))
    h[saddle] += (nd.gaussian_filter(h[saddle],(7.3,4.1))-h[saddle])*bench
    # Remove disconnected one-cell shallows without joining unrelated pools.
    groups,count = nd.label(w>h,np.ones((3,3)))
    specks = (groups>0)&(np.bincount(groups.ravel())[groups]<28)
    h[specks]=w[specks]+.1
    print('Mouth bar dry samples',np.sum((bar<1)&(y>0)&(h[band]>=y)), 'small pools',count-3)
