"""Orchard river. Carve connected low benches after field grading, before collision export."""
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra


def ramp(u):
    t=np.clip(u,0,1)
    return t*t*(3-2*t)


def envelope(start,cost):
    # Variable walking-cost transform with a virtual source. Each edge represents
    # an allowable elevation difference over the actual distance in metres.
    rows,cols=cost.shape
    nodes=np.arange(cost.size).reshape(cost.shape)
    centres=np.flatnonzero(np.isfinite(start))
    assert centres.size and np.min(start.ravel()[centres]) >= 0 and np.min(cost)>0
    src=[np.full(len(centres),cost.size)]
    dst=[centres]
    weights=[start.ravel()[centres]]
    for j,i in [(0,1),(1,0),(1,1),(1,-1),(2,1),(2,-1)]:
        a=np.s_[:rows-j,max(0,-i):cols-max(i,0)]
        b=np.s_[j:,max(0,i):cols-max(-i,0)]
        src.append(nodes[a].ravel())
        dst.append(nodes[b].ravel())
        weights.append((.5*np.hypot(j*2.25,i*4)*(cost[a]+cost[b])).ravel())
    graph=csr_matrix((np.concatenate(weights),(np.concatenate(src),np.concatenate(dst))),
                     shape=(cost.size+1,cost.size+1))
    return dijkstra(graph,directed=False,indices=cost.size)[:-1].reshape(cost.shape)


def shape(x,z,ground,water,land,pads):
    # The northern mill, alpine trough and the separate Blue Arch watershed
    # retain their own profiles. Finish in game metres on the exported grid.
    window=np.s_[160:1025,250:790]
    x,z,h,w,mask,plots=(a[window] for a in (x,z,ground,water,land,pads))
    mix=ramp((x+3070)/338)*ramp((-1020-x)/347)*ramp((-z-58)/262)*ramp((z+1888)/230)
    wet=w>h
    distance,nearest=nd.distance_transform_edt(~wet,sampling=(2.25,4),return_indices=True)
    stage=w[tuple(nearest)]
    # The lower reach must still shed head before the fixed river landing.
    # Let the rapids cut rock beyond the orchards, then fan out at the dock.
    cascade=ramp((-z-790)/196)*ramp((x+2250)/325)*ramp((-1420-x)/300)
    wave=nd.gaussian_filter(np.random.default_rng(244).normal(size=x.shape),(15,9))
    wave=np.clip(wave*32,-1.3,1.3)
    d=distance*(1+.12*wave)
    # A shallow strand, long grass bench, broken low scarp and upper meadow.
    slope=.105+.095*ramp((d-18)/18)+.094*ramp((d-36)/19)
    slope-=.18*ramp((d-56)/9)*(1-ramp((d-81)/14))
    slope+=.135*ramp((d-107)/56)+.18*cascade+.085*ramp((d-80)/28)*ramp((x+2350)/260)
    slope+=.05*wave*ramp(d/30)
    # Higher stages cannot be undercut by a distant lower reach across a bend.
    rim=wet&~nd.binary_erosion(wet)
    cost=np.where(wet,1.5,slope)
    ceiling=envelope(np.where(rim,w+.12,np.inf),cost)
    support=1600-envelope(np.where(rim,1600-w,np.inf),np.where(wet,1.5,.343+.18*cascade))
    apron=nd.gaussian_filter(np.minimum(h,ceiling),(3.4,1.95))
    apron=np.maximum(apron,support)
    # Interpolate the local water elevation with a kernel that expands away
    # from the strand. It keeps the upper bend from draining through its neck.
    local=stage
    for radius in (5,11,23,41,76):
        avg=nd.gaussian_filter(stage,(radius/2.25,radius/4))
        local=local+(avg-local)*ramp((distance-radius)/radius)
    low=local+.093*distance+.06+3.3*ramp((d-26)/30)
    apron+=np.maximum(low-apron,0)*(1-ramp((distance-38)/100))
    # Hold the foundations and streets dry, easing the ground into their aprons.
    reserve=((plots>.993)|(abs(plots-.67)<.001))&(w==0)
    apron=nd.gaussian_filter(apron,(2.6,1.46))
    # Resolve the shore in a shallow shelf under the water as well. Keep the
    # deep channel, and make the outer border of each water quad end on dry land.
    shallow=nd.gaussian_filter(stage,(1.35,.76))+.12*distance+.08
    toe=np.where(w>0,w+.108*distance+.035,shallow)
    apron=toe+(apron-toe)*ramp(distance/26)
    apron=nd.gaussian_filter(apron,(1.35,.76))
    apron=np.where(w>0,np.maximum(apron,w+.04),apron)
    inside=nd.distance_transform_edt(wet,sampling=(2.25,4))
    bed=w-.137*inside-.025
    bed+=np.minimum(0,h-bed)*ramp((inside-5)/13)
    # Join the village and the downriver landing on both sides of the
    # foundation levels. Anchoring only from below leaves a wall behind a pier.
    roll=ramp((nd.distance_transform_edt(~reserve,sampling=(2.25,4))-31)/68)
    limit=.197+.214*roll+.08*roll*cascade
    low=1600-envelope(np.where(reserve,1600-h,np.inf),limit)
    high=envelope(np.where(reserve,h,np.inf),limit)
    apron=np.clip(apron,low,high)
    apron=np.where(w>0,np.maximum(apron,w+.04),apron)
    proposal=np.where(wet,bed,apron)
    # Restrict changes to connected river terraces. Preserve the sea cliff rim.
    coast=nd.distance_transform_edt(mask,sampling=(2.25,4))
    mix*=ramp(coast/96)*(1-ramp((distance-180)/195))*(1-ramp((plots-.981)/.018))
    h+=(proposal-h)*mix
