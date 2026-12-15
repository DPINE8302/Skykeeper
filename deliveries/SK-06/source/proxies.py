"""Produce independent collision files. Disable renderers; import trigger volumes separately."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'make.py').read_text().split("exec((D/'source'/'fork.py')")[0])
exec((P/'export.py').read_text().split('def run(')[0])
(D/'collision').mkdir(exist_ok=True)
def proxy(name,par,k,center,size,a='z',n=12):
 m=Build()
 if len(size)==3:m.box(O,size,k)
 else:m.cyl(O,a,*size,n,k)
 o=m.solid(name,par,center);o['proxy']=k;o['trigger']=k=='Trigger';o['sourceSocket']=par.name;return o
def clear():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def store(code,par):export_file(D/'collision'/('OPT-'+code+'_COL.glb'),par)
clear();dish=empty('Dish')
proxy('COL_Plate',dish,'Motion',(0,0,.217),(2.518,.66),n=32)
proxy('COL_Rear',dish,'Motion',(0,0,-.256),(.69,.40),n=12)
store('01',dish)
clear();fork=empty('Saddle');yaw=empty('Yaw_Y',par=fork);tilt=empty('Tilt_X',(0,3.42,0),yaw)
proxy('COL_Foot',fork,'Fixed',(0,.17,0),(3,.34,1.5))
proxy('COL_Keel',yaw,'Motion',(0,.68,0),(2.49,.55,.88))
for n,k in [(-1,'L'),(1,'R')]:proxy('COL_Arm_'+k,yaw,'Motion',(n*.91,2.30,0),(.49,2.90,.525))
proxy('COL_Drive',yaw,'Motion',(1.338,2.31,0),(.34,3.38,1.176))
proxy('COL_Trunnion',tilt,'Motion',(0,0,0),(.169,1.252),'x')
proxy('COL_Neck',tilt,'Motion',(0,0,.125),(.257,.79))
proxy('USE_Control',yaw,'Trigger',(1.952,1.27,0),(.88,1.1,1.1))
store('02',fork)
clear();mount=empty('Receiver');yaw=empty('Receiver_Y',par=mount)
proxy('COL_Base',mount,'Fixed',(0,.26,0),(1.078,.52),'y',8)
proxy('COL_Guard',yaw,'Motion',(0,.955,0),(.878,.854),'y')
proxy('COL_Lens',yaw,'Motion',(0,1.681,0),(.48,.632),'y',8)
proxy('USE_Mount',yaw,'Trigger',(0,.863,-1.26),(.86,.93,.70))
store('04',mount)
