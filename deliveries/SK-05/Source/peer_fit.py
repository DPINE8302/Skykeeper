"""Optional read-only peer test. Blender -b -P Source/peer_fit.py -- <AGR-03_LOD0.glb> <WAL-02_LOD0.glb>"""
from pathlib import Path
import sys,hashlib,bpy,json,math,os
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path.cwd()/'Source'))
from inspect_blender import reset,load,light,camera,render,D,point,floor
sc=reset()
ladder,wall=map(Path,sys.argv[sys.argv.index('--')+1:])
def group(path,loc,turn=0):
    prev=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()),import_pack_images=True)
    objs=list(set(bpy.data.objects)-prev)
    for ob in objs:
        if ob.parent is None:
            ob.matrix_world=Matrix.Translation(Vector(loc))@Matrix.Rotation(turn,4,'Z')@ob.matrix_world
    bpy.context.view_layer.update()
    return [o for o in objs if o.type=='MESH']
def mesh(obs):
    verts=[];faces=[]
    for ob in obs:
        b=len(verts);v=[ob.matrix_world@p.co for p in ob.data.vertices];verts+=v
        faces.extend([[b+i for i in f.vertices] for f in ob.data.loop_triangles])
    lo=[min(v[i] for v in verts) for i in range(3)];hi=[max(v[i] for v in verts) for i in range(3)]
    return BVHTree.FromPolygons(verts,faces,all_triangles=True),lo,hi
def tag(path):
    return dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
tree=load('TRE-02',0);tree.location=(5.4,0,0)
tree2=tree.copy();bpy.context.collection.objects.link(tree2);tree2.location=(-5.4,.5,0);tree2.rotation_euler.z=math.pi
veg=[tree,tree2]
for name,x,y in [('FLR2-01',3.84,-1.64),('FLR2-02',4.25,-.76),('FLR2-02',6.56,.4),('FLR2-02',-3.84,-1.21),('FLR2-01',-4.51,-.2)]:
    ob=load(name,0) if not D.objects.get(name+'_LOD0') else D.objects[name+'_LOD0'].copy()
    if not ob.users_collection:bpy.context.collection.objects.link(ob)
    ob.location=(x,y,0);veg.append(ob)
L=group(ladder,(5.4,-1.70,0));W=group(wall,(1.5,2.5,0),math.pi)
bpy.context.view_layer.update()
lv,lmin,lmax=mesh(L);wv,wmin,wmax=mesh(W)
print('External bounds',lmin,lmax,wmin,wmax,flush=True)
assert max(abs((lmax[i]-lmin[i])-[.6,.7,2.5][i]) for i in range(3))<.002
assert abs((lmin[0]+lmax[0])*.5-5.4)<.002 and abs((lmin[1]+lmax[1])*.5+1.70)<.002
assert abs((wmax[0]+wmin[0])*.5)<.02
result=dict(AGR_03=tag(ladder),WAL_02=tag(wall),externalGeometryIncluded=False,
    capsuleRecipe=dict(type='vertical',center_y_m=.72,radius_m=.26,height_m=1.44),
    laneWidth_m=2,bufferPerSide_m=2,ladderSize_XYZ_m=[.60,2.50,.70],
    sourceToContactZ_m=1.70,fruitSocketXYZ_m=[0,2.65,1.30],
    lateralReach_m=.40,clearanceChecks=[])
for ob in veg:
    b,lo,hi=mesh([ob]);hitsL=len(lv.overlap(b));hitsW=len(wv.overlap(b))
    gap=min(abs(lo[0]),abs(hi[0]))-1
    print(ob.name,lo,hi,hitsL,hitsW,gap,flush=True)
    assert hitsL==0 and hitsW==0 and gap>=2 and hi[0]*lo[0]>0
    result['clearanceChecks'].append(dict(name=ob.name,triOverlapLadder=hitsL,triOverlapThreshold=hitsW,gapFromPathEdge_m=round(gap,4)))
Path('Tests/peer_fit.json').write_text(json.dumps(result,indent=2))
light();floor()
cam=camera(sc,(2.5,-18.5,4.85),(0,0,1.785),16.05)
w=int(os.getenv('RES',1100))
render(sc,'L1_CrossFit',w,round(w*.425))
for ob in W:ob.hide_render=True
cam.location=(9.1,-8.2,2.55);cam.data.ortho_scale=5.9;point(cam,(5.22,-.38,1.85));render(sc,'L1_Harvest',w,round(w*.845))

