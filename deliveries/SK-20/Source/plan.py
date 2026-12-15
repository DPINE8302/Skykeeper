"""Disposable single-house L-02 plan. Imports read-only candidates. No world or scene is saved."""
import sys,math,bpy,hashlib,json
from pathlib import Path
from mathutils import Vector,Matrix
from collections import Counter
P=Path(__file__).resolve().parents[1]
plan=json.loads((P/'Tests'/'Atlas-L-02.json').read_text())
def B(p):return Vector((p[0],-p[2],p[1]))
def Y(v):return tuple(round(x,6) for x in (v[0],v[2],-v[1]))
def turn(a):return Matrix.Rotation(math.radians(a),3,'Z')
def empty(name,parent=None):
    p=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(p);p.parent=parent;return p
def make(lod,paths):
    path2,path8,path9,path15=paths
    base=empty("FIT_L02") 
    models={};sources={};poses={};groups={};membership={};moves=[]
    def place(id,name,at,yaw=0,kind='specified'):
        source={'TRM':P/'Models','WAL':path8 if id=='WAL-03' else path2,'DOR':path2,'WIN':path8,'FLR':path8,'AGR':path9,'LMP':path9,'FUR':path15,'HOM':path15,'KIT':path15}[id[:3]]
        if id not in models:
            f=source/(id+'_LOD%d.glb'%lod)
            sources[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
            bpy.ops.object.select_all(action='DESELECT')
            bpy.ops.import_scene.gltf(filepath=str(f))
            tree=list(bpy.context.selected_objects)
            root=next(o for o in tree if o.parent is None)
            assert sum(o.parent is None for o in tree)==1
            core={o.name:o for o in tree}
            models[id]=(root,core)
        else:
            root0,items=models[id]
            core={}
            for tag,o in items.items():
                cp=o.copy();bpy.context.collection.objects.link(cp);core[tag]=cp
            for key,o in items.items():
                if o!=root0:core[key].parent=core[o.parent.name]
            root=core[root0.name]
        root.parent=base;root.location=B(at);root.rotation_mode='XYZ'
        root.rotation_euler.z=math.radians(yaw)
        poses[name]=dict(id=id,at=at,yaw=yaw,scope=kind)
        groups[name]=[o for o in core.values() if o.type=='MESH']
        membership[name]=core
        return core
    def socket(core,tag):
        bpy.context.view_layer.update()
        obj=next(o for key,o in core.items() if key.startswith(tag))
        return Y(obj.matrix_world.translation)
    def doorway(name,at,yaw,kind):
        bay=place('WAL-02',name,at,yaw,kind)
        hinge=socket(bay,'SOCKET_Hinge')
        leaf=place('DOR-01',name+'.leaf',hinge,yaw,kind)
        x=leaf['Latch_X'];h=leaf['Hinge_Y'];h.rotation_mode='XYZ'
        if not moves:x.location.x-=.133 # copies inherit the first unlatched pose
        h.rotation_euler.z=math.radians(-100)
        moves.append((name,h));return bay
    frames=[((0,0,0),0),((18,0,0),-90),((18,0,15),180),((0,0,15),90)]
    for i,run in enumerate(plan['walls']):
        start,a=frames[i]
        for j,id in enumerate(run):
            name='edge.%d.%d'%(i,j)
            def pos(u,y=0):return Y(B(start)+turn(a)@B((3*j+u,y,0)))
            if id=='WAL-02':
                entry=doorway(name,pos(0),a,'specified')
            else:
                place(id,name,pos(0),a)
                if id=='WAL-03':place('WIN-01',name+'.sash',pos(1.5,.85),a)
    for i in range(6):
        for j in range(5):place('FLR-01','flags.%d.%d'%(i,j),(3*i,0,3*j))
    # Single plinth at entry only; isolated fit. Not a full foundation.
    place('TRM-01','threshold.base',(3,0,0),0,'support trial')
    # Wider exterior model tested at authored interior door locations; candidate, not a BOM change.
    interior='interior door trial'
    pantry=doorway('pantry',(12,0,6),90,interior)
    bed=doorway('sleep',(12,0,9),0,interior)
    for core,point in zip((pantry,bed),plan['openings']):
        assert math.dist(socket(core,'SOCKET_Threshold'),(point[2],0,point[3]))<1e-5
    mat=bpy.data.materials.new('QA · layout only');mat.use_nodes=True
    mat.node_tree.nodes.get("Principled BSDF").inputs['Base Color'].default_value=(.091,.221,.275,1.)
    for j,(ax,az,bx,bz) in enumerate(plan['segments'][5:]):
        if ax==bx==12 and az>=3 and bz<=6:continue
        if az==bz==9 and ax>=12 and bx<=15:continue
        name='QA.partition.%02d'%j
        # Hold rear/wall attachment details for CORE; trim against the inner perimeter plane.
        if az==0:az=.15
        if bz==15:bz=14.85
        if bx==18:bx=17.85
        centre=((ax+bx)*.5,1.8,(az+bz)*.5);size=(abs(bx-ax) or .2,3.6,abs(bz-az) or .2)
        bpy.ops.mesh.primitive_cube_add(size=1,location=B(centre));o=bpy.context.object;o.name=name;o.parent=base
        o.scale=(size[0],size[2],size[1]);o.data.materials.append(mat)
        poses[name]=dict(id="QA",at=centre,size=size,scope='partition proxy');groups[name]=[o]
    bench=place('AGR-04','bench',(7.5,0,12.32),180)
    place('LMP-01','lamp',socket(bench,'SOCKET_Lamp'),180)
    place('FUR-04','bed',(16.32,0,13.6),180,'dressing')
    chest=place('FUR-06','chest',(16.32,0,11.78),180,'dressing')
    lid=next(o for k,o in chest.items() if "HingedLid" in k)
    lid.rotation_mode='XYZ';lid.rotation_euler.x=math.radians(-104)
    rack=place('HOM-03','rack',(12.12,0,2.05),90,'dressing')
    place('KIT-05','pitcher',socket(rack,'SOCKET_Pitcher'),90,'dressing')
    threshold=socket(entry,'SOCKET_Threshold')
    assert threshold==(4.5,0.,0.)
    nominal=Counter(row['id'] for row in poses.values() if row['scope']=='specified')
    assert nominal==Counter(plan['kit']),nominal
    angle=plan['yawIn']
    target=(plan['doorXZ'][0],plan['y'],plan['doorXZ'][1])
    base.rotation_euler.z=math.radians(angle);base.location=B(target)-turn(angle)@B(threshold)
    readback=socket(entry,'SOCKET_Threshold')
    error=math.dist(target,readback)
    assert error<.001
    center=Y(base.matrix_world@B((9.,0.,7.5)))
    centerdiff=math.dist([center[0],center[2]],plan['centre'])
    base.rotation_euler.z=0;base.location=(0,0,0)
    bpy.context.view_layer.update()
    anchor=dict(local_door=threshold,expected=target,actual=readback,error_m=error,yaw=angle,world_center_from_door=center,atlas_center_XZ=plan['centre'],center_residual_m=centerdiff)
    return groups,dict(lod=lod,sources=sources,anchor=anchor,required_kit=dict(nominal),placements=poses),moves,lid

if __name__=='__main__':
    paths=[Path(s).resolve() for s in sys.argv[sys.argv.index('--')+1:]]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups,r,moves,lid=make(0,paths)
    print('Anchor',r['anchor'],len(groups),lid.name,len(moves),r['placements']['pitcher'],r['placements']['lamp'])
    for name in ('bench','lamp','bed','chest','rack','pitcher','pantry.leaf','sleep.leaf','edge.0.1.leaf'):
        print(name,[(min(k),max(k)) for k in zip(*[Y(o.matrix_world@v.co) for o in groups[name] for v in o.data.vertices])])
