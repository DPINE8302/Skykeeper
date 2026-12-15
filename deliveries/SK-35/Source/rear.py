"""Two companion direction studies: exact rear and a low-lens perspective."""
from pathlib import Path
import sys,os,math,json
sys.path.insert(0,str(Path.cwd()/'Source'))
from inspect_blender import *
for name in sys.argv[sys.argv.index('--')+1:]:
    sc=reset();ob=load(name,0);light();floor()
    mx=mz=ob.dimensions.z
    mid=mz*.49
    cam=camera(sc,(0,23,mid+1.3),(0,0,mid),mx*1.2)
    w=int(os.getenv('RES',640))
    render(sc,name+'_rear',int(w*(.49 if name=="TRE-04" else .92)),w)
    cam.data.type='PERSP';cam.data.lens=52.
    cam.location=(-1.02*mx,-1.65*mx,mid-mx*.26)
    point(cam,(0,0,mid))
    render(sc,name+'_perspective',int(w*(.49 if name=="TRE-04" else .92)),w)

