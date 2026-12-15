"""SK-04 dry fit. Use Finn's private pair as read-only inputs; no cutter geometry saved."""
import bpy,json,sys,hashlib,pathlib,math,struct
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
ROOT=pathlib.Path(__file__).resolve().parent.parent
params=sys.argv[sys.argv.index('--')+1:]
def load(path):
    names=set(bpy.data.objects.keys())
    bpy.ops.import_scene.gltf(filepath=str(path))
    return [o for o in bpy.context.scene.objects if o.name not in names]
def fresh():bpy.ops.wm.read_factory_settings(use_empty=True)
def worldpos(q):return tuple(round(a,5)for a in (q.x,q.z,-q.y))
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def asgeo(objects,tm=M.Identity(4)):
    vs=[];faces=[]
    for o in objects:
        if o.type!='MESH':continue
        off=len(vs)
        vs.extend(tm@o.matrix_world@v.co for v in o.data.vertices)
        faces.extend(tuple(j+off for j in f.vertices)for f in o.data.polygons)
    return vs,faces,BVHTree.FromPolygons(vs,faces)
def dimensions(geo):
    vs=geo[0]
    return [[round(f(q[i]for q in (worldpos(v)for v in vs)),5)for i in range(3)]for f in (min,max)]
def pos(x=0,z=0):
    # +X pier run follows +Z ship; +Z pier lake points to -X ship.
    return M.Translation((3.75-z,-.9-x,0))@M.Rotation(-math.pi/2,4,'Z')
def probe(geo,a,b):
    start=V((a[0],-a[2],a[1]));delta=V((b[0],-b[2],b[1]))-start
    q=geo[2].ray_cast(start,delta.normalized(),delta.length)[0]
    return None if q is None else worldpos(q)
def joincolliders():
    fresh()
    return [asgeo(load(ROOT/'models'/f'QUA-0{k}_Collision.glb'),pos())for k in (1,3)]
fresh()
ra=load(ROOT/'models'/'QUA-03.glb')
rail=asgeo(ra,pos());deck=asgeo(load(ROOT/'models'/'QUA-01.glb'),pos())
assert dimensions(rail)==[[2.0,.45,-.6],[2.25,.70,2.40]]
assert dimensions(deck)==[[2.25,.4,-.6],[5.25,.70,2.40]]
assert all('SHP' not in o.name and 'proxy' not in o.name.lower() for o in ra)
socket=worldpos(pos()@bpy.data.objects['SOCKET_CONTACT'].matrix_world.translation)
assert socket==(2,.53,.9),socket
contact=probe(rail,(1.9,.53,.9),(2.4,.53,.9))
assert contact==socket,contact
# Disposable envelope expressed as six analytic planes. Never a mesh or export node.
proxy=[[-2,-.78,-5.5],[2,1.72,5.5]]
bounds=[]
for x in (-3,0,3):
    bounds.append(dimensions(asgeo(ra,pos(x))))
    assert bounds[-1][0][0]==proxy[1][0]
    assert bounds[-1][0][2]>=-5.5 and bounds[-1][1][2]<=5.5
r={'basis':'Imported GLB in Blender; not Unity or a controller test','proxy_bounds_XYZ':proxy,'rail_bounds_XYZ':bounds,'rubbing_contact':socket,'proxy_penetration_m':0,'proxy_exported':False,'ship_visual':None}
if len(params)>0:
    fresh()
    vessel=load(params[0]);vis=asgeo(vessel)
    gate=worldpos(bpy.data.objects['SKT_Board_STBD'].matrix_world.translation)
    r['ship_visual']={'sha256':sha(params[0]),'socket':gate,'bounds':dimensions(vis)}
    print('SHIP',r['ship_visual'])
    assert gate==(2,.7,.9)
    assert r['ship_visual']['bounds'][1][0]<=2.0001
    r['ship_visual']['rubbing_scan']=[]
    for z in [.23,.5,.9,1.35,1.55]:
        s=probe(vis,(2.5,.53,z),(1.1,.53,z));p=probe(rail,(1.92,.53,z),(2.45,.53,z))
        r['ship_visual']['rubbing_scan'].append([s,p,round(p[0]-s[0],5) if p and s else None])
    print('RUB',r['ship_visual']['rubbing_scan'])
    r['ship_visual']['sill_sample']=probe(vis,(1.975,1,.9),(1.975,.5,.9))
    r['ship_visual']['boarding_edge_x']=min(dimensions(rail)[0][0],2)
    print('SILL',r['ship_visual']['sill_sample'])
if len(params)>1:
    deck_col,rail_col=joincolliders()
    fresh()
    col=asgeo(load(params[1]))
    probes=[];obstacles=[]
    for j in range(11):
        z=.40+j*.10
        for i in range(76):
            x=1.70+.02*i
            if abs(x-2)<.001 or abs(x-2.25)<.001:continue
            heights=[h[1]for g in (col,deck_col,rail_col)if(h:=probe(g,(x,2.7,z),(x,.40,z)))]
            if not heights or abs(max(heights)-.7)>.003:obstacles.append((x,z,heights))
            probes.append(heights)
    r['ship_collision']={'sha256':sha(params[1]),'bounds':dimensions(col),'rays':len(probes),'discrepancies':len(obstacles),'examples':obstacles[:5],'range':'X 1.70 to 3.20 m every 0.02; Z .40 to 1.40 every .10, excluding exact section edges; from Y2.70 to .40; expect top .70 ± 3 mm.'}
    print('COLLISION',r['ship_collision'])
(ROOT/'qa'/'Mating.json').write_text(json.dumps(r,indent=2)+'\n')
