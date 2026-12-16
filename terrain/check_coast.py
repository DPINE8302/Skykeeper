"""Validate the connected, playable footprint using Unity's four-corner rule."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd

root=Path(__file__).resolve().parent
world=json.loads((root.parent/'docs/data/blueprint.json').read_text())['world']
m=np.fromfile(root/'Land.u8','u1').reshape(2049,-1)>0
water=np.fromfile(root/'Water.raw','<u2').reshape(2049,-1)>0
ground=m[:-1,:-1]&m[1:,:-1]&m[:-1,1:]&m[1:,1:]
_,count=nd.label(ground)
assert count==1 and nd.binary_fill_holes(ground).sum()==ground.sum()
assert not (ground[[0,-1]].any() or ground[:,[0,-1]].any())
z,x=np.nonzero(ground)
distance=nd.distance_transform_edt(ground,sampling=(2.25,4))
def clearance(p):
    return distance[int((p['z']+2304)/2.25),int((p['x']+4096)/4)]
sites={k:clearance(p) for k,p in world['sites'].items()}
paths=json.loads((root/'trails.json').read_text())['trails']
walk=min(clearance(p) for trail in paths for p in trail['points'])
wet=distance[water[:-1,:-1]].min()
assert min(sites.values())>120 and walk>70 and wet>80
summary=dict(connected_components=count,solid_area_km2=round(float(ground.sum())*9e-6,4),
             occupied_percent_of_bounds=round(100*float(ground.sum())/((np.ptp(x)+1)*(np.ptp(z)+1)),2),
             nearest_site=min(sites,key=sites.get),min_site_margin_m=round(float(min(sites.values())),1),
             min_trail_vertex_margin_m=round(float(walk),1),min_water_grid_margin_m=round(float(wet),1))
print(json.dumps(summary,indent=2))
(root/'coast.json').write_text(json.dumps(summary,indent=2)+'\n')
