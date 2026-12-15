"""Independent conservative motion test pieces; keep the fine orbit wires and relief out of native physics."""
from pathlib import Path
P=Path(__file__).resolve().parent
for script in ['foundation','export','orbits']:exec((P/(script+'.py')).read_text())
def item(n,p,k,origin,d,axis='y',sides=16):
 m=Build()
 if len(d)==3:m.box(O,d,k,axis)
 else:m.cyl(O,axis,d[0],d[1],sides,k)
 o=m.solid(n,p,origin);o['proxy']=k;o['trigger']=k=='Trigger';o['sourceSocket']=p.name
root=empty('AST-03_COL');f=D/'collision'/'AST-03_COL.glb'
for n,y,r,d in [('Bed',.078,.49,.156),('Plinth',.327,.372,.377),('Seat',.615,.208,.253),('Table',.780,.70,.08),('Axle',1.012,.034,.4),('Sun',1.385,.189,.426)]:
 item('COL_'+n,root,'Fixed',y*Y,(r,d),'y',24 if n in ['Table','Bed'] else 12)
for i,(name,r,h,planet,R,a)in enumerate(paths):
 t=X*cos(radians(a))-Z*sin(radians(a));u=Y;v=t.cross(u)
 p=empty(name,h*Y,root)
 item('COL_'+name+'_Arm',p,'Motion',.5*(.052+r)*v,(.034,.032,r-.052),(t,u,v))
 item('COL_'+name+'_Post',p,'Motion',r*v+.5*(planet-h)*Y,(.020,planet-h),'y',10)
 item('COL_'+name+'_Body',p,'Motion',r*v+(planet-h)*Y,(R+.005,2*R+.012),'y',12)
p=empty(reader,.854*Y,root)
item('COL_Pointer',p,'Motion',.339*Z,(.047,.021,.558),'z')
item('USE_Band',root,'Trigger',(0,.842,.958),(.566,.482,.462),'z')
export_file(f,root)
