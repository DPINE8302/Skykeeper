"""Compare visual streams independently of nonrendered proxy corrections."""
from verify import read
import hashlib,numpy as np,json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
hashes={}
for name in ['WIN-01','WAL-03','FLR-01']:
    for lod in range(3):
        f=P/'Models'/(name+'_LOD%d.glb'%lod)
        j,at=read(f);parts={}
        for mesh in j['meshes']:
            streams=[]
            for p in mesh['primitives']:
                a=np.hstack([at(v) for k,v in sorted(p['attributes'].items())])
                q=np.rint(a*100000).astype('<i8')
                ij=at(p['indices']).reshape(-1)
                # Count every referenced corner; Blender may emit faces in a different order.
                streams.extend(q[i].tobytes() for i in ij)
            parts[mesh['name']]=hashlib.sha256(b''.join(sorted(streams))).hexdigest()
        hashes[f.name]=hashlib.sha256(json.dumps(parts,sort_keys=True).encode()).hexdigest()
print(json.dumps(hashes,indent=2))
