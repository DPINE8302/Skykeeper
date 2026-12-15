"""Additional reversible closure study. Never changes canonical fit.json."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from walk import *
results=[]
for level in range(3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups,man,moves,lid=make(level,paths)
    pairs=[('edge.0.0','edge.3.4'),('edge.0.5','edge.1.0'),('edge.1.4','edge.2.0'),('edge.2.5','edge.3.0'),('sleep','QA.partition.06'),('sleep','QA.partition.07')]
    def count():
        return {a+' : '+b:len(bvh(groups[a]).overlap(bvh(groups[b]))) for a,b in pairs}
    original=count()
    for name,objs in groups.items():
        if not name.startswith(('edge.1.','edge.3.')):continue
        root=objs[0]
        while root.parent and root.parent.name!='FIT_L02':root=root.parent
        root.location.x+=.1505 if name.startswith('edge.1.') else -.1505
    # Cut back the layout-only masses on either side and return a short tongue to the masonry edge.
    for name,s in [('QA.partition.06',-1),('QA.partition.07',1)]:
        obj=groups[name][0];obj.scale.y-=.1505;obj.location.y-=s*.07525
        bpy.ops.mesh.primitive_cube_add(size=1,location=B((11.94975,1.8,9+s*.07525)))
        stem=bpy.context.object;stem.scale=(.0995,.1505,3.60);groups[name].append(stem)
    bpy.context.view_layer.update()
    alt=count();assert not any(alt.values()),alt
    row=dict(lod=level,nominal_pairs=original,proposal_pairs=alt)
    print('PAIRS',row,flush=True);results.append(row)
(P/'Tests'/'join.json').write_text(json.dumps(dict(method='Static overlapping triangles in 4 perimeter corner pairs and 2 layout T-junction pairs only. Keep the canonical placement file unchanged. Trial: move side runs and windows outward 150.5 mm each, notch 100.5 x 301 mm in QA partition around the T bay. No resize, no negative scale. This option needs separate perimeter edge fill, joint closure, sill finish and CORE approval; it is not the authored 18 m envelope.',tests=results),indent=2))

