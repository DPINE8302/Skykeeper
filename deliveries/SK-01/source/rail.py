# Reconstruct all three LOD rail runs from the parameterisation in source/build.py.
# Verify rail anchor alignment and overlap with the upper and lower bands.
from math import *
from pathlib import Path
import json
def beam(z):
    q=max(0,abs(z)-1.65)/(3.77 if z>=0 else 3.73)
    return 2.-(1.91 if z>=0 else 1.47)*q**(1.95 if z>=0 else 2.45)
def sheer(z):
    return .70+(.64 if z>=0 else .44)*(abs(z)/5.42)**4
def rail(z):return beam(z)-.094,sheer(z)-.315*abs(z/5.42)**3
def run(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
report={}
for l in range(3):
    stats=[]
    for a,b in [(-5.34,.2),(1.6,5.34),(-5.34,5.34)]:
        n=max(3,round((b-a)*[2.3,1.45,.82][l]))
        span=run(a,b,n)
        for z in run(a+.054,b-.054,max(1,round((b-a)/[.92,1.23,2.4][l]))):
            u=(z-a)*n/(b-a); k=floor(u);t=u-k
            w,h=rail(z);p0=rail(span[k]);p1=rail(span[k+1])
            xc,hc=[x*(1-t)+y*t for x,y in zip(p0,p1)]
            def overlap(a,b,c,d):return min(b,d)-max(a,c)
            stats.append(dict(x=z,bulwark=overlap(h+.33-.2345,h+.33+.2345,hc+.11-.1275,hc+.11+.1275),
              socket=overlap(h+.33-.2345,h+.33+.2345,hc+.576-.053,hc+.576+.053),
              lowerGrip=overlap(w-.0565,w+.0565,xc-.055,xc+.055),
              upperGrip=overlap(w-.0565,w+.0565,xc-.079,xc+.079)))
    report['LOD'+str(l)]={'posts':len(stats),'minimum_axial_overlap_m':{k:round(min(x[k] for x in stats),6) for k in ['bulwark','socket','lowerGrip','upperGrip']}}
print(report)
Path('qa/rail-join.json').write_text(json.dumps(report,indent=2))
