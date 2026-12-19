"""Short-range ambient visibility for the three rooms under the tiled roof.

A roof intentionally screens out the sky, including at the faces of furniture.
Local contact is a different quantity. Voxelise only opaque triangles, then
integrate nine broad cones in the forward hemisphere at each interior vertex.
This is independent of light colour, lamps, time of day and camera.
"""
import numpy as np
from scipy.ndimage import map_coordinates,uniform_filter
import pack


def _voxelise(points,indices,step,origin=(-5.77,-.83,-2.65),extent=(20.54,9.,19.)):
    """Rasterise each triangle in strips parallel to its longest edge.
    Thin mouldings are sampled as thin strips, never large square grids.
    Bound the working set by flushing batches at each 4096 triangle boundary.
    """
    origin=np.asarray(origin,'f')
    dims=np.ceil(np.asarray(extent)/step).astype(int)
    mass=np.zeros(dims,np.uint8)
    def repeat(rows):
        k=np.repeat(np.arange(len(rows)),rows)
        return k,(np.arange(len(k),dtype='f')-np.repeat(np.cumsum(rows)-rows,rows)+.5)/rows[k]
    for off in range(0,len(indices),4096):
        t=points[indices[off:off+4096]]
        a,b,c=t.transpose(1,0,2)
        lengths=np.stack([np.sum(d*d,axis=1)for d in (a-b,b-c,c-a)],axis=1)
        order=(np.argmax(lengths,axis=1)[:,None]+np.arange(3))%3
        a,b,c=t[np.arange(len(t))[:,None],order].transpose(1,0,2)
        width=np.sqrt(lengths.max(axis=1))
        height=np.linalg.norm(np.cross(a-c,b-c),axis=1)/np.maximum(1e-8,width)
        j,v=repeat(np.maximum(1,np.ceil(height/(.667*step)).astype(np.int32)))
        m=np.maximum(1,np.ceil(width[j]*(1-v)/(.743*step)).astype(np.int32))
        k,u=repeat(m)
        vi=v[k,None].astype('f')
        ui=u[:,None].astype('f')
        q=j[k]
        coords=(a[q]+ui*(b[q]-a[q]))*(1-vi)+c[q]*vi
        samples=((coords-origin)/step).astype(np.int32)
        ok=((samples>=0)&(samples<dims)).all(axis=1)
        mass[tuple(samples[ok].T)]=1
    return origin,mass


def _visibility(p,n,origin,step,mass):
    # Smooth box-filtered cones. The first ring samples far enough forward
    # to exclude the voxel that contains the receiver itself.
    t=np.cross(n,np.where((abs(n[:,1])<.9)[:,None],
                          np.array((0.,1.,0.),'f'),np.array((0.,0.,1.),'f')))
    t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-6)
    b=np.cross(n,t)
    xyz=(p-origin)/step
    paths=np.ones((9,len(p)),np.float32)
    for i,strength in enumerate((.91,.785,.61,.36)):
        if i:
            # Max-preserving mip. Each opaque surface still has a footprint
            # when a sample cone is wider than a stair rail or a mullion.
            a,j,k=mass.shape
            mass=mass[:a//2*2,:j//2*2,:k//2*2].reshape(a//2,2,j//2,2,k//2,2).max((1,3,5))
        field=uniform_filter(mass,size=3,mode='constant',output=np.float32)
        centre=xyz/(2**i)-.5+2.16*n
        for j in range(9):
            theta=(j*.25+.125*i)*np.pi
            at=centre if not j else centre+2.66*(t*np.cos(theta)+b*np.sin(theta))
            density=map_coordinates(field,at.T,order=1,mode='constant',prefilter=False)
            paths[j]*=1-strength*np.minimum(1.,density*2.86)
    return np.clip(.111+.889*(paths.sum(axis=0)+2*paths[0])/11,.108,1.)


def local_visibility(level):
    path=pack.ROOT/('Hearth-%d.meshdata'%level)
    with path.open('rb')as stream:
        count,opaque,_,_,_=np.fromfile(stream,'<u4',5)
        v=np.fromfile(stream,pack.DT,count)
        ix=np.fromfile(stream,'<u4',opaque).reshape(-1,3)
    p=v['p'];n=v['n'][:,:3].astype('f')/127
    centre=p+n*.089
    x,y,z=centre.T
    roof=np.where(x<7.5,7.458-abs(x-1.5)*.358,4.784-(x-7.5)*.1723)
    inside=(x>-4.5)&(x<13.5)&(y>-.025)&(y<roof)&(z>0)&(z<15)
    # The ashlar dressings cast a close shadow on the lime. Large contrasts
    # between vertices belonging to neighbouring stone and lime panels become
    # long vertical bands when the only sample is an occluded inside corner.
    lime=(v['pbr'][:,0]==240)
    active=np.where(inside|lime)[0]
    step=.055 if level==0 else .093
    origin,mass=_voxelise(p,ix,step)
    local=_visibility(p[active],n[active],origin,step,mass)
    outside=~inside[active]
    local[outside]=.228+.772*local[outside]
    v['color'][active,3]=np.rint(local*255)
    with path.open('r+b')as stream:
        stream.seek(20)
        v.tofile(stream)
