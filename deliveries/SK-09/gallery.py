"""Self-contained contact views and orchard workbench assembly, never exported as game content."""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
def person(c):
 # 1.75 m marked mannequin, facing -Y. No character design or export.
 mesh=Part('ScaleDummy',c)
 x,y,z=c
 for a in [-1,1]:
  mesh.beam((x+a*.134,y,.05),(x+a*.119,y,.92),.126,.143,'blue',.035)
  mesh.box((x+a*.134,y-.045,.058),(.126,.239,.116),'blue',.025,long=1)
  mesh.beam((x+a*.236,y,1.391),(x+a*.305,y-.053,.832),.102,.092,'blue',.028)
 mesh.beam((x,y,.817),(x,y,1.413),.356,.238,'blue',.061,wx=1.15)
 mesh.lathe((x,y,0),[(.071,1.37),(.068,1.467),(.121,1.536),(.118,1.67),(.071,1.75)],'blue',12)
 scale=mesh.obj(None);scale.data.materials[0]=mat('Review mannequin',(.084,.143,.203))

def iso(asset):
 clean();root=import_model(asset);sc=stage_lights()
 lamp=asset=='LMP-01';target=(0,0,.212) if lamp else (0,0,.456);dim=.525 if lamp else 1.945
 sc.cycles.samples=20
 render(asset+'-beauty',target,dim,17 if lamp else 24,10 if lamp else 27,628 if lamp else 882,772 if lamp else 620)
 sc.cycles.samples=8
 for a,k in [(0,'front'),(90,'side'),(180,'rear')]:
  render(asset+'-'+k,target,dim*.975,a,0,264 if lamp else 470,426 if lamp else 284)
 wire();render(asset+'-wire',target,dim,18 if lamp else 24,10 if lamp else 27,403 if lamp else 614,498 if lamp else 432)
def proof():
 clean();r=import_model('AGR-04');sc=stage_lights()
 sc.cycles.samples=15
 bpy.data.objects['Drawer'].location.y-=.294
 render('Draw',(0,-.07,.464),1.988,24,25,844,650)
 render('Scion',(0,-.035,.848),1.04,0,66,848,455)
def galleries():
 for tok in sys.argv[sys.argv.index('--')+1:]:
  if tok=='proof':proof()
  else:iso(tok)
if __name__=='__main__':galleries()

