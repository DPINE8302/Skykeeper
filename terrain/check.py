"""Measure serialized ground at every parcel and across the capital ascent."""
import csv, json, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd

root = Path(__file__).resolve().parent
atlas = json.loads((root.parent/'docs/data/blueprint.json').read_text())
for file,sha in json.loads((root/'revision.json').read_text())['sha256'].items():
    assert hashlib.sha256((root/file).read_bytes()).hexdigest()==sha,file


def grid(name):
    return np.fromfile(root/name,'<u2').reshape(2049,2049)*(1600/65535)


h,w = grid('Relief.raw'),grid('Water.raw')
def sample(field,x,z):
    return nd.map_coordinates(field,[(np.atleast_1d(z)+2304)/2.25,(np.atleast_1d(x)+4096)/4],order=1)


rows=[]
for b in atlas['production']['buildings']:
    u,v = np.mgrid[-b['width']/2:b['width']/2+.1:.5,-b['depth']/2:b['depth']/2+.1:.5]
    a = np.deg2rad(b['yawIn'])
    x = b['centre'][0]+u*np.cos(a)+v*np.sin(a)
    z = b['centre'][1]-u*np.sin(a)+v*np.cos(a)
    level = sample(h,x,z)
    door = sample(h,*b['doorXZ'])[0]
    wet = np.sum(sample(w,x,z)>level)
    status = 'grade'
    if b['foundation']=='Pier deck':status='pier'
    elif b['foundation']=='Cavern insert':status='underground'
    elif wet or np.max(abs(level-b['y']))>.16 or abs(door-b['y'])>.16:status='review'
    rows.append([b['id'],b['site'],b['foundation'],b['y'],round(level.min(),2),round(level.max(),2),round(door,2),wet,status])
    if status!='grade':print(rows[-1])
with open(root/'parcels.csv','w') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(['id','site','foundation','floor_m','min_ground_m','max_ground_m','door_ground_m','submerged_samples','status'])
    writer.writerows(rows)
print('at grade',sum(row[-1]=='grade' for row in rows))
for key in ['K1','K2','K3','K4','K5']:
    s=atlas['world']['sites'][key]
    print(key,sample(h,s['x'],s['z']))
