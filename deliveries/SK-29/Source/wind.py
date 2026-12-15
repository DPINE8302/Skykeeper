from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()/'Source'))
from contact import check
out={}
for p in sorted(Path('Models').glob('*_LOD?.glb')):
    measurements=[check(p,i/12) for i in range(12)]
    out[p.stem]=dict(phases=12,amplitude_m=.065 if 'FLR2-' in p.name else .085,triangleContactIncludingCards=True,parts=measurements[0]['surfaceParts'],disconnected=[m['unconnectedParts'] for m in measurements],opaqueEdgeDefects=max(m['unpairedOrReversedOpaqueWeldedEdges'] for m in measurements),native='not tested')
Path('Tests/wind.json').write_text(json.dumps(out,indent=2))
print(out)
