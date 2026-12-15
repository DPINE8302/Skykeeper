"""Collision proposals. All movable proxies intentionally simplify the fine engraving."""
from pathlib import Path
P=Path(__file__).resolve().parent
for s in ('foundation','export','engrave'):exec((P/(s+'.py')).read_text())
(D/'collision').mkdir(exist_ok=True)
def item(n,p,k,origin,d,axis='z',sides=16):
 m=Build()
 if len(d)==3:m.box(O,d,k,axis)
 else:m.cyl(O,axis,d[0],d[1],sides,k)
 o=m.solid(n,p,origin);o['proxy']=k;o['trigger']=k=='Trigger';o['sourceSocket']=p.name
for code in ['AST-04','AST-06']:
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 root=empty(code+'_COL')
 if code=='AST-04':
  sky=empty('Sky_Z',O,root);ptr=empty('Cursor_Z',.079*Z,root)
  item('COL_Back',root,'Fixed',-.073*Z,(.735,.054),'z',28)
  for j in range(16):
   u,v,z=radial(tick(j,16))
   item('COL_Rim_%02d'%j,root,'Fixed',.670*u,(.144,.263,.111),(u,v,z))
  item('COL_Disc',sky,'Motion',O,(.581,.070),'z',28)
  item('COL_Reader',ptr,'Motion',.176*Y,(.082,.887,.025),'z')
  item('COL_Hub',ptr,'Motion',O,(.080,.040),'z')
  item('USE_Sky',root,'Trigger',-.39*Y+.333*Z,(.805,.678,.425),'z')
 else:
  scale=empty('Scale_Y',.103*Y,root);bridge=empty('Bridge_Y',.146*Y,root)
  item('COL_Plinth',root,'Fixed',.038*Y,(.273,.076),'y',20)
  for j in range(12):
   u=X*cos(tick(j,12))-Z*sin(tick(j,12));v=Y;w=u.cross(v)
   item('COL_Rail_%02d'%j,root,'Fixed',.275*w+.085*Y,(.139,.036,.036),(u,v,w))
  item('COL_Turn',scale,'Motion',O,(.242,.028),'y',24)
  item('COL_Dial',bridge,'Motion',O,(.060,.039),'y')
  item('COL_Frame',bridge,'Motion',O,(.056,.022,.528),'z')
  for s,l in [(-1,'A'),(1,'B')]:
   o=.164*s*Z
   item('COL_Support_'+l,bridge,'Motion',o+.032*Y,(.069,.086,.029),'z')
   for j in range(8):
    u,v,w=radial(tick(j,8))
    item('COL_Loop_'+l+str(j),bridge,'Motion',o+.111*Y+.035*u,(.015,.026,.032),(u,v,w))
  item('USE_Felt',root,'Trigger',.109*Y+.484*Z,(.439,.336,.334),'z')
 export_file(D/'collision'/(code+'_COL.glb'),root)
