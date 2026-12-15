"""Measure the exported QUA-04-to-QUA-01 seam, not an engine walk.
Run in Blender with -- /path/to/SK04/models. GLB axes used in JSON.
"""
from pathlib import Path
import sys,bpy,hashlib,json,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent.parent
deck=Path(sys.argv[sys.argv.index('--')+1])
bpy.ops.wm.read_factory_settings(use_empty=True)
report={'space':'lake +Y up metres; d toward shore from low socket. X lateral. At d=0, pier Z=-1.5 and ramp Z=0. No support or landing assumed beyond d=4.','files':{}}
def read(k,suf,offset):
    d=root/'models' if k=='QUA-04' else deck
    f=d/(k+suf+'.glb')
    hexd=hashlib.sha256(f.read_bytes()).hexdigest()
    if k=='QUA-01':
        assert hexd=={'':'e99f8c2c3d3baa8c4ef57f59a4bbd835decb8580715b173b25b7a6da1c1c9de0','_Collision':'74ad32aff817e3964b8c5dd6a31bb8ed9074f015133ff27846dbc86eea0a7f06'}[suf]
    old=set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(f))
    ms=[o for o in bpy.context.scene.objects if o not in old and o.type=='MESH']
    pts=[];tri=[]
    for o in ms:
        u=len(pts)
        pts.extend(o.matrix_world@a.co+V((0,offset,0)) for a in o.data.vertices)
        tri.extend(tuple(j+u for j in a.vertices) for a in o.data.polygons)
    report['files'][f.name]={'sha':hexd,'triangles':len(tri)}
    return BVHTree.FromPolygons(pts,tri,all_triangles=True)
def ray(bvh,x,d):
    p,n,t,h=bvh.ray_cast(V((x,d,3.)),V((0.,0.,-1.)),7.)
    return p.z if p is not None else -1.
walk=read('QUA-04','_Collision',0);bay=read('QUA-01','_Collision',-1.5)
plank=read('QUA-04','',0);oak=read('QUA-01','',-1.5)
a=ray(walk,0,.01);b=ray(walk,0,3.99);s=(b-a)/3.98;z=a-.01*s
assert abs(z-.7)<1e-5 and abs(s-.05)<1e-5
err=0;count=0;seams=[]
for k in range(-8,9):
    x=.1*k
    for j in range(-150,401):
        d=j/100
        h=max(ray(walk,x,d),ray(bay,x,d))
        expect=z+s*max(0,d)
        if abs(h-expect)>.001:raise ValueError((x,d,h))
        err=max(err,abs(h-expect));count+=1
    seams.append(abs(ray(walk,x,.0001)-ray(bay,x,-.0001)))
report['actual']={'rise':round(s*4,7),'grade_percent':round(s*100,5),'angle_deg':round(math.degrees(math.atan(s)),5),'low':round(z,6),'high':round(z+4*s,6),'length':round(math.hypot(4,4*s),5),'collider_rays':count,'max_vertical_delta_mm':round(1000*err,6),'max_seam_delta_mm_at_offsets_0.1mm':round(1000*max(seams),6),'clear_width':1.70}
# For each footfall, capsule axis spans 0.30..1.50 m above nominal contact.
# 21 spine samples at 60 mm. BVH exact point-to-triangle distances; deliberately
# no radius fudge; sloped-plane contact correction at the low sphere only.
rad=.30
rise_offset=rad*(math.sqrt(1+s*s)-1)
report['capsule']={'width_height':[.6,1.8],'clear_span':1.70,'analytic_extra_vertical_m':rise_offset,'spine_samples':21,'step_m':.01,'d_m':[-1.5,4],'per_lane':[]}
probe_count=0
for x in (-.52,0,.52):
    nearest=[10,10]
    for j in range(-150,401):
        d=j*.01
        base=z+max(0.,d*s+rise_offset)
        for k in range(21):
            p=V((x,d,base+rad+k*.06))
            for n,pair in enumerate(((walk,bay),(plank,oak))):
                dist=min(geo.find_nearest(p)[3] for geo in pair)
                nearest[n]=min(nearest[n],dist-rad)
                assert dist-rad>=-1e-5,(x,d,k,n,dist-rad)
                probe_count+=1
    report['capsule']['per_lane'].append(dict(x=x,min_ucx_surface_margin_m=round(nearest[0],7),min_visual_surface_margin_m=round(nearest[1],7),horizontal_toe_clearance_m=round(.85-abs(x)-rad,3)))
# Guard control: placing the capsule centre too close to either edge MUST fail.
for x in [-.74,.74]:
    p=V((x,2,z+2*s+rad+rise_offset))
    assert walk.find_nearest(p)[3]<rad-.01
report['capsule'].update(distance_probes=probe_count,guard_control_hits=2,overlaps_exceeding_0_01mm=0)
report['limits']='Nominal static sample positions, no gameplay, dynamics, player spec, live placement, friction or landing clearance outside the stated extent. Probe endpoints include a slope compensation of approximately 0.375 mm to distinguish tangent support from box penetration. The capsule test includes foot contact. Crossing a half-open top edge does not prove a landing.'
(root/'qa/Walk.json').write_text(json.dumps(report,indent=2)+'\n')
print('AUDIT',report['actual'],report['capsule'])
