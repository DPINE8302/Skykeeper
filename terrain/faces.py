"""Measure every solid triangle, shared edge and rim on the serialized surface."""
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy import ndimage as nd
from finish import rift

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
for file,sha in json.loads((root/'revision.json').read_text())['sha256'].items():
    assert hashlib.sha256((root/file).read_bytes()).hexdigest()==sha,file


def corners(t):
    return t[:-1,:-1],t[1:,:-1],t[:-1,1:],t[1:,1:]


def full(t):
    a,b,c,d=corners(t)
    return a&b&c&d


def normal(dx,dz):
    # SW to NE split, same orientation as the saved Unity collider.
    v=np.array([-dx/4,np.ones_like(dx),-dz/2.25])
    return v/np.sqrt((v*v).sum(axis=0))


def turn(n,m):
    return np.degrees(np.arccos(np.clip((n*m).sum(axis=0),-1,1)))


def slopes(n):
    return np.degrees(np.arccos(n[1].clip(0,1)))


land=np.fromfile(root/'Land.u8','u1').reshape(2049,2049)>0
h,w=[np.fromfile(root/(n+'.raw'),'<u2').reshape(2049,2049).astype('f')*(1600/65535)
     for n in ('Relief','Water')]
solid=full(land)
assert not (solid[[0,-1]].any() or solid[:,[0,-1]].any())
assert nd.label(solid)[1]==1 and np.array_equal(nd.binary_fill_holes(solid),solid)
assert (h[land]>0).all() and (h[land]<1600).all() and not np.any((w>0)&~land)
# Only the SW-NE diagonal connects wet vertices in a shared quad. Opposite
# diagonal contact alone cannot keep water continuous through a constriction.
wet=w>h
links=np.array([[1,1,0],[1,1,1],[0,1,1]])
assert nd.label(wet,links)[1]==3
assert not np.any(wet&~nd.binary_erosion(w>0,np.ones((3,3))))
water=~full(~wet)
assert not np.any(water&~solid)
a,b,c,d=corners(h)
se,nw=normal(c-a,d-c),normal(d-b,b-a)
east,north=np.roll(solid,-1,axis=1),np.roll(solid,-1,axis=0)
# One diagonal per cell, then the north and east edge exactly once.
change=turn(se,nw)
change=np.maximum(change,np.where(north,turn(nw,np.roll(se,-1,axis=1)),0))
change=np.maximum(change,np.where(east,turn(se,np.roll(nw,-1,axis=2)),0))
slope=np.maximum(slopes(se),slopes(nw))
rim=solid&~nd.binary_erosion(solid)
edge_count=2*int((solid&~east).sum()+(solid&~north).sum())
shared=int(solid.sum()+(solid&east).sum()+(solid&north).sum())
assert 3*2*solid.sum()==2*shared+edge_count
# Region classification is fixed in world space, independent of steepness.
z,x=np.ogrid[-2302.875:2304:2.25,-4094:4096:4]
fault=(x>465)&(x<2050)&(rift(x,z)<183)
ordinary=solid&~fault
stats={}
for name,mask in [('all',solid),('outside_fracture',ordinary),('fracture',solid&fault),
                  ('rim',rim),('water_contact',ordinary&water),('dry_below_600',ordinary&~water&(a<600))]:
    angles=slope[mask]
    bends=change[mask]
    stats[name]=dict(cells=int(mask.sum()),max_slope_deg=round(float(angles.max()),3),
        max_turn_deg=round(float(bends.max()),3),over_60_deg=int((angles>60).sum()),
        turns_over_90=int((bends>90).sum()))
    print(name,stats[name])
print('triangles',solid.sum()*2,'shared edges',shared,'rim edges',edge_count)
rows=[]
with open(root/'tiles.csv') as f:
    tiles=list(csv.DictReader(f))
for k,t in enumerate(tiles):
    col,row=k%16,8-k//16
    j0,j1=[int(np.ceil(u*512/2.25-.5)) for u in [row,row+1]]
    i0=col*128
    band=np.s_[j0:j1,i0:i0+128]
    inside=solid[band]
    count=int(inside.sum())
    assert count==int(t['solid_cells'])
    values=[t['tile'],count*2,int(rim[band].sum()),int((inside&fault[band]).sum())]
    if not count:
        rows.append(values+['']*7)
        continue
    v=slope[band][inside]
    j,i=np.unravel_index(np.argmax(inside*slope[band]),inside.shape)
    nonfault=slope[band][inside&~fault[band]]
    def rounded(value):
        return round(float(value),3)
    rows.append(values+[rounded(np.percentile(v,95)),rounded(v.max()),rounded(change[band][inside].max()),
        rounded(nonfault.max()) if len(nonfault) else '',int((v>60).sum()),int(x[0,i0+i]),float(z[j0+j,0])])
assert len(rows)==144 and sum(r[1] for r in rows)==2*solid.sum()
if len(sys.argv)==1:
    assert slope[ordinary].max()<60 and change[ordinary].max()<60
    assert slope[rim].max()<40 and change[rim].max()<34
    assert slope[solid].max()<87.5 and change[solid].max()<90
    assert stats['dry_below_600']['max_slope_deg']<55
    with open(root/'faces.csv','w') as out:
        writer=csv.writer(out,lineterminator='\n')
        writer.writerow(['tile','triangles','rim_cells','fracture_cells','p95_cell_peak_deg',
            'max_slope_deg','max_turn_deg','max_outside_fracture_deg','cells_over_60','steepest_x','steepest_z'])
        writer.writerows(rows)
