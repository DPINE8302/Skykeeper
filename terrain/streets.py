"""Fit continuous pavements into the surveyed relief. All distances in metres."""
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
from landforms import ramp


def fit(h, w, pads, sites, paths):
    # Sample tangent directions over ~15 m. A short right-angle change in
    # the navigation grid must not carve a cross-drain into the pavement.
    points, tangents = [], []
    for trail in paths:
        p = np.array([(q['x'], q['z']) for q in trail['points']], dtype=float)
        d = np.gradient(nd.gaussian_filter1d(p, 3.2, axis=0, mode='nearest'), axis=0)
        points.append(p)
        tangents.append(d/np.linalg.norm(d, axis=1)[:, None])
    pts = np.vstack(points)
    directions = np.vstack(tangents)
    # Restrict the solve to vertices near a path. Solve junctions only once.
    seed = np.zeros(h.shape, bool)
    seed[tuple(np.rint(pts[:, ::-1].T / np.array([[2.25],[4]]) + 1024).astype(int))] = True
    rows, cols = np.nonzero(nd.distance_transform_edt(~seed, sampling=(2.25, 4)) < 23)
    coords = np.c_[(cols-1024)*4, (rows-1024)*2.25]
    distance, nearest = cKDTree(pts).query(coords)
    u, v = directions[nearest].T
    index = np.full(h.shape, -1, np.int32)
    n = len(rows)
    index[rows, cols] = np.arange(n)
    # Keep footprints, approach thresholds, surface anchors and water fixed.
    controls = [(p['x'],p['z']) for p in sites.values() if p['layer']=='ground']
    anchor = cKDTree(controls).query(coords)[0] < 4.7
    base = h[rows, cols].astype(float)
    apron = nd.distance_transform_edt(pads<=.993, sampling=(2.25,4))[rows,cols]
    locked = (apron<3) | anchor | (distance >= 18) | (pads[rows,cols]>.993) | (w[rows,cols]>0)
    # Quadratic local surface fit. Consider all four triangle orientations,
    # so neither diagonal of a heightmap cell can hide a steep shoulder.
    tread = 1-ramp((distance-2.3)/4.6)
    outer = ramp((distance-5)/12)
    fidelity = .00013 + .007*outer + .00057*(1-tread)
    fidelity += .24*(1-ramp((apron-2)/8))
    fidelity += .012*(1-tread)*(coords[:,1]<-715)*(coords[:,0]>0)
    system = diags(fidelity)
    rhs = fidelity*base
    for sx in [-1,1]:
        for sz in [-1,1]:
            ix, iz = index[rows,cols+sx], index[rows+sz,cols]
            k = np.flatnonzero((ix>=0)&(iz>=0)&(distance<18))
            def derivative(a, b):
                da, db = a[k]*sx/4, b[k]*sz/2.25
                matrix = coo_matrix((np.r_[-da-db,da,db],
                    (np.tile(np.arange(k.size),3),np.r_[k,ix[k],iz[k]])), shape=(k.size,n))
                return matrix.tocsr()
            along, across = derivative(u,v), derivative(-v,u)
            # Prefer a level cross-section. Ease the change back into
            # undisturbed terrain across the wider verge.
            for op, gain in [(along, 1.), (across, 3.8)]:
                op = diags(np.sqrt(.076+gain*tread[k])) @ op
                system += op.T @ op
                rhs += op.T @ ((op @ base)*outer[k])
    free = ~locked
    change = spsolve(system[free][:, free], (rhs-system@base)[free])
    lake = (coords[free,1]<-710)&(coords[free,0]>0)
    # Limit cuts through a bank. Keep the flatter crown of each path.
    change[lake] *= .52+.34*(1-ramp((distance[free][lake]-2)/9))
    h[rows[free],cols[free]] += change
    print('Street vertices',len(change),'largest cut/fill (m)',round(change.min(),2),round(change.max(),2))


def courts(h, w, atlas, footprint=None):
    """Keep entrances on the plaza elevation up to their own site junction."""
    for door in atlas['production']['buildings']:
        if door['foundation'] in ('Pier deck','Cavern insert'):
            continue
        site = atlas['world']['sites'][door['site']]
        entrance = np.array(door['doorXZ'])
        run = np.array([site['x'],site['z']])-entrance
        length = np.linalg.norm(run)
        bearing = run/length
        # The footbridge over the mill stream stops on a land abutment.
        # Carry the street for the last 10 m only. Preserve the channel.
        if door['site']=='C3':
            length = 10.
        a, b = entrance, entrance+bearing*length
        lo = np.floor(np.minimum(a,b)/[4,2.25]+1024).astype(int)
        hi = np.ceil(np.maximum(a,b)/[4,2.25]+1024).astype(int)
        k = np.s_[lo[1]-12:hi[1]+13,lo[0]-7:hi[0]+8]
        z, x = np.mgrid[k]
        x, z = (x-1024)*4-a[0], (z-1024)*2.25-a[1]
        t = np.clip(x*bearing[0]+z*bearing[1],0,length)
        d = np.hypot(x-t*bearing[0],z-t*bearing[1])
        if footprint is not None:
            # Include all corners touched by the probe at the bridge landing.
            footprint[k] |= d<3.95
            continue
        wet = (w[k]>h[k]) | (h[k]==0)
        setback = nd.distance_transform_edt(~wet,sampling=(2.25,4)) if wet.any() else 50.
        weight = (1-ramp((d-3.2)/12))*ramp((setback-1)/8)
        h[k] += weight*(door['y']-h[k])


def trim(exe, h, w, pads, atlas, paths):
    # Trim brief steep pitches on the actual winding route after the
    # first earthworks. Limit the disturbance to the path and verge.
    from country import grade, STEP
    source = np.ones(h.shape, bool)
    for path in paths:
        # The exposed lighthouse and tower ascents keep their longer first
        # fit. A shorter cut here would put a pitch break at the plaza.
        if path["id"] in ("S3-S4", "L4-L6"): continue
        pts = np.array([(p['z'],p['x']) for p in path['points']])
        source[tuple(np.rint(pts.T/np.array(STEP)[:,None]+1024).astype(int))]=False
    distance = nd.distance_transform_edt(source,sampling=STEP).astype('f')
    shoulder = ramp((distance-3)/11)
    cost = .162+.305*shoulder
    hard = (w>0) | (pads>.994)
    cost[(distance>18) | hard] = -1
    upper,lower = grade(exe,cost,h,h)
    correction = .5*(upper+lower)-h
    free = nd.distance_transform_edt(~hard,sampling=STEP).astype('f')
    h += correction*(1-shoulder)*ramp(free/4)
    courts(h,w,atlas)
