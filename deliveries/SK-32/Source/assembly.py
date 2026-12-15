"""One freestanding circulation rig. No house or external dependencies."""
from pathlib import Path
import bpy,math,hashlib
from mathutils import Vector
P=Path(__file__).resolve().parents[1]
def B(p):return Vector((p[0],-p[2],p[1]))
def Y(v):return tuple(round(x,6) for x in (v.x,v.z,-v.y))
def dry(level=0):
    groups={};boxes={};place={};roots={};sources={}
    def put(k,name,origin,yaw=0):
        f=P/'Models'/(k+'_LOD%d.glb'%level)
        sources[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.import_scene.gltf(filepath=str(f))
        obs=list(bpy.context.selected_objects)
        root=next(o for o in obs if o.parent is None)
        root.location=B(origin);root.rotation_mode='XYZ';root.rotation_euler.z=math.radians(yaw)
        bpy.context.view_layer.update()
        groups[name]=[o for o in obs if o.type=='MESH']
        roots[name]=root;place[name]=dict(id=k,at=origin,yaw=yaw)
        for o in obs:
            if not o.name.startswith('COL_'):continue
            n=o.name.split('.')[0]
            assert o['shape']=='box'
            t=Y(o.matrix_world.translation)
            h=[a*.5 for a in o['size_xyz']]
            boxes[name+'/'+n]=[[round(q+i*w,6) for q,w in zip(t,h)] for i in (-1,1)]
        return {o.name.split('.')[0]:Y(o.matrix_world.translation) for o in obs if o.name.startswith('SOCKET_')}
    A=put('STR-01','rise.A',(0,0,0))
    west=put('STR-04','land.A',A['SOCKET_Join'])
    east=put('STR-04','land.B',west['SOCKET_Join'])
    upper=put('STR-01','rise.B',east['SOCKET_Join'],180)
    ra=put('STR-11','guard.A',west['SOCKET_Rail'])
    rb=put('STR-11','guard.B',east['SOCKET_Rail'])
    assert math.dist(ra['SOCKET_Join'],east['SOCKET_Rail'])<.00001
    assert math.dist(upper['SOCKET_Travel'],(4.5,3.6,0))<.00001
    return groups,roots,dict(lod=level,source_sha256=sources,placements=place,collision_AABBs=boxes,
       sockets=dict(first=A,landingA=west,landingB=east,second=upper,railA=ra,railB=rb))
def route():
    # 1.50 m lateral half span, 0.83 m deep turn. Bidirectional endpoints are virtual pads.
    out=[]
    for i in range(175):
        t=i/174;out.append((1.50,-.80+4.35*t,0.,1.))
    for j in range(1,192):
        a=math.pi*j/191;dx=1.50*math.sin(a);dz=.83*math.cos(a);r=math.hypot(dx,dz)
        out.append((3.-1.50*math.cos(a),3.55+.83*math.sin(a),dx/r,dz/r))
    for i in range(1,175):
        t=i/174;out.append((4.50,3.55-4.35*t,0.,-1.))
    return out

