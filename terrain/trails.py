"""Find dry alternatives to direct site chords. No traversal through future buildings."""
import csv
import json
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from check import h, w, root, sample, atlas

stride=2
sites=atlas['world']['sites']
legs=atlas['world']['legs']
buildings=atlas['production']['buildings']
records=[]
trails=[]


def dry(x,z,margin=2.2):
    valid=(sample(w,x,z)+.2 < sample(h,x,z))
    for b in buildings:
        if b['foundation']=='Cavern insert': continue
        cx,cz=b['centre']
        if cx<x.min()-40 or cx>x.max()+40 or cz<z.min()-40 or cz>z.max()+40: continue
        a=np.deg2rad(b['yawIn'])
        u,v=x-cx,z-cz
        valid &= ((abs(u*np.cos(a)-v*np.sin(a)) > b['width']/2+margin)
                  |(abs(v*np.cos(a)+u*np.sin(a)) > b['depth']/2+margin))
    return valid


def path(start,end):
    s,t=sites[start],sites[end]
    if s['layer']!='ground' or t['layer']!='ground':return 'deck or bridge'
    sx,sz,tx,tz=s['x'],s['z'],t['x'],t['z']
    pad=326 if start=='C5' else 140
    z,x=np.mgrid[min(sz,tz)-pad:max(sz,tz)+pad+2:stride,min(sx,tx)-pad:max(sx,tx)+pad+2:stride]
    y=sample(h,x,z)
    row,col=x.shape
    ids=np.arange(row*col).reshape(row,col)
    valid=dry(x,z,3.3)
    dy,dx=np.gradient(y,stride)
    grade=np.hypot(dx,dy)
    # Avoid unstable side slopes and the very edge of the banks.
    valid &= (grade < .28)
    clearance=nd.distance_transform_edt(valid)*stride
    costs=1+4*grade**2+1.35*np.exp(-clearance/4)
    src=[];dst=[];length=[]
    for dz,dx in [(0,1),(1,0),(1,1),(1,-1)]:
        a=np.s_[max(0,-dz):row-max(0,dz),max(0,-dx):col-max(0,dx)]
        b=np.s_[max(0,dz):row-max(0,-dz),max(0,dx):col-max(0,-dx)]
        dist=np.hypot(dx,dz)*stride
        rise=abs(y[b]-y[a])/dist
        ok=valid[a]&valid[b]&(rise<.236)
        src.append(ids[a][ok]);dst.append(ids[b][ok])
        length.append((dist*(.5*(costs[a]+costs[b])+10*rise**2))[ok])
    graph=csr_matrix((np.concatenate(length),(np.concatenate(src),np.concatenate(dst))),shape=(ids.size,ids.size))
    first=ids[(z==sz)&(x==sx)][0];last=ids[(z==tz)&(x==tx)][0]
    cost,parent=dijkstra(graph,directed=False,indices=first,return_predecessors=True)
    if not np.isfinite(cost[last]):return 'no dry route found'
    route=[last]
    while route[-1]!=first: route.append(parent[route[-1]])
    route=route[::-1]
    px,pz=x.ravel()[route],z.ravel()[route]
    s=np.r_[0,np.cumsum(np.hypot(np.diff(px),np.diff(pz)))]
    # Recheck a half-metre resampling of the actual exported path.
    r=np.linspace(0,s[-1],int(np.ceil(s[-1]*2))+1)
    X,Z=np.interp(r,s,px),np.interp(r,s,pz)
    Y=sample(h,X,Z)
    if not dry(X,Z).all():return 'clearance review'
    angle=np.degrees(np.arctan(np.abs(np.diff(Y)/np.diff(r))))
    if angle.max()>16:return 'grade review'
    trails.append({'id':start+'-'+end,'points':[{'x':int(a),'y':0,'z':int(b)} for a,b in zip(px,pz)]})
    return ('survey',round(s[-1],1),round(float(np.percentile(angle,95)),1),round(angle.max(),1))


for leg in legs:
    if leg['mode']!='walk': continue
    a,b=leg['start'],leg['end']
    result=path(a,b)
    records.append([a,b]+(list(result) if isinstance(result,tuple) else [result,'','','']))
    print(*records[-1])
with open(root/'walking.csv','w') as out:
    f=csv.writer(out,lineterminator='\n')
    f.writerow(['from','to','status','plan_m','p95_degrees','max_degrees'])
    f.writerows(records)
(root/'trails.json').write_text(json.dumps({'trails':trails},separators=(',',':'))+'\n')
print(len(trails),'dry trail candidates from',len(records),'walk legs')
