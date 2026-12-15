"""Two companion direction studies: exact rear and a low-lens perspective."""
from pathlib import Path
import sys,os,math,json
sys.path.insert(0,str(Path.cwd()/'Source'))
from inspect_blender import *
for name in sys.argv[sys.argv.index('--')+1:]:
    sc=reset();ob=load(name,0);light();floor()
    mx=mz=ob.dimensions.z
    mid=mz*.49;x=sum(t[0] for t in ob.bound_box)/8;y=sum(t[1] for t in ob.bound_box)/8
    cam=camera(sc,(x,23,mid+.3),(x,y,mid),mx*1.22)
    w=int(os.getenv('RES',640))
    render(sc,name+'_rear',w,w)
    cam.data.type='PERSP';cam.data.lens=52.
    cam.location=(x-1.02*mx,y-1.65*mx,mid-mx*.26)
    point(cam,(x,y,mid))
    render(sc,name+'_perspective',w,w)

