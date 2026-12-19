"""Read the original First Light Unity trees in their native modelling frame.

This is the airborne, foothill and field-edge canopy, distinct from the
Library specimens and the three level botanical collection.  The deposit
uses Z up, the same winding and 127 leaf tag as WorldBuilder.ReadModel.
"""
from pack import DT, np, struct, Path, write

SOURCE=Path('../Skykeeper-FirstLight/Assets/FirstLight/Meshes')
TREES=('OakA','OakB','OakFar','Cherry','Willow','PineA','PineB','PineFar','Pinelet','Sapling')
EDGES=('Flowers','Grass','Lupine','Shrub','Maythorn','Reeds','Fern','Moss','RockA','RockB','Log')
NURSERY={'Light'+tree:tree for tree in TREES+EDGES}

def canopy(tree):
    dat=np.dtype([('p','3f'),('normal','3f'),('uv','2f'),('rgba','4u1')])
    with (SOURCE/(NURSERY[tree]+'.bytes')).open('rb') as src:
        magic,count,indices=struct.unpack('<4sii',src.read(12))
        if magic!=b'FLM1' or indices%3 or count<3:raise ValueError(tree)
        a=np.fromfile(src,dat,count)
        t=np.fromfile(src,'<u4',indices)
        if src.read(1) or len(t)!=indices or np.max(t)>=count:raise ValueError(tree)
    ix=t.reshape((-1,3))[:,[0,2,1]].copy().ravel()
    v=np.zeros(count,DT)
    p=v['p']=a['p'][:,[0,2,1]]
    ns=a['normal'][:,[0,2,1]]
    v['uv']=a['uv']
    leaf=a['rgba'][:,3]==127
    rel=(p[:,1]-min(p[:,1]))/max(.01,np.ptp(p[:,1]))
    extent=np.maximum(np.ptp(p,axis=0),.01)
    if NURSERY[tree] in TREES or NURSERY[tree] in ('Maythorn','Shrub'):
        # Leave facets in the silhouette. Shade part of each leaf cluster
        # as one shared crown so the understorey remains cool and calm.
        radial=(p-(np.min(p,axis=0)+extent*[.5,.536,.5]))/extent
        radial/=np.maximum(np.linalg.norm(radial,axis=1,keepdims=True),1e-7)
        ns[leaf]=.7*ns[leaf]+.32*radial[leaf]+[0,.13,0]
        ns/=np.maximum(np.linalg.norm(ns,axis=1,keepdims=True),1e-7)
    v['n'][:,:3]=np.rint(np.clip(ns,-1,1)*127);v['n'][:,3]=127
    v['color'][:,:3]=a['rgba'][:,:3]
    v['color'][:,3]=np.clip(94+182*np.sqrt(rel),0,255)
    v['pbr'][:,2]=196
    v['pbr'][leaf]=[255,0,188,0]
    write('FL-'+tree,v,ix,np.empty(0,'u4'))
