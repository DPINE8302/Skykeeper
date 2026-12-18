"""Read-only RF-02 ship and B5 berth fit. Blender 4.3.2; no Unity or game tests."""
import bpy,sys,os,json,hashlib,math,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree as BVH
from mathutils import Vector as V
base=Path(__file__).resolve().parents[1];os.chdir(base)
vessel,pier=[Path(p).resolve() for p in sys.argv[sys.argv.index('--')+1:]]
assert vessel.is_dir() and pier.is_dir()
result={'SHA256':{},'basis':'Vessel metres: local QUA X,Y,Z -> 3.75-Z, Y, .90+X. SHP-10 -> 2+Z, .70+Y, .90-X. +Z bow, one Cutter_WL.'}
def get(path):
    result['SHA256'][path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    old=set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    return [o for o in sc.objects if o not in old]
def place(board):
    root=next(o for o in board if not o.parent)
    root.parent=marker;root.rotation_mode="XYZ";root.rotation_euler.z=math.pi/2
    bpy.context.view_layer.update()
def meshset(obs):
    out=[]
    for o in obs:
        if o.type!='MESH':continue
        arr=np.array([v.co[:] for v in o.data.vertices])
        fs=[p.vertices[:] for p in o.data.polygons]
        out.append((o,np.column_stack((arr,np.ones(len(arr)))),fs))
    return out
def xyz(obj):
    o,v,fs=obj
    vs=(v@np.array(o.matrix_world).T)[:,[0,2,1]];vs[:,2]*=-1
    return vs
def capture(meshes,strip_contact=False):
    vs=[];fs=[];offset=0
    for k in meshes:
        positions=xyz(k);faces=np.asarray(k[2],int)
        if strip_contact:faces=faces[np.max(positions[faces,1],axis=1)>.7001]
        vs.extend(positions.tolist());fs.extend((faces+offset).tolist());offset+=len(positions)
    return BVH.FromPolygons(vs,fs,all_triangles=True)
def bounds(v):
    return {'min':v.min(0).round(6).tolist(),'max':v.max(0).round(6).tolist(),'size':np.ptp(v,axis=0).round(6).tolist()}
def dock(name):
    obj=get(pier/name)
    for o in obj:
        if o.parent==None:o.rotation_mode="XYZ";o.rotation_euler.z=-math.pi/2;o.location=(3.75,-.90,0)
    bpy.context.view_layer.update()
    return obj
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=30
boat=get(vessel/'SK-01_LOD0.glb')
marker=next(o for o in boat if o.name=='SKT_Board_STBD')
assert marker.parent.name=='Cutter_WL' and (marker.matrix_world.translation-V((2,-.90,.70))).length<.00001
deck=dock('QUA-01.glb');rail=dock('QUA-03.glb')
boundaries=[capture(meshset(x),True) for x in [boat,deck,rail]]
proof=get(base/'exports/SHP-10_Motion.glb');place(proof)
fcurves=[(a.name,list(a.frame_range)) for a in bpy.data.actions]
print('ACTIONS',fcurves)
parts=meshset(proof)
states=[]
def measured(frame):
    sc.frame_set(frame)
    vs=np.vstack([xyz(p) for p in parts])
    trees=[capture([k]) for k in parts]
    out={'frame':frame,**bounds(vs),'interleaf':[len(trees[i].overlap(trees[j])) for i,j in [(0,1),(0,2),(1,2)]],
        'SK01_QUA01_QUA03':[sum(len(t.overlap(b)) for t in trees) for b in boundaries]}
    return out
for frame in range(1,62):
    states.append(measured(frame))
result['motion']={'curves':fcurves,'frames':len(states),'fps':30,'seconds':2,
    'ignore_contact':'Environmental triangles fully <= Y .7001 ignored as floor; interleaf tests omit nothing.',
    'start':states[0],'middle':states[30],'end':states[-1],
    'minY':min(s['min'][1] for s in states),'maxY':max(s['max'][1] for s in states),
    'nearX':min(s['min'][0] for s in states),'farX':max(s['max'][0] for s in states),
    'world_hits':[s for s in states if any(s['SK01_QUA01_QUA03'])],
    'internal_hits':[s for s in states if any(s['interleaf'])]}
print('MOTION',states[0],states[30],states[-1]);print('FAULTS',len(result['motion']['world_hits']),len(result['motion']['internal_hits']))
result['deployed_lods']={}
for k in range(3):
    meshes=get(base/f'exports/SHP-10_LOD{k}.glb');place(meshes)
    ms=meshset(meshes);B=bounds(np.vstack([xyz(m) for m in ms]));tri=sum(len(m[2]) for m in ms)
    result['deployed_lods'][k]={'vessel_space':B,'triangles':tri}
    assert np.allclose(B['size'],[3,.12,1.5],atol=.0001) and tri<=[24000,10000,3000][k]
obs=get(base/'exports/SHP-10_Collision.glb');place(obs)
board=capture(meshset(obs))
environment=[get(vessel/'SK-01_Collision.glb'),dock('QUA-01_Collision.glb'),dock('QUA-03_Collision.glb')]
rays=[capture(meshset(ob)) for ob in environment]
bad=[];n=0
for x in np.linspace(1.70,5.20,176):
    for z in np.linspace(.35,1.45,56):
        n+=1
        hits=[t.ray_cast((x,2.7,z),(0,-1,0))[0] for t in [board,*rays]]
        found=max((p.y for p in hits if p is not None),default=-9.0)
        expected=.70+(.010+.095*min(1,(x-2)/.47,(5-x)/.47) if 2<=x<5 else 0)
        if abs(found-expected)>.002:bad.append([round(x,4),round(z,4),found,expected])
result['floor']={'samples':n,'unexpected':len(bad),'examples':bad[:3],'test':'2 cm grid, X 1.70..5.20 Z .35..1.45; down from 2.70 m. Compare ±2mm analytical grade, incl 10 mm toe lips.',
'slope_deg':math.degrees(math.atan2(.095,.47))}
# At vertical endpoints X2 and X5 the exact triangle edge may cast onto either floor.
# Require agreement with the two one-sided limits at every 1 mm bracket.
toe=[]
for edge in [2,5]:
    for x in [edge-.001,edge+.001]:
        for z in np.linspace(.35,1.45,56):
            found=max([h.y for tree in [board,*rays] if (h:=tree.ray_cast((x,2.7,z),(0,-1,0))[0]) is not None])
            expected=.70+(.010+.095*min(1,(x-2)/.47,(5-x)/.47) if 2<x<5 else 0)
            toe.append(abs(found-expected))
result['floor']['edge_policy']='Mesh edge itself: X2 ray selects plank; X5 selects pier; require both sides of each edge at ±1 mm.'
result['floor']['edge_samples']=len(toe)
result['floor']['edge_max_error']=max(toe)
print('FLOOR',result['floor'])
# Swept .6 x 1.8 m clearance across a .5 m corridor of capsule centre positions.
# Test rectangular exclusion prism on real environment triangles (conservative versus an upright capsule).
def clipped(tri):
    # Sutherland-Hodgman in 3D, clipping each candidate to all 6 halfspaces.
    poly=list(tri)
    for j,lim,s in [(0,1.40,1),(0,5.50,-1),(1,.704,1),(1,2.62,-1),(2,.35,1),(2,1.45,-1)]:
        final=[]
        for p,q in zip(poly,poly[1:]+poly[:1]):
            a=s*(p[j]-lim);b=s*(q[j]-lim)
            if a>=0:final.append(p)
            if (a>=0)!=(b>=0):final.append(p+a/(a-b)*(q-p))
        if not final:return []
        poly=final
    return np.around(np.array(poly),6).tolist()
checks=[]
for name,meshes in [('render',meshset(boat+deck+rail)), ('collider',meshset(sum(environment,[])))]:
    for o in meshes:
        points=xyz(o);tris=points[np.array(o[2])]
        hit=np.all((tris.max(axis=1)>[1.40,.704,.35]) & (tris.min(axis=1)<[5.50,2.62,1.45]),axis=1)
        contacts=[p for t in tris[hit] if (p:=clipped(t))]
        checks.append({'name':o[0].name,'mode':name,'triangles':len(tris),'broadphase':int(hit.sum()),'contacts':len(contacts)})
        if contacts:print('Potential contacts',o[0].name,contacts[:3])
result['clearance']={'environment':checks,'scope':'Conservative triangle AABB filter then exact six-plane polygon clip against expanded corridor X [1.40,5.50], Z [.35,1.45], Y [.704,2.62]. Unoccupied route from X 1.70 to 5.20, player centres Z .65-1.15. Plank is the intended walking surface, excluded from the environment check.'}
print('CLEAR',sum(o['contacts'] for o in checks),'of',sum(o['triangles'] for o in checks),'triangles')
closed=get(base/'exports/SHP-10_StowedCollision.glb');place(closed)
guard=capture(meshset(closed))
stowed=get(base/'exports/SHP-10_Stowed.glb');place(stowed)
guard_hits=[]
for y in [.78,1.02,1.36,1.66]:
    for z in np.linspace(.35,1.45,12):
        h=guard.ray_cast((1.60,y,z),(1,0,0))[0]
        guard_hits.append(h is not None and 1.905<=h.x<=1.907)
result['stow_guard']={'outside_hits':[len(guard.overlap(b)) for b in boundaries],
    'blocked_rays':sum(guard_hits),'tested':len(guard_hits),
    'guard':bounds(np.vstack([xyz(o) for o in meshset(closed)])),
    'visual':bounds(np.vstack([xyz(o) for o in meshset(stowed)]))}
print('STOW',result['stow_guard'])
# Geometric floor following, not animation playback or a character-controller test.
# Find the lowest support for a 300 mm radius foot hemisphere above the collider set.
profiles=[]
for z in [.65,.775,.90,1.025,1.15]:
    Y=[]
    for x in np.linspace(1.70,5.20,351):
        lo=.68;hi=.87
        for _ in range(16):
            mid=(lo+hi)/2
            if any(T.find_nearest((x,mid+.30,z))[3]<.30 for T in [board,*rays]):lo=mid
            else:hi=mid
        Y.append(hi)
    profiles.append(dict(z=z,n=len(Y),lowest=min(Y),highest=max(Y),step_max=max(abs(b-a) for a,b in zip(Y,Y[1:])),path=[round(y,5) for y in Y[::25]]))
result['support']={'mode':'Ground sphere R .30 against actual colliders, bisection of nonpenetrating sole at 1 cm centre intervals X 1.70 to 5.20. Samples stored every .25 m. No climbing, animation, stepping or controller simulation.', 'lanes':profiles}
print('SPHERE',profiles[2])
Path('qa/docking.json').write_text(json.dumps(result,indent=2))

