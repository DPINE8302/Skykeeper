"""Blender BVH and glTF checks, not Unity physics or a gameplay test."""
from pathlib import Path
from mathutils.bvhtree import BVHTree as BVH
import bpy, math, numpy as np, json, os, tempfile
os.chdir(Path(__file__).resolve().parents[1])
out={}
# Non-symmetric test at +X,+Y,+Z through same Blender export convention, outside delivery.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.empty_add(location=(1.938,-4.119,.813));bpy.context.object.name='CHECK_positiveXZ'
with tempfile.TemporaryDirectory() as d:
    f=d+'/axis.glb';bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',export_yup=True)
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f)
    p=bpy.data.objects['CHECK_positiveXZ'].location
    out['axis_xyz']=[p.x,p.z,-p.y]
    assert np.allclose(out['axis_xyz'],[1.938,.813,4.119])
route=[(1.99,.9),(1.392,.9),(1.392,-2.36),(1.21,-2.826),(-1.21,-2.826),(-1.392,-2.36),(-1.392,1.324),(0,1.324),(0,-1.6),(0,1.324),(1.392,1.324),(1.392,.9),(1.99,.9)]
samples=[tuple(a+(b-a)*t for a,b in zip(A,B)) for A,B in zip(route,route[1:]) for t in np.linspace(0,1,math.ceil(math.dist(A,B)*40)+1)]
out['routeXZ']=route;out['samples']=len(samples);out['probe']={'radius_m':.3,'height_m':1.80,'y_base':.700,'radial_margin_tested_m':.3,'axis_spacing_m':.020}
for stem in ['SK-01_Collision','SK-01_LOD0','SK-01_LOD1','SK-01_LOD2']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('exports/'+stem+'.glb'))
    verts=[];low=[];high=[];rays=[];bad=[];hover=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        start=len(verts);points=[o.matrix_world@v.co for v in o.data.vertices];verts+=points
        for poly in o.data.polygons:
            indices=[start+i for i in poly.vertices]
            (low if max(verts[v].z for v in indices)<.728 else high).append(indices)
    solid=BVH.FromPolygons(verts,high,all_triangles=True);sole=BVH.FromPolygons(verts,low,all_triangles=True)
    for x,z in samples:
        hit=sole.ray_cast((x,-z,.732),(0,0,-1),.10)[0]
        if hit is None or not .666<hit.z<.725:hover.append([x,z,None if hit is None else hit.z])
        else:rays.append(hit.z)
        gap=min(solid.find_nearest((x,-z,1+k*.02))[3] for k in range(61))-.30
        if gap<0:bad.append([x,z,gap])
        if not stem in out or gap<out[stem]['min_clearance_m']:out[stem]=dict(min_clearance_m=gap,tightest_xz=(x,z))
    out[stem].update(obstruction_count=len(bad),support_issues=len(hover),max_floor=max(rays),min_floor=min(rays),obstruction_examples=bad[:3],support_examples=hover[:3])
    print('ROUTE',stem,out[stem])
with open('qa/clearance.json','w') as f:json.dump(out,f,indent=2)

