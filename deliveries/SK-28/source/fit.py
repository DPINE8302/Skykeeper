"""Offline, neutral-height crossing proof. Relative geometry, no live site / Unity tests."""
from pathlib import Path
import bpy,math,json,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parents[1]
def xyz(p):return np.array([p.x,p.z,-p.y])
def native(p):return V((p[0],-p[2],p[1]))
def model(id,suffix=''):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(base/'models'/(id+suffix+'.glb')))
    objects=bpy.context.scene.objects
    Q=next(o for o in objects if o.type=='MESH')
    positions=[Q.matrix_world@v.co for v in Q.data.vertices]
    faces=[list(p.vertices)for p in Q.data.polygons]
    tree=BVHTree.FromPolygons(positions,faces,all_triangles=True)
    sockets={o.name:xyz(o.matrix_world.translation)for o in objects if o.name.startswith('SOCKET_')}
    return tree,sockets
def ray(b,p,v,d):
    q=b.ray_cast(native(p),native(v),d)
    return xyz(q[0]) if q[0] is not None else None
arch,fix=model("BRG-02")
deck,snap=model("BRG-06")
ac,_=model("BRG-02","_Collision");dc,_=model("BRG-06","_Collision")
origins=[fix[f'SOCKET_DECK_{s}']for s in ('W','C','E')]
seams=[];fit={'frame':'Right-handed glTF · metres · +X east, +Y up, +Z near face. Straight neutral rig; no transforms except these translations.','deck_origins':[list(v)for v in origins]}
for i in [0,1]:
    left=origins[i]+snap['SOCKET_PATH_E'];right=origins[i+1]+snap['SOCKET_PATH_W']
    assert np.linalg.norm(left-right)<1e-6
    seams.append(dict(x=left[0],path_y=round(left[1],6),mismatch_m=float(np.linalg.norm(left-right))))
fit['internal_joins']=seams
crown=[];bevel=[]
for x in np.linspace(-2.9537,2.9537,301):
    vals=[]
    for surface in [arch,ac]:
        q=ray(surface,(x,-.02,.053),(0,1,0),3.2);assert q is not None
        vals.append(q[1])
    # The actual chamfered underside can recede slightly from the conservative collider joint.
    assert vals[0]>=vals[1]-1e-5 and vals[0]-vals[1]<.02,(x,vals)
    crown.append([round(x,6),round(vals[0],6),round(vals[1],6)])
    bevel.append(vals[0]-vals[1])
fit['arc_x_visual_collider']=crown
fit['max_collider_intrados_delta_m']=round(max(bevel),6)
# Prove through-passage across the full depth, and positive stops at each pier.
counts=[0,0]
for surface in (arch,ac):
    for x in np.linspace(-2.94,2.94,115):
        low=ray(surface,(x,-.10,.027),(0,1,0),3.3)[1]
        for z in np.linspace(.021,low-.024,26):
            assert ray(surface,(x,z,-1.75),(0,0,1),3.5) is None,(x,z,low)
            counts[0]+=1
    for x in [-4.30,-3.85,-3.54,3.54,3.85,4.30]:
        for h in np.linspace(.05,2.995,45):
            assert ray(surface,(x,h,-1.75),(0,0,1),3.5) is not None,(x,h)
            counts[1]+=1
fit['depth_screen']=dict(clear_rays_visual_plus_collider=counts[0],blocked_at_piers=counts[1])
contacts=[]
for i,org in enumerate(origins):
    for ridge in (-1.365,0.,1.365):
        hit=0
        for dx in np.linspace(-.108,.108,7):
            for z in np.linspace(-1.256,1.256,23):
                x=ridge+dx
                # Independent vertical contacts between the live deck underside and flat arch crown.
                foot=ray(deck,(x,-.1,z),(0,1,0),.25)
                top=ray(arch,(x+org[0],3.1,z),(0,-1,0),.25)
                assert foot is not None and top is not None,(i,x,z)
                assert abs(foot[1]+org[1]-top[1])<1e-5,(foot,top)
                hit+=1
        contacts.append(dict(module=i,local_x=ridge,hits=hit))
fit['bearing_contacts']=contacts
for side in ['W','E']:
    ar=fix['SOCKET_PLINTH_'+side]
    for dx in [-.44,0,.44]:
        for z in [-1.25,0,1.25]:
            land=ray(arch,(ar[0]+dx,-.2,z),(0,1,0),.36);assert land is not None and abs(land[1])<1e-5
fit['plinth_contacts']=18
# Nominal visitor: dry height screen on imported UCX over an ideal 3.4 m high bank at each end.
path=[]
for z in [-.86,0,.86]:
    highest=0;minvisible=4.;probes=0
    for x in np.linspace(-6.,6.,401): # 3.6 m/s, 120 Hz
        for t in range(9):
            d=.30 if t<8 else 0.
            xx=x+d*math.cos(math.tau*t/8);zz=z+d*math.sin(math.tau*t/8)
            if xx < -4.5 or xx>4.5:y=3.40
            else:
                node=origins[min(2,int((xx+4.5)/3.))]
                u=max(-1.499998,min(1.499998,xx-node[0]))
                floor=ray(dc,(u,.63,zz),(0,-1,0),.32)
                assert floor is not None,(xx,zz,x,z,t)
                y=floor[1]+node[1]
                # Probe visual floor and overhead against true positions. Relief under walking box is deliberate.
                g=ray(deck,(u,.50,zz),(0,-1,0),.25)
                assert g is not None and g[1]>.385,(x,z,u,zz,g)
                minvisible=min(minvisible,g[1]+3.)
                assert ray(deck,(u,.401,zz),(0,1,0),1.80) is None
                probes+=1
            highest=max(highest,abs(y-3.4))
    assert highest<1e-5
    path.append(dict(z=z,stations=401,contact_samples=401*9,mesh_surface_probes=probes,minimum_art_y=round(minvisible,6),max_collider_y_error=round(highest,7),edge_margin=round(1.5-.30-abs(z),3)))
fit['path']=path
fit['conditions']=dict(length=12.,speed=3.6,time_s=round(12./3.6,6),height=1.80,diameter=.60,ground=3.40,warning='Offline geometry screen only. No guardrails, terrain, native physics, navmesh, hydraulics or site clearance.')
(base/'qa/Fit.json').write_text(json.dumps(fit,indent=2)+'\n')
print('AUDIT',fit['depth_screen'],fit['path'],sum(x['hits']for x in contacts))
