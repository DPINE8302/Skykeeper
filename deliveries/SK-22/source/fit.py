"""Independent four-bay / two per side rigid grade checks from actual GLBs.
Coordinates RH glTF +Y up / +Z lane. Unscaled transforms. No native controller.
"""
from pathlib import Path
import bpy,math,json,itertools,numpy as np
from mathutils import Matrix,Vector as V
base=Path(__file__).resolve().parent.parent
bpy.ops.wm.read_factory_settings(use_empty=True)
def xyz(p):return (p.x,p.z,-p.y)
def load(key,suffix=''):
    bpy.ops.import_scene.gltf(filepath=str(base/'models'/(key+suffix+'.glb')))
    meshes=[m for m in bpy.context.scene.objects if m.type=='MESH' and m.select_get()]
    assert len(meshes)==1
    q=meshes[0]
    return np.asarray([xyz(q.matrix_world@v.co)for v in q.data.vertices]),{s.name.split('.')[0]:np.array(xyz(s.matrix_world.translation))for s in bpy.context.scene.objects if s.type=='EMPTY' and s.select_get() and s.name.startswith('SOCKET_')}
F,sp=load('AGR-09');T,st=load('AGR-10')
CF,_=load('AGR-09','_Collision');CT,_=load('AGR-10','_Collision')
a=.02;norm=math.hypot(1,a)
M=np.array([[1.,-a,0.],[a,1.,0.],[0.,0.,norm]])/norm
def at(points,c):return (points+np.asarray(c))@M.T
def nice(x):return np.around(x,6).tolist()
centres=[(-5.7,0.,0.),(-2.7,0.,0.),(2.7,0.,0.),(5.7,0.,0.)];trough=(3.,0.,1.72)
draft={'coords':'glTF RH · Y up, X along bays, Z towards walk. Apply the same +2% roll to translations AND axes; no nonuniform scale.',
       'R':nice(M),'feet_local':centres+[trough],'feet_mapped':[nice(at(np.zeros(3),c))for c in centres+[trough]]}
rotated=[at(F,c)for c in centres]+[at(T,trough)]
for v in rotated:
    delta=v[:,1]-v[:,0]*a;assert delta.min()>-1e-6 and np.sum(np.abs(delta)<1e-6)>4
errs=[]
for i in [0,2]:
    p=at(sp['SOCKET_BAY_E'],centres[i]);q=at(sp['SOCKET_BAY_W'],centres[i+1])
    verts=rotated[i];other=rotated[i+1]
    dst=np.linalg.norm(p-q)
    assert dst<1e-6
    seam=p@M[:,0]
    d=max((verts@M[:,0]).max()-seam,seam-(other@M[:,0]).min())
    assert abs(d)<1e-5
    errs.append(dict(xyz=nice(p),socket_mismatch_m=round(float(dst),8),signed_crossing=round(float(d),8)))
draft['seams']=errs
# Conservative rotation into vertical AABB for upright visitor; tiny sink to grade left to CORE.
bounds=[(v.min(axis=0),v.max(axis=0))for v in [at(CF,c)for c in centres]+[at(CT,trough)]]
draft['colliders']=[[nice(p),nice(q)]for p,q in bounds]
draft['vertical_AABB_opening_m']=round(float(bounds[2][0][0]-bounds[1][1][0]),6)
draft['clear_beside_trough_m']=round(float(bounds[-1][0][2]-bounds[2][1][2]),6)
# 0.6 m diameter, 1.8 m tall, roll only centres; vertical axes preserved.
def walk(lanes):
    clear=[];segments=0
    for p,q in lanes:
        prev=None
        for t in np.linspace(0,1,401):
            pt=at(np.array(p)+(np.array(q)-p)*t,[0,0,0])
            if prev is not None:segments=max(segments,float(np.linalg.norm(pt-prev)))
            prev=pt
            for lo,hi in bounds:
                delta=pt-np.clip(pt,lo,hi)
                d=math.hypot(delta[0],delta[2])-.30;assert d>.15
                clear.append(d)
    # Lipschitz envelope between adjacent centres; conservative even at corners.
    return {'samples':len(clear)//5,'minimum_gap_m':round(min(clear),5),'continuous_lower_bound_m':round(min(clear)-segments/2,5),'maximum_step_m':round(segments,5)}
draft['walks']={
    'through':walk([((x,0,-2.1),(x,0,3.5))for x in (-.6,0,.6)]),
    'service':walk([((0,0,.71),(4.98,0,.71))]),
    'front':walk([((0,0,3.0),(4.98,0,3.0))])}
inlet,outlet=[at(st['SOCKET_'+name],trough)for name in ('INVERT','OUTFALL')]
draft['drain']={'inlet':nice(inlet),'outlet':nice(outlet),'total_world_drop_m':round(float(inlet[1]-outlet[1]),6),'dry_study_only':True}
assert inlet[1]-outlet[1]>.115
(base/'qa/Fit.json').write_text(json.dumps(draft,indent=2)+'\n')
print('AUDIT',draft['walks'],draft['seams'],draft['drain'])
