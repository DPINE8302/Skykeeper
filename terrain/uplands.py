"""Grade mountain flanks in metres while retaining glacial relief and the fault."""
import os
from pathlib import Path
import subprocess

import numpy as np
from scipy import ndimage as nd
from landforms import ramp
from country import STEP, blur, grade


def drainage(exe, h, land, w):
    binary = str(Path(exe).with_name("fineflow"))
    source = Path(__file__).with_name("drainage.cpp")
    subprocess.run(["clang++", "-O3", "-std=c++17", "-DFINE_GRID", str(source), "-o", binary],
                   env={**os.environ, "TMPDIR":str(Path(exe).parent.resolve())}, check=True)
    raw = np.array([h,land,w,np.zeros_like(h)], dtype='<f8')
    result = subprocess.run([binary], input=raw.tobytes(), stdout=subprocess.PIPE, check=True)
    _, area, spill = np.frombuffer(result.stdout, dtype='<f8').reshape(3,*h.shape)
    return area.astype('f'), spill.astype('f')


def ease(exe, x, z, h, w, land, pads, slot):
    def distance(mask):
        return nd.distance_transform_edt(~mask, sampling=STEP).astype('f')

    def mean(field, radius):
        return blur(field*land, radius)/np.maximum(.001, blur(land.astype('f'), radius))

    # Lock the survey controls. Water level in the mesh fringe constrains dry
    # land from below only. Do not let submerged channel bottoms pull down
    # neighbouring banks or let the plunge pool affect the upland envelope.
    from escarpments import shelves
    shelves(x,z,h,w,land,pads,slot)
    wet = w > h
    road = distance(pads > .64)
    shore = distance(wet)
    fault = ramp(slot*4)
    frozen = (shore < 15) | (road < 6) | (fault > .1)
    ground = np.where(wet, w, h)
    local = mean(ground, 11)
    ridge = mean(local, 43)
    # Translate the highest cluster down, keeping branching spurs in the
    # middle band. Widen the floor of the tarn without levelling its outlet.
    mountain = ramp((ridge-575)/350)
    high = ramp((ridge-770)/415)
    ledge = np.tanh((local-ridge)/22)
    # Reserve steep faces for rock crests and leave passes below them.
    crest = ramp((local-ridge+12)/39)
    summit = ramp((ridge-968)/313)*ramp((shore-102)/223)*(.22+.81*crest)
    limit = .44 + .135*mountain + .111*high + .112*ledge + .435*summit
    limit *= .69 + .31*ramp((shore-20)/134)
    limit = np.minimum(limit, .20+.53*ramp((road-6)/115)+.64*ramp((road-153)/280))
    # The river already falls 550 m along a short reach. Allow the
    # downstream component near the water while limiting transverse rise.
    stream = ramp((x-1760)/380)*ramp((z-396)/480)*(1-ramp((z-1480)/157))
    limit += stream*(1-ramp((shore-8)/135))*.43
    # Reserve a wider apron under the cirque and keep the outlet free.
    bowl = ramp((z-1490)/102)*ramp((x-1960)/220)*(1-ramp((shore-74)/176))
    limit *= 1-.34*bowl
    cost = np.where(land, np.where(frozen, 6, limit), -1)
    lo, hi = grade(exe, cost, np.where(frozen, ground, -4000), np.where(frozen, ground, 4000))
    # At a pinch point, distribute an unavoidable rise between the two
    # endpoints according to distance, then solve for the new envelopes.
    pinch = blur(np.maximum(lo-hi, 0), 20)/np.maximum(50, road+shore)
    cost += 2.1*np.minimum(.5, pinch)*land
    lo, hi = grade(exe, cost, np.where(frozen, ground, -4000), np.where(frozen, ground, 4000))
    target = ground + mountain*(.18*(ridge-ground) + .29*(local-ground))
    target -= .112*np.maximum(0, ridge-835)*ramp((shore-22)/222)
    target = np.clip(target, lo, hi)
    target = np.where(frozen, ground, target)
    # Average the feasible cut and fill, preserving saddle/summit variation.
    above, below = grade(exe, cost, target, target)
    y = (.49+.13*summit)*above + (.51-.13*summit)*below
    y += .40*(mean(y, 8)-y)
    texture = .18*np.clip(ground-local, -13, 13) + .22*np.clip(local-ridge, -35, 35)
    y += texture*mountain*ramp((shore-28)/98)*ramp((road-13)/70)
    y = np.where(frozen, ground, np.clip(y, lo, hi))
    above, below = grade(exe, cost*1.1, y, y)
    y = (above+below)*.5
    y += .55*(mean(y, 4)-y)
    # Cut narrow aretes into the divides between adjacent bowls. Keep
    # fragments of the measured granite where both flanks were projected.
    rock = mean(ground, 3)-local
    bare = ramp((shore-38)/100)*ramp((road-28)/85)*(1-fault)
    edge = distance(~land)
    bare *= ramp(edge/49)
    strength = mountain*bare
    y += (.22*rock+.103*(local-ridge))*strength
    # Reintroduce the measured rock fabric at a finer scale. Warp in
    # world metres so bedding changes direction across a saddle.
    dem = np.fromfile(Path(__file__).with_name('Sierra.u16'),'<u2').reshape(2048,1536).astype('f')*.1
    small = nd.gaussian_filter(dem,(3,4))
    medium = nd.gaussian_filter(dem,(12,16))
    flutes = .095*(dem-small) + .094*(small-medium)
    u = .47*x+.22*z+4*np.sin(z/52)+218
    v = .56*z-.16*x+4*np.sin(x/72)+76
    ribs = nd.map_coordinates(flutes,[v,u],order=1,mode='reflect')
    y += np.clip(ribs,-12,12)*strength
    change = (1-fault)*ramp((road-6)/14)*ramp((shore-15)/25)*land
    change *= ramp((local-481)/150)
    h += change*(np.where(w>0, np.maximum(w+.06, y), y)-h)
    # Restore the narrow upper aretes along the divides, only where the
    # source projects above the local relief. Keep saddles between them.
    slab = np.clip((ground-ridge)*.26, -15, 23)
    h += strength*(slab + .33*np.clip(rock, -10, 10))*ramp((ridge-710)/263)
    # A new catchment on the actual ridges drives gully width and branching.
    # Leave the rock divides standing and widen the lower channel fans.
    area, spill = drainage(exe, h, land, w)
    grade_m = np.hypot(*np.gradient(mean(h, 9), *STEP))
    energy = ramp((grade_m-.13)/.59)
    flow = np.minimum(1.5,np.log1p(area/180)/4.8)*(spill-h<.09)
    aligned = np.maximum(0,flow-blur(flow,12)*.62)
    cut = (21*blur(aligned,3)+42*blur(aligned,8)+31*blur(aligned,17))*energy
    erosion = bare*ramp((ridge-492)/240)
    h -= erosion*cut
    # Suppress individual spikes in the channels without blunting the skyline.
    cap = .57+.17*mountain+.108*ledge+.48*summit
    upper, lower = grade(exe, np.where(land,np.where(bare<.02,5,cap),-1), h, h)
    h += erosion*(.5*(upper+lower)-h)*.83
    # Weather short, jointed surfaces last, keeping the talus toe clear.
    h += strength*(.29*ribs+.035*rock)
    # The exposed lower beds can be interrupted by steep stone lips,
    # but must descend into lower terraces before reaching roads or water.
    cost = .51+.19*crest+.14*ramp((ridge-433)/201)
    protected = (shore<120) | (road<26) | (fault>.01) | ~land
    upper, lower = grade(exe,np.where(protected,-1,cost),h,h)
    limit = ramp((shore-126)/84)*ramp((road-26)/74)*(1-ramp((ridge-527)/177))
    h += np.clip(.5*(upper+lower)-h,-18,18)*limit
    print('Tributary incision (m)',round(float((erosion*cut).max()),2))
    return area
