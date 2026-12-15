"""Cross-tier checks on independent imports; LOD0 sockets should persist when tiers swap."""
from pathlib import Path
import bpy,numpy as np,json
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parents[1]
def geometry(f):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(base/'models'/f))
    obj=next(o for o in bpy.context.scene.objects if o.type=='MESH')
    return BVHTree.FromPolygons([obj.matrix_world@v.co for v in obj.data.vertices],[tuple(q.vertices)for q in obj.data.polygons],all_triangles=True)
def z(tree,x,y,z0,d):
    p=tree.ray_cast((x,y,z0),(0,0,d),8.)[0]
    assert p is not None,(x,y,z0,d)
    return float(p.z)
f=json.loads((base/'qa/Fit.json').read_text())
r={}
for i,suffix in enumerate(["","_LOD1","_LOD2"]):
    a=geometry("BRG-02"+suffix+".glb");b=geometry("BRG-06"+suffix+".glb")
    diff=[]
    for q in f['bearing_contacts']:
        cx=f['deck_origins'][q['module']][0]
        for dx in np.linspace(-.108,.108,7):
            for y in np.linspace(-1.256,1.256,23):
                x=dx+q['local_x']
                diff.append(abs(z(a,cx+x,y,3.21,-1)-3-z(b,x,y,-.26,1)))
    assert max(diff)<2e-5
    opening=[abs(z(a,x,-.053,-.02,1)-target) for x,_,target in f['arc_x_visual_collider']]
    assert max(opening)<2e-5
    # Vertical drift at the receiving planes and beneath the modular seams, not just socket metadata.
    seam=[]
    for y in np.linspace(-1.153,1.153,53):
        p=z(b,-1.4999,y,.8,-1);q=z(b,1.4999,y,.8,-1)
        seam.append(abs(p-q));assert min(p,q)>.387,(p,q)
    assert max(seam)<.002
    r['LOD'+str(i)]=dict(contact_tests=len(diff),max_bearing_error_m=round(max(diff),7),arch_height_tests=len(opening),max_intrados_mismatch_m=round(max(opening),7),seam_pairs=len(seam),max_seam_delta_m=round(max(seam),7))
(base/'qa/Tiers.json').write_text(json.dumps(r,indent=2)+'\n')
print('AUDIT',r)
