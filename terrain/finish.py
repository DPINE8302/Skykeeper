"""Last relief pass on the shared grid. Protect water, roads and site grades."""
from pathlib import Path
import os
import subprocess
import tempfile

import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import CubicSpline
from country import STEP, blur, grade
from landforms import ramp

ROOT=Path(__file__).resolve().parent


def rift(x,z):
    axis=CubicSpline([480,690,895,1020,1260,1450,1610,1780,2010],
                     [-4,-46,-63,-128,-169,-241,-284,-267,-325])
    return abs(z-axis(np.clip(x,480,2010)))


def sculpt(x,z,h,w,land,pads,atlas):
    wet=w>h
    fault=rift(x,z).astype('f')
    cut=ramp((x-482)/157)*ramp((2008-x)/160)*(1-ramp((fault-114)/57))
    plunge=(1-ramp((np.abs(x-1429)-12)/18))*ramp((z+227)/25)*ramp((-z-137)/21)
    # Lock the cascade and all surveyed foundations. A buried water plane is
    # only a lower bound on the bank. Do not move dry samples into the water.
    plazas=nd.distance_transform_edt(pads<=.994,sampling=STEP)
    hard=(pads>.98)|(abs(pads-.67)<.0001)|~land|((plazas<=13)&(cut>.15))
    from streets import courts
    courts(h,w,atlas,footprint=hard)
    distance=nd.distance_transform_edt(~wet,sampling=STEP).astype('f')
    # Keep the shallow distributary clear where it turns around the bar.
    from river import inlet_arm
    along=-.833*(x+2041)-.553*(z+1480)
    across=.833*(z+1480)-.553*(x+2041)
    arm=(1-ramp((abs(along)-80)/23))*(1-ramp((abs(across-inlet_arm(along))-5)/9))
    scour=.095+.76*ramp((w-h-.54)/1.34)*(1-arm)
    lower=np.where(wet,h-scour,np.minimum(h,w+.06))
    upper=np.where(wet,np.maximum(h,np.minimum(w-.12,h+scour)),1550)
    lower=np.where(hard|(plunge>.55),h,lower)
    upper=np.where(hard|(plunge>.55),h,upper)
    # Keep the large drops concentrated on the inner canyon. Distribute
    # height corrections laterally over the shoulder instead of a seam.
    target=h.copy()
    target+=(blur(h,4.4)-h)*cut*ramp((distance-4)/19)*ramp((fault-14)/23)
    mountain=ramp((h-507)/365)
    chute=ramp((x-1780)/400)*ramp((z-430)/410)*(1-ramp((z-1460)/155))
    stream=chute*(1-ramp((distance-37)/68))
    budget=.789+.593*mountain+.29*stream+7.0*cut+17*plunge
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        def build(name):
            exe=str(Path(tmp)/name)
            subprocess.run(['clang++','-std=c++17','-O3',str(ROOT/(name+'.cpp')),'-o',exe],
                           env={**os.environ,'TMPDIR':tmp},check=True)
            return exe
        build_grade=build('grade')
        top,bottom=grade(build_grade,np.where(land,budget,-1),target,target)
        target=np.clip(np.where(wet,h,.5*(top+bottom)),lower,upper)
        # Fix the rim of a planned court as well as its floor. Propagate
        # any conflict outwards, avoiding a scarp on the last locked cell.
        fixed=hard|wet|(plunge>.55)
        a,b=grade(build_grade,np.where(land,budget,-1),
                  np.where(fixed,h,-4000),np.where(fixed,h,4000))
        target=np.clip(np.where(a<=b,np.clip(target,a,b),target),lower,upper)
        # Reserve a shoulder taper around the footbridge abutment, where
        # the bank falls about ten metres to the mill stream in a short run.
        landing=hard&(w>0)&(pads>.7)&(cut==0)
        k=np.s_[1016:1080,694:779]
        shoulder=nd.distance_transform_edt(~landing[k],sampling=STEP)
        blend=1-ramp((shoulder-9)/9)
        terrace=atlas['world']['sites']['C3']['y']-1.1*shoulder
        fill=np.minimum(upper[k],np.maximum(lower[k],terrace))
        lower[k]=np.where(wet[k],lower[k],lower[k]+(fill-lower[k])*blend)
        target[k]=np.maximum(target[k],lower[k])
        # Directly constrain the two triangular planes in each cell. A
        # central gradient alone misses alternating ridges one vertex wide.
        limit=.932+.571*mountain+.25*stream+6.25*cut+12*plunge
        fields=np.array([target,lower,upper,np.where(land,limit,-1)],dtype='<f4')
        result=subprocess.run([build('facets')],input=fields.tobytes(),stdout=subprocess.PIPE,check=True)
        y=np.frombuffer(result.stdout,dtype='<f4').reshape(h.shape)
    assert np.isfinite(y).all() and np.array_equal(y<w,wet)
    print('Relief finish cut and fill',np.round([(y-h).min(),(y-h).max()],2))
    h[:]=y
