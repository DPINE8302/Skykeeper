"""Self-contained contact views and the harvest service, never exported as game content."""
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

recipes={'FUR-01':((0,0,.401),2.25,808,609),'FUR-02':((0,0,.444),1.172,688,789),'KIT-04':((0,0,.066),.435,764,557)}
def iso(asset,proof=False):
 clean();root=import_model(asset);sc=stage_lights()
 target,dim,w,h=recipes[asset]
 sc.cycles.samples=5 if proof else 36
 render(asset+('-early' if proof else '-beauty'),target,dim,27,25 if asset=='FUR-01' else 16 if asset=='FUR-02' else 32,int(w*.72) if proof else w,int(h*.72) if proof else h)
 if proof:return
 sc.cycles.samples=6
 for a,k in [(0,'front'),(90,'side'),(180,'rear')]:
  render(asset+'-'+k,target,dim*1.,a,0,int(w*.52),int(h*.52))
 wire();render(asset+'-wire',target,dim,27,23 if asset.startswith('FUR') else 13,int(w*.78),int(h*.78))
if __name__=='__main__':
 for tok in sys.argv[sys.argv.index('--')+1:]:
  iso(tok.lstrip('!'),tok.startswith('!'))

