"""Two companion direction studies: exact rear and a low-lens perspective."""
from pathlib import Path
import sys,os,math,json
sys.path.insert(0,str(Path.cwd()/'Source'))
from inspect_blender import *
for name in sys.argv[sys.argv.index('--')+1:]:
    sc=reset();ob=load(name,0);light();floor()
    mx=max(ob.dimensions.x,ob.dimensions.y);mz=ob.dimensions.z
    mid=mz*.49
    cam=camera(sc,(0,9,mid+(1.34 if name=='FLR2-09' else 4.7)),(0,0,mid),mx*1.2)
    w=int(os.getenv('RES',640))
    render(sc,name+'_rear',w,w)
    cam.data.type='PERSP';cam.data.lens=52.
    cam.location=(-1.02*mx,-1.65*mx,mid+mx*(.52 if name=='FLR2-09' else 1.1))
    point(cam,(0,0,mid))
    render(sc,name+'_perspective',w,w)

