"""Coordinate the shared surface in the 16 by 9 sectors used by Treeline."""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

root = Path(__file__).resolve().parent
atlas = json.loads((root.parent/'docs/data/blueprint.json').read_text())
paths = json.loads((root/'trails.json').read_text())['trails']
revision = json.loads((root/'revision.json').read_text())
for file, digest in revision['sha256'].items():
    assert hashlib.sha256((root/file).read_bytes()).hexdigest()==digest, file


def read(name, dtype='<u2'):
    return np.fromfile(root/name, dtype).reshape(2049,2049)


def tile(x, z):
    assert -4096 <= x < 4096 and -2304 <= z < 2304
    return 16*(8-int((z+2304)//512))+int((x+4096)//512)


def label(index):
    return chr(65+index%16)+str(1+index//16)


def crossings(a,b):
    # Split segments at exact sector boundaries, including very short turns.
    x,z = a['x'],a['z']
    dx,dz = b['x']-x,b['z']-z
    cuts = {0.,1.}
    if dx:
        cuts.update((k-x)/dx for k in range(-3584,4096,512) if 0<(k-x)/dx<1)
    if dz:
        cuts.update((k-z)/dz for k in range(-1792,2304,512) if 0<(k-z)/dz<1)
    times = sorted(cuts)
    for start,end in zip(times,times[1:]):
        t = (start+end)*.5
        yield tile(x+t*dx,z+t*dz)


sites, doors, walks = [[set() for _ in range(144)] for _ in range(3)]
for key,s in atlas['world']['sites'].items():
    sites[tile(s['x'],s['z'])].add(key)
for b in atlas['production']['buildings']:
    doors[tile(*b['doorXZ'])].add(b['id'])
for path in paths:
    points = path['points']
    for a,b in zip(points,points[1:]):
        for k in crossings(a,b):
            walks[k].add(path['id'])

land = read('Land.u8','u1')>0
height, water = [read(name+'.raw')*(1600/65535) for name in ['Relief','Water']]
solid = land[:-1,:-1]&land[1:,:-1]&land[:-1,1:]&land[1:,1:]
# Approximate relief and water at cell centres from the four corners.
def centres(field):
    return .25*(field[:-1,:-1]+field[:-1,1:]+field[1:,:-1]+field[1:,1:])
height,water=map(centres,(height,water))
# A 512 m row does not divide evenly into 2.25 m terrain cells. Assign
# cells by centre, never slice, duplicate or re-interpolate the relief.
z,x = np.ogrid[:2048,:2048]
ids = 16*(8-((z+.5)*2.25//512).astype(int)) + x//128
counts = np.bincount(ids[solid],minlength=144)
assert int(counts.sum())==solid.sum()
assert abs(counts.sum()*9e-6-json.loads((root/'coast.json').read_text())['solid_area_km2']) < .00005
assert [sum(map(len,v)) for v in (sites,doors)] == [39,96]
assert len(set().union(*walks)) == 25
assert tile(-4096,-2304)==128 and tile(0,0)==72 and tile(4095,2303)==15
with (root/'tiles.csv').open('w') as stream:
    out=csv.writer(stream,lineterminator='\n')
    out.writerow(['tile','west_x','south_z','east_x','north_z','solid_cells','area_m2',
                  'min_m','max_m','wet_cells','site_ids','door_ids','walks'])
    for i, count in enumerate(counts):
        west,south = i%16*512-4096, 1792-i//16*512
        k = np.s_[(8-i//16)*2048//9:(9-i//16)*2048//9+1, i%16*128:i%16*128+128]
        inside = (ids[k]==i)&solid[k]
        y = height[k][inside]
        limits = [round(float(y.min()),2),round(float(y.max()),2)] if count else ['','']
        assert len(y)==count
        out.writerow([label(i),west,south,west+512,south+512,count,count*9,*limits,
                      int(np.sum(water[k][inside]>y)),*[' | '.join(sorted(v[i])) for v in (sites,doors,walks)]])
print('Sectors:', len(counts), 'with terrain:', int((counts>0).sum()), 'area in m²:', int(counts.sum()*9))
