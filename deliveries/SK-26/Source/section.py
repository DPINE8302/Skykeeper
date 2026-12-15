"""SK-26 isolated load-path cut. Supply candidate GLB directories 02, 08, 14 and 20, in that order."""
import sys,math,bpy,hashlib,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parents[1];E=3.8350;S=.45;A=math.degrees(math.atan(S))
def B(p):return Vector((p[0],-p[2],p[1]))
def build(level=0,peers=None,open_door=True,lift=0):
    assert peers and len(peers)==4
    groups={};sources={};placements=[]
    def put(k,name,at,yaw=0,slope=0,src=None):
        f=(src if src is not None else peers[2])/(k+'_LOD%d.glb'%level)
        sources[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.import_scene.gltf(filepath=str(f))
        oo=list(bpy.context.selected_objects)
        root=next(o for o in oo if not o.parent)
        root.location=B(at);root.rotation_mode='XYZ'
        root.rotation_euler=(0,-math.radians(slope),math.radians(yaw))
        groups[name]=[o for o in oo if o.type=='MESH']
        placements.append(dict(part=k,occurrence=name,origin=at,yaw_Y=yaw,first_rotate_Z=slope))
        return root
    put('ROF-01','run.A',(0,E+lift*.7,0))
    put('ROF-01','run.B',(3,E+lift*.7,6),180)
    put('ROF-02','ridge',(0,E+1.315+lift*1.6,3))
    for s,name in [(1,'A'),(-1,'B')]:
        z=0 if s>0 else 6
        put('ROF-06','gable.'+name,(-.15-lift*.6,E,z),-90*s)
        put('ROF-07','verge.'+name,(-.15-lift*.6,E+.025+.126*S+lift*.94,z+s*.126),-90*s,A)
    if peers:
        path2,path8=peers[:2]
        put('WAL-02','entry',(0,0,0),src=path2)
        put('DOR-01','leaf',(.667,0,.248),src=path2)
        if open_door:
            bpy.data.objects['Latch_X'].location.x-=.133
            h=bpy.data.objects['Hinge_Y'];h.rotation_mode='XYZ';h.rotation_euler.z=-math.radians(100)
        put('WAL-01','rear',(3,0,6),180,src=path2)
        for i in range(2):
            put('WAL-03','window.'+str(i),(-.15,0.,3+3*i),90,src=path8)
            p=put('WIN-01','unit.'+str(i),(-.15,.85,1.5+3*i),90,src=path8)
            for o in p.children:
                if o.name.startswith('Pivot_'):
                    o.rotation_mode='XYZ';o.rotation_euler.z=math.radians((1 if o.name.startswith('Pivot_L') else -1)*(142 if not i else 0))
            put('FLR-01','floor.'+str(i),(0,0,3*i),src=path8)
    put('TRS-01','truss',(1.50,E,0),-90,src=peers[3])
    put('TRM-01','front_foot',(0,0,0),src=peers[3])
    put('TRM-01','rear_foot',(3,0,6),180,src=peers[3])
    def own(k,name,origin,angle=0,axial=0):
        o=put(k,name,origin,angle,src=P/'Models')
        o.rotation_euler.x=math.radians(axial)
        placements[-1]['first_rotate_X']=axial
        if k=='TRM-02':
            plug=next(ch for ch in o.children if ch.name.startswith("OPT_BlindSlots"))
            keep=name.startswith('band.end')
            placements[-1]['OPT_BlindSlots']=keep
            if not keep:
                children=tuple(plug.children_recursive)
                groups[name]=[m for m in groups[name] if m not in children]
                for c in children:bpy.data.objects.remove(c,do_unlink=True)
                bpy.data.objects.remove(plug,do_unlink=True)
    own('TRM-02','band.front',(0,3.6,0))
    own('TRM-02','band.rear',(3,3.6,6),180)
    for j in range(2):
        own('TRM-02','band.end'+str(j),(-.15,3.6,3+3*j),90)
    angle=math.degrees(math.atan(1.35/2.888))
    for j,x in enumerate((.75,2.25)):
        own('TRS-02','rafter.A'+str(j),(x,E,.112),0,-angle)
        own('TRS-02','rafter.B'+str(j),(x,E,6-.112),180,-angle)
    bpy.context.view_layer.update()
    return groups,dict(level=level,sources=sources,placements=placements)

