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
def chain(prefix,parent,k,r,R,mid,width,n):
 import math
 # Polygonal ring envelope; each child is a convex box. No disk across an opening.
 for i in range(n):
  u,v,z=radial(tick(i,n))
  item('COL_'+prefix+'_%02d'%i,parent,k,(r+R)*.5*u+mid*Z,(R-r,2*R*math.tan(pi/n),width),(u,v,z))
for code in ['AST-07','AST-09']:
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 root=empty(code+'_COL')
 if code=='AST-07':
  halo=empty('Halo_Z',.085*Z,root);w=empty('Witness_Z',.110*Z,root)
  for s,c in [(-1,'A'),(1,'B')]:
   item('COL_End_'+c,root,'Fixed',s*1.321*Y,(.300,.358,.25))
   item('COL_Jamb_'+c,root,'Fixed',s*.099*X-.023*Z,(.100,2.284,.166))
   item('COL_Slit_'+c,root,'Fixed',s*.032*X,(.036,2.284,.037))
  chain('Halo',halo,'Motion',.084,.130,0,.023,12)
  chain('Witness',w,'Motion',.031,.069,0,.020,8)
  item('USE_Slit',root,'Trigger',-.166*Y+.307*Z,(.479,.492,.333))
 else:
  sector=empty('Sector_Z',-.005*Z,root);fine=empty('Fine_Z',.05*Z,root)
  chain('Fixed',root,'Fixed',.261,.297,-.022,.104,20)
  chain('Bore',root,'Fixed',.015,.026,0,.15,8)
  for j in range(4):
   t,v,z=radial(pi*.25+j*pi*.5);item('COL_Cross_%d'%j,root,'Fixed',.150*t-.058*Z,(.242,.028,.024),(t,v,z))
  item('COL_Flag',root,'Fixed',.268*Y+.043*Z,(.050,.060,.031))
  chain('Sector',sector,'Motion',.176,.245,0,.042,16)
  chain('Sector_Hub',sector,'Motion',.041,.096,0,.039,12)
  for j in range(8):
   t,v,z=radial(tick(j,8));item('COL_Sector_B%d'%j,sector,'Motion',.141*t,(.105,.042,.026),(t,v,z))
  chain('Fine',fine,'Motion',.041,.089,.001,.023,12)
  item('USE_Wheel',root,'Trigger',-.161*Y+.256*Z,(.534,.357,.331))
 export_file(D/'collision'/(code+'_COL.glb'),root)
