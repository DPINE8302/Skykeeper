"""Audit every dry land sample by drainage, height and distance from water."""
import csv
from pathlib import Path
import sys

import numpy as np
from scipy import ndimage as nd

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
h,w=[np.fromfile(root/(name+'.raw'),'<u2').reshape(2049,2049)*(1600/65535) for name in ['Relief','Water']]
land=np.fromfile(root/'Land.u8','u1').reshape(h.shape)>0
z,x=np.ogrid[-2304:2304:2049j,-4096:4096:2049j]
wet=w>h
dry=nd.binary_erosion(land,np.ones((3,3)))&~wet
distance,where=nd.distance_transform_edt(~wet,sampling=(2.25,4),return_indices=True)
stage=w[tuple(where)]
nearest_x=where[1]*4-4096
nearest_z=where[0]*2.25-2304
slope=np.degrees(np.arctan(np.hypot(*np.gradient(h,2.25,4))))
# Classify the nearest wet pixel, so every interior dry sample belongs to a reach.
labels=np.full(h.shape,6,dtype=np.uint8)
labels[stage<318]=5
labels[(nearest_z>-240)&(nearest_x < -750)]=4
labels[stage>=545]=3
labels[(nearest_z>1490)&(stage>905)]=2
labels[(nearest_x<-2000)&(nearest_z>0)]=1
labels[(nearest_z<-700)&(nearest_x>0)]=0
labels[(nearest_x>1300)&(nearest_z<-130)&(nearest_z>-500)]=7
labels[(nearest_x>1380)&(nearest_x<1500)&(nearest_z<=90)&(nearest_z>=-130)]=7
records=[]
names=['Observatory','Harbour','Tarn','Alpine river','Mill','Lower river','Mid river','Gorge']
for i,name in enumerate(names+['All']):
    region=dry if name=='All' else dry&(labels==i)
    for lo,hi in [(0,30),(30,120),(120,320),(320,np.inf)]:
        k=region&(distance>=lo)&(distance<hi)
        a=slope[k]
        if not a.size: continue
        pct=np.percentile(a,[50,95,100])
        records.append([name,lo,hi if np.isfinite(hi) else 'open',a.size]+[round(float(v),2) for v in (*pct,100*(a>30).mean(),100*(a>45).mean())])
assert sum(r[3] for r in records if r[0]!='All')==dry.sum()
for row in records: print(*row)
# Repeat the eastward shot just south of the centre of Observatory lake.
row=round(1024-1140/2.25)
col=np.flatnonzero(wet[row])[-1]
rise=h[row,col+25]-w[row,col]
print(f'East transect from X {(col-1024)*4}, Z {(row-1024)*2.25}, rise over 100 m = {rise:.2f} m')
if len(sys.argv)==1:
    assert 0<rise<25
    # No submerged vertex may border an absent water quad.
    assert not np.any(wet&~nd.binary_erosion(w>0,np.ones((3,3))))
    assert nd.label(wet,np.ones((3,3)))[1]==3,'Check continuity of the channels and two main lakes'
    assert all(row[6]<26 for row in records if row[0]=='Observatory' and row[1]<120)
    assert all(row[7]<12 for row in records if row[0]=='All' and row[1]<120)
    limits={'All':4, 'Alpine river':13, 'Tarn':29}
    for row in records:
        if row[1]==320 and row[0] in limits:
            assert row[8]<limits[row[0]], 'Check steep upland share for '+row[0]
    with open(root/'sections.csv','w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['region','from_m','to_m_exclusive','dry_points','median_deg','p95_deg','max_deg','pct_over_30','pct_over_45'])
        writer.writerows(records)
