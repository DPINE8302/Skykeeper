"""Fresh Blender read of the two new parts, clipped to the wall plane at every LOD."""
from pathlib import Path
import sys,json,math,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from section import P,B,E
def read(id,lod):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(P/'Models'/(id+'_LOD%d.glb'%lod)))
    objects=list(bpy.context.selected_objects)
    return [o for o in objects if o.type=='MESH'],next(o for o in objects if not o.parent)
def vertices(objects):
    return [o.matrix_world@v.co for o in objects for v in o.data.vertices]
def clip(objects,k,t,sgn=1):
    pts=[]
    for o in objects:
        tris=[o.matrix_world@v.co for v in o.data.vertices]
        for p in o.data.polygons:
            q=[tris[i] for i in p.vertices]
            for a,b in zip(q,q[1:]+q[:1]):
                l=(a[k]-t)*sgn>=0
                r=(b[k]-t)*sgn>=0
                if l:pts.append(a)
                if l!=r:pts.append(a+(b-a)*((t-a[k])/(b[k]-a[k])))
    return pts
records=[]
for level in range(3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    part,root=read('TRM-02',level)
    root.location=B((0,3.60,0));bpy.context.view_layer.update()
    apron=clip(part,2,3.59999,-1)
    drip=min(p.y for p in apron)-.15
    assert drip>.0049,drip
    insert=bpy.data.objects['OPT_BlindSlots']
    blind=[o for o in insert.children_recursive if o.type=='MESH']
    tris_full=sum(len(o.data.polygons) for o in part)
    tris_open=tris_full-sum(len(o.data.polygons) for o in blind)
    wood,stock=read('TRS-02',level)
    stock.location=B((.75,E,.112));stock.rotation_mode='XYZ'
    stock.rotation_euler.x=-math.atan(1.35/2.888)
    bpy.context.view_layer.update()
    pts=clip(wood,1,-.150)
    bearing_error=min(p.z for p in pts)-3.612
    assert abs(bearing_error)<.00001
    for p in pts:assert abs(p.x-.75)<=.10001
    back=clip(wood,2,3.5999,-1)
    back_gap=min(-p.y for p in back)-.150
    assert back_gap>.0069
    actual=vertices(wood)
    pitch_errors=[p.z-E-1.35/2.888*(-p.y-.112) for p in actual if -p.y>.112]
    assert max(pitch_errors)<.00001
    low=min(p.z for p in vertices(part)+actual)
    assert low>3.44
    row=dict(lod=level,apron_to_wall_mm=round(drip*1000,4),heel_to_bed_min_delta_mm=round(bearing_error*1000,4),
        rear_cut_to_wall_mm=round(back_gap*1000,4),top_peak_relative_to_pitch_mm=round(max(pitch_errors)*1000,4),
        low_m=round(low,6),new_geometry_over_entrance_head_m=round(low-2.4,6),
        over_1_83m_m=round(low-1.83,6),full_cornice=tris_full,eave_cornice=tris_open)
    print('CLEAR',row,flush=True);records.append(row)
(P/'Tests'/'clearance.json').write_text(json.dumps(dict(method='Clip triangles at wall face and wall top. Static new parts only, no controller test. Compare with 2.4 m aperture and 1.83 m mannequin.',levels=records),indent=2))

