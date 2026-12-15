"""Optional lower static boundary. This is a recipe, not an extra catalogue item."""
from verify import *
from pathlib import Path
P=Path(__file__).resolve().parents[1]
T=P/'Tests'
H=1.521
A=.456
def soffit(z):return np.maximum(0.,(z-A)*H/(3.3-A))
def tread(z):return np.minimum(12,np.floor(z/.275+1.e-6)+1)*.15
# A trapezoid in YZ extruded across a full-width flight. Upper edge always under the tread.
v=[[x,y,z] for x in [0,3] for y,z in [(0.,0.),(0.,A),(H,3.30),(1.8,3.30)]]
out=dict(role='Optional static hull below COL_Tread_01..12; do not use as walkable ramp or replace tread boxes.',space='STR-01 local glTF metres',points_xyz=v,axis='X',note='Conservative closure under the stringers. No through route authorised below. Not inside the GLBs.',probes=[])
s=np.linspace(0.,3.3,33001)
assert (s*1.8/3.3<=tread(s)+1.e-6).all()
assert (s*1.8/3.3>=tread(s)-.150001).all()
for level in range(3):
    j,a=read(P/'Models'/('STR-01_LOD%d.glb'%level))
    pp=np.vstack([a(p['attributes']['POSITION']) for m in j['meshes'] for p in m['primitives']]).astype(float)
    x,y,z=pp.T
    bot=soffit(z);top=tread(z)
    under=bot-y;over=y-top
    assert max(under.max(),over.max())<.00001,(level,under.max(),over.max(),pp[under.argmax()])
    c=np.sum(y<top-.15001)
    print('UNDERSIDE',level,len(x),'vertices /',c,'below walk boxes')
    out['probes'].append(dict(level=level,vertices=int(len(x)),below_walk_boxes=int(c),outside_union=0,max_below_box_m=round(float(np.max(top-.15-y)),6)))
out['hull_cap_probes']=len(s)
(T/'STR-01_soffit.json').write_text(json.dumps(out,indent=2))
