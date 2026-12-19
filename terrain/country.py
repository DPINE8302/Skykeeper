"""Shape both sides of every watershed and the divides between them."""
import os
from contextlib import contextmanager
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import CubicSpline
from landforms import ramp

ROOT=Path(__file__).resolve().parent
STEP=(2.25,4)
def blur(values,metres):
    return nd.gaussian_filter(values,(metres/STEP[0],metres/STEP[1]))


def grade(exe,cost,lo,hi):
    fields=np.array([cost,lo,hi],dtype='<f4')
    assert fields.shape==(3,2049,2049) and np.isfinite(fields).all()
    result=subprocess.run([exe],input=fields.tobytes(),stdout=subprocess.PIPE,check=True)
    return np.frombuffer(result.stdout,dtype='<f4').reshape(2,*cost.shape)


def shape(x,z,h,w,land,pads,sites):
    # Preserve the surveyed footing at the centre of every surface site,
    # including those without an adjacent road on the site register.
    for site in sites.values():
        if site["layer"]!="ground":continue
        j=round(site['z']/2.25)+1024
        i=round(site['x']/4)+1024
        if abs(h[j,i]-site['y'])<.1 and pads[j,i]>.62:continue
        k=np.s_[j-10:j+11,i-6:i+7]
        distance=np.hypot(x[k]-site['x'],z[k]-site['z'])
        weight=(1-ramp((distance-6)/15))*(w[k]==0)*(pads[k]<.91)
        h[k]+=weight*(site['y']-h[k])
        pads[k]=np.maximum(pads[k],.67*weight)
    with grader() as exe:
        return sculpt(exe,x,z,h,w,land,pads)


def trim_routes(h, w, pads, atlas, paths):
    from streets import trim
    with grader() as exe:
        trim(exe, h, w, pads, atlas, paths)


@contextmanager
def grader():
    with tempfile.TemporaryDirectory(dir=ROOT) as folder:
        exe=str(Path(folder)/'grade')
        subprocess.run(['clang++','-std=c++17','-O3',str(ROOT/'grade.cpp'),'-o',exe],
                       env={**os.environ,'TMPDIR':folder},check=True)
        yield exe


def sculpt(exe,x,z,h,w,land,pads):
    wet=w>h
    d,nearest=nd.distance_transform_edt(~wet,sampling=STEP,return_indices=True)
    d=d.astype('f')
    stage=w[tuple(nearest)]
    coast=nd.distance_transform_edt(land,sampling=STEP).astype('f')
    # Work in actual shoreline distance. Change the cross-section along the
    # shore with broad tilted beds and with the orientation of individual spurs.
    rng=np.random.default_rng(1374)
    def field(m):
        c=int(8192/m)+3
        r=int(4608/m)+3
        return nd.zoom(rng.normal(size=(r,c)),(2049/r,2049/c),output=np.float32)
    broad=np.tanh(field(163))
    rib=np.tanh(field(66))
    fine=np.tanh(field(23))
    # A fault cuts across the river system. Leave the vertical faces and
    # fall intact, but shape the approaches to the rim from the uplands.
    axis=CubicSpline([480,690,895,1020,1260,1450,1610,1780,2010],
                     [-4,-46,-63,-128,-169,-241,-284,-267,-325])
    offset=np.abs(z-axis(np.clip(x,480,2010)))
    slot=ramp((x-345)/200)*ramp((2180-x)/250)*(1-ramp((offset-136)/103))
    slot=slot.astype('f')
    # Raise the grade budget along naturally steep stretches, not uniformly
    # around a circular lake. The headwater ice trough needs a wide floor.
    high=ramp((z-395)/650)*ramp((x-1510)/480)
    alpine=ramp((h-642)/297)
    observatory=ramp((x-595)/392)*ramp((-z-430)/360)
    harbour=ramp((-x-1750)/386)*ramp((z+112)/271)
    lake=np.maximum(observatory,harbour)
    swift=ramp((x+2220)/270)*ramp((-1410-x)/320)*ramp((-z-720)/280)
    # Folded strata and relict lake margins. Differential recession exposes
    # the second ledge at different distances on the two flanks of a valley.
    run=d*(1+.16*broad+.062*rib)
    first=ramp((run-21)/16)*(1-ramp((run-53)/18))
    second=ramp((run-88)/21)*(1-ramp((run-134)/21))
    apron=ramp((d-23)/54)
    toe=ramp((run-141)/85)
    bank=.093+.227*first+.268*second+.018*apron+.044*rib*apron
    bank+=.051*(1-lake)+.19*swift
    bank+=ramp((x-1650)/470)*ramp((z-140)/330)*(.17+.11*high)*(1-ramp((z-1450)/167))
    foothill=.438+.108*broad+.084*rib+.042*fine+.158*ramp((d-300)/210)
    foothill+=(.54*alpine+.087*high)*ramp((d-119)/217)
    budget=bank+(foothill-bank)*toe
    budget+=.21*(1-ramp(coast/75))*ramp(d/120)
    # Streets, parcel aprons and their contact with the wider landscape.
    built=(pads>.994)|(abs(pads-.67)<.0001)|((pads>.648)&(d>164))
    setback=nd.distance_transform_edt(~built,sampling=STEP).astype('f')
    budget=np.minimum(budget,.19+.22*ramp(setback/56)+1.55*ramp((setback-52)/128))
    # Embed downstream fall in the available slope. A slanting stream has
    # longitudinal grade even where the beach is level across its width.
    channel=np.minimum(1.05,np.hypot(*np.gradient(blur(stage,19),*STEP)))
    channel=blur(channel,10)
    budget=np.maximum(budget,(channel*1.32+.091)*(1-ramp((d-50)/108)))
    budget+=8*slot
    budget=np.where(wet,1.7+slot*14,budget)
    budget=np.where(land,budget,-1).astype('f')
    # The water elevation at the edge and the
    # surveyed footprint/road interiors anchor both sides of the solution.
    rim=wet&~nd.binary_erosion(wet)
    fixed=built&~wet
    seed=np.where(rim,w+.04,h)
    control=fixed|rim
    lo,hi=grade(exe,budget,np.where(control,seed,-4000),np.where(control,seed,4000))
    # If the available horizontal run cannot absorb the required rise,
    # concentrate the extra relief on the inland scarp between the anchors.
    shortfall=np.maximum(0,lo-hi)
    extra=blur(shortfall,21)/np.maximum(36,d+setback)
    budget+=np.minimum(1.7,extra*2.65)*ramp(d/45)*ramp(setback/24)*land
    lo,hi=grade(exe,budget,np.where(control,seed,-4000),np.where(control,seed,4000))
    # Follow the undisturbed ground where possible. Blend conflicting grades
    # between a high road and its valley across the available distance.
    shore=np.where(w>0,w,blur(stage,4))
    rise=.102*d+4.8*ramp((run-28)/26)+7.2*ramp((run-86)/39)
    target=h+(shore+rise-h)*(1-ramp((d-6)/54))
    target=np.maximum(target,stage+.085*d*(1-ramp((d-15)/66)))*(1-ramp((d-17)/37))+target*ramp((d-17)/37)
    target=np.maximum(lo,np.minimum(hi,target))
    conflicted=lo>hi
    ratio=d/(d+setback+.01)
    target=np.where(conflicted,hi+(lo-hi)*np.where(h>stage,ratio,1-ratio),target)
    # Bring the original slopes through the terrace at several scales.
    t=blur(np.where(land,h,0),15)/np.maximum(.01,blur(land.astype('f'),15))
    grain=np.clip(h-t,-7,7)*.16+fine*.5+rib*1.3
    target+=grain*ramp((d-22)/98)*ramp(setback/50)
    target=np.where(fixed,h,np.where(wet,w,target))
    # The final projection also reaches interior divides far from water.
    # Balance cutting and filling so no new wall appears at a blend radius.
    lower,upper=grade(exe,budget,target,target)
    balanced=.44*lower+.56*upper
    def soften(y,radius):
        return blur(y*land,radius)/np.maximum(.01,blur(land.astype('f'),radius))
    balanced+=.76*(soften(balanced,7)-balanced)*(1-.78*alpine)
    balanced+=.24*(soften(balanced,16)-balanced)*(1-alpine)
    local=shore+.099*d
    smoothStage=blur(stage,12)
    baseline=shore+(smoothStage-shore)*ramp((d-8)/29)
    strand=baseline+.096*d+.043*rib*d*ramp(d/19)
    margin=.16+.042*d+.18*np.maximum(d-22,0)+.1*np.maximum(d-82,0)
    clipped=np.clip(balanced,strand-margin,strand+margin)
    balanced+=(clipped-balanced)*(1-ramp((d-18)/77))*ramp(setback/23)
    balanced+=(local-balanced)*(1-ramp((d-4)/17))*ramp(setback/13)
    balanced+=.31*(soften(balanced,4)-balanced)*(1-alpine*.32)
    balanced+=(h-balanced)*(1-ramp(setback/12))
    balanced=np.where(w>0,np.maximum(w+.04,balanced),balanced)
    inside=nd.distance_transform_edt(wet,sampling=STEP).astype('f')
    bed=w-.17*inside-.04
    bed+=np.minimum(0,h-bed)*ramp((inside-4)/14)
    # Keep the designed terraces on the Crown beside the graded spine.
    dx,dz=x-704,z-536
    along=dx*.882+dz*.471
    cross=dz*.882-dx*.471
    court=(1-ramp((abs(cross)-143)/81))*ramp((along+184)/100)*ramp((1006-along)/152)
    balanced+=court*(h-balanced)*.96

    # Reintroduce the upper cirques above the valley floor, and preserve
    # their short-wavelength relief where the survey does not need a tread.
    open_ground=ramp(setback/72)*ramp((d-83)/114)*(1-slot)
    shoulder=ramp((h-694)/367)*ramp((z-138)/620)*ramp((d-83)/200)*ramp(coast/98)
    shoulder*=ramp((x+1300)/930)*open_ground
    # Only part of the regional relief returns. Blend the change itself,
    # keeping a sharp divide but no annular wall behind the glacial lake.
    delta=h-balanced
    balanced+=shoulder*(.34*np.clip(delta,-120,190)+.42*np.clip(delta-soften(delta,33),-47,47))
    # Measured granite relief. Use wavelength bands in metres, with limited
    # residual strength down-valley, so flats stay available for settlements.
    dem=np.fromfile(ROOT/'Sierra.u16','<u2').reshape(2048,1536).astype('f')*.1
    middle=nd.gaussian_filter(dem,(8,10))
    form=.26*(dem-middle)+.18*(middle-nd.gaussian_filter(middle,(30,40)))
    u=(.33*x+.14*z+1009)+rib*4
    v=(.39*z-.13*x+831)+broad*7
    detail=nd.map_coordinates(form,[v,u],order=1,mode='reflect')
    exposure=ramp((np.hypot(*np.gradient(soften(balanced,15),*STEP))-.17)/.32)
    upright=ramp((balanced-648)/312)
    accent=open_ground*blur(exposure,12)*(1-court)
    # Place broken bands on individual headlands. Continuous height
    # contour steps would make every hillside into a terraced field.
    rock=detail*(.30+.53*upright)
    shelf=balanced+.11*x-.052*z+5*rib+fine*1.3
    patch=ramp((field(121)-.05)/.56)
    bench=np.tanh((shelf-502-64*broad)/8)
    balanced+=accent*(np.clip(rock,-26,27)+patch*(1-upright)*5*bench)
    # Confine local overshoots around the backs of populated terraces. Let
    # the shoulder drop in migrating steps toward the larger valleys.
    centre=np.where(wet,w,balanced)
    edge=.395+.095*ramp(d/150)+.188*ramp((d-135)/180)+.32*swift
    upper_cost=np.maximum(edge,channel*1.3+.15)
    upper_cost+=slot*11+high*1.1+alpine*1.05
    upper_cost=np.where(wet,3+slot*12,upper_cost)
    bottom,top=grade(exe,np.where(land,upper_cost,-1),centre,centre)
    clamp=.5*(bottom+top)
    correct=(1-ramp((d-151)/189))*(1-slot)*(1-high)*(1-alpine)
    hard=(pads>.993)|(abs(pads-.67)<.0001)
    clear=nd.distance_transform_edt(~hard,sampling=STEP).astype('f')
    correction=correct*ramp(clear/13)*ramp(d/6)
    balanced+=np.clip(clamp-balanced,-4,4)*correction
    balanced=np.where(w>0,np.maximum(w+.04,balanced),balanced)
    balanced=np.minimum(1480,balanced)+108*np.tanh(np.maximum(0,balanced-1480)/108)
    result=np.where(wet,bed,balanced)
    # Retain the engineered orchard street and its surveyed inner strand
    # while carrying the grade into the uplands on both sides of the loop.
    orch=ramp((x+2900)/260)*ramp((-1780-x)/187)*ramp((z+1230)/235)*ramp((-z-209)/230)
    h+=land*(result-h)*(1-slot)*(1-orch*(1-ramp((d-101)/92)))
    # Control the whole building perimeter, including blind rear corners.
    # Survey the 5 m apron, then carry a gentle grade up into the hillside.
    # The cliff galleries have a shorter setback before the cut rock face.
    block=(pads>.994)&(w==0)
    edge=nd.distance_transform_edt(~block,sampling=STEP).astype('f')
    garden=.123+.118*ramp(edge/19)+.39*ramp((edge-22)/58)+.23*ramp((edge-90)/68)
    garden+=slot*(.27*ramp(edge/14)+6*ramp((edge-12)/14))
    low,high=grade(exe,np.where(land,garden,-1),np.where(block,h,-4000),np.where(block,h,4000))
    graded=np.clip(h,low,high)
    join=(1-ramp((edge-43)/98))*ramp((d-4)/25)*land
    join*=1-slot*ramp((edge-12)/14)
    join*=ramp(nd.distance_transform_edt(abs(pads-.67)>.0001,sampling=STEP)/11)
    h+=join*(graded-h)

    from uplands import ease
    return ease(exe, x, z, h, w, land, pads, slot)
