"""Cross-section and slope checks from the saved game grids, in world metres."""
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import distance_transform_edt

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent


def grid(name):
    return np.fromfile(root/name,'<u2').reshape(2049,2049)*(1600/65535)


h,w=grid('Relief.raw'),grid('Water.raw')
wet=w>h
z,x=np.ogrid[-2304:2304:2049j,-4096:4096:2049j]
distance=distance_transform_edt(~wet,sampling=(2.25,4))
slope=np.degrees(np.arctan(np.hypot(*np.gradient(h,2.25,4))))
# Follow the north bank as the river moves. Measure from the last wet vertex
# of the southern loop, not from a fixed height or from the centreline.
i=int((4096-2240)/4)
j=np.flatnonzero(wet[:,i] & (z[:,0]<-760))[-1]
rise=h[j+15,i]-w[j,i]
print(f'X -2240 m, shore Z {z[j,0]:.2f} m, rise {rise:.2f} m in 33.75 m')
for label,left,right,south,north in [('orchard',-2590,-2010,-960,-620),
                                     ('rapids',-2050,-1550,-1350,-755)]:
    region=(x>=left)&(x<=right)&(z>=south)&(z<=north)
    for width in (25,90):
        a=slope[region & ~wet & (distance<width)]
        print(f'{label} {width} m, n={len(a)}, P95 {np.percentile(a,95):.2f}°, '
              f'max {a.max():.2f}°, above 30° {100*np.mean(a>30):.2f}%')
        if label=='orchard' and len(sys.argv)==1:
            assert 0<rise<6 and a.max()<25, 'Review the walking bank in view 3'
