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
def scene():
 clean();stage_lights()
 import_model(1,pos=(-.32,.08,0),angle=3)
 import_model(2,pos=(-1.253,-.981,0),angle=15)
 import_model(3,pos=(1.25,.27,0),angle=-14)
def iso(asset):
 clean();import_model(asset);stage_lights()
 target,dim=[((0,.08,1.127),3.4),((0,0,.186),.615),((0,0,1.232),2.97)][asset-1]
 sc=bpy.context.scene;sc.cycles.samples=30
 render(f'AGR-0{asset}-beauty',target,dim,25 if asset!=3 else 31,15 if asset==1 else 18 if asset==2 else 7,830 if asset!=3 else 560,816)
 sc.cycles.samples=9
 for angle,s in [(0,'front'),(90,'side'),(180,'rear')]:
  render(f'AGR-0{asset}-'+s,target,dim*.936,angle,0,408 if asset!=3 else 236,416)
 wire();render(f'AGR-0{asset}-wire',target,dim,25 if asset!=3 else 31,15 if asset!=3 else 7,514 if asset!=3 else 344,515)
def kit():
 scene();sc=bpy.context.scene;sc.cycles.samples=32
 render('Workshop',(0,0,1.105),4.80,23,12,1392,1000)
 person((-2,.02,0));sc.cycles.samples=15;render('Scale',(-.39,0,1.19),5.19,9,7,1000,616)
def group():
 for L in [0,1,2]:
  clean();stage_lights();import_model(1,L,(-.28,0,0));import_model(2,L,(-1.13,-.91,0));import_model(3,L,(1.34,.16,0))
  bpy.context.scene.cycles.samples=10
  render('LOD'+str(L),(0,0,1.16),4.65,28,12,592,416)
if __name__=='__main__':
 for token in sys.argv[sys.argv.index('--')+1:]:
  if token=='kit':kit()
  elif token=='group':group()
  else:iso(int(token))

