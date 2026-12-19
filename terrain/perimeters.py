"""Compare exterior ground at the sides and rear with the planned floor."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import map_coordinates

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
atlas=json.loads((Path(__file__).resolve().parents[1]/'docs/data/blueprint.json').read_text())
h=np.fromfile(root/'Relief.raw','<u2').reshape(2049,2049)*(1600/65535)
rows=[]
for b in atlas['production']['buildings']:
    if b['foundation'] in ['Pier deck','Cavern insert']: continue
    a=np.deg2rad(b['yawIn'])
    r,s=b['width']/2,b['depth']/2
    u,v=np.mgrid[-r-20:r+20.1:.5,-s-20:s+20.1:.5]
    x=b['centre'][0]+u*np.cos(a)+v*np.sin(a)
    z=b['centre'][1]-u*np.sin(a)+v*np.cos(a)
    d=np.hypot(np.maximum(0,abs(u)-r),np.maximum(0,abs(v)-s))
    y=map_coordinates(h,[(z+2304)/2.25,(x+4096)/4],order=1)-b['y']
    row=[b['id'],b['foundation']]
    for radius in [5,10,20]:
        section=y[(d>0)&(d<=radius)]
        row.extend([round(float(section.min()),2),round(float(section.max()),2)])
    rows.append(row)
assert len(rows)==90
for radius,k in [(5,2),(10,4),(20,6)]:
    ordinary=[(max(abs(r[k]),abs(r[k+1])),r[0]) for r in rows if r[1]!='Cliff gallery']
    print(radius,'m, largest non-gallery changes',sorted(ordinary,reverse=True)[:5])
print('Gallery sections', [r for r in rows if r[1]=='Cliff gallery'])
if len(sys.argv)==1:
    assert all(max(abs(r[4]),abs(r[5]))<=2.5 for r in rows), 'Check outer foundation grades'
    with open(root/'perimeters.csv','w') as out:
        writer=csv.writer(out,lineterminator='\n')
        writer.writerow(['id','foundation','low_5m','high_5m','low_10m','high_10m','low_20m','high_20m'])
        writer.writerows(rows)
