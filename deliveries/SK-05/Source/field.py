"""Review-only orchard row study at 1.62 m, not game terrain or a site placement."""
import bpy,sys,os,math,random,json
from pathlib import Path
from mathutils import Vector
from math import *
sys.path.insert(0,str(Path.cwd()/'Source'))
from inspect_blender import reset,load,light,camera,render,D,point
rng=random.Random(517)
sc=reset()
sc.view_settings.exposure=-.17
sc.cycles.max_bounces=2
sc.cycles.transparent_max_bounces=22
def colour_ramp(nt,socket,keys):
    n=nt.nodes.new('ShaderNodeValToRGB');r=n.color_ramp;r.interpolation='EASE'
    for i,(t,c) in enumerate(keys):
        stop=r.elements[i] if i<2 else r.elements.new(t)
        stop.position=t;stop.color=(*c,1)
    nt.links.new(socket,n.inputs[0]);return n.outputs[0]
def calc(nt,op,a,b):
    n=nt.nodes.new('ShaderNodeMath');n.operation=op
    for i,k in enumerate((a,b)):
        if isinstance(k,(float,int)):n.inputs[i].default_value=k
        else:nt.links.new(k,n.inputs[i])
    return n.outputs[0]
def shader(noiseScale=1.):
    # No external textures or artwork. Review surface only: a 2 m lane,
    # irregular light verges, and a distant air-perspective horizon.
    bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-.001))
    obj=bpy.context.object;obj.name='QA surface (not exported)'
    mat=D.materials.new('QA • path and slope bands');mat.use_nodes=True;obj.data.materials.append(mat)
    nt=mat.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    pos=nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    split=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(pos,split.inputs[0])
    def noise(scale):
        n=nt.nodes.new('ShaderNodeTexNoise');nt.links.new(pos,n.inputs[0]);n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=4;return n.outputs[0]
    large=noise(.58);fine=noise(6.2)
    lane=calc(nt,'ABSOLUTE',split.outputs[0],0)
    jitter=calc(nt,'MULTIPLY',calc(nt,'SUBTRACT',large,.5),1.34)
    edge=calc(nt,'ADD',lane,jitter)
    fac=calc(nt,'DIVIDE',edge,5.)
    rgb=colour_ramp(nt,fac,[(0,(.51,.345,.16)),(.185,(.6,.45,.23)),(.265,(.46,.328,.126)),(.37,(.36,.35,.071)),(.62,(.17,.24,.051)),(1,(.17,.28,.06))])
    varcol=colour_ramp(nt,calc(nt,'ADD',calc(nt,'MULTIPLY',fine,.52),calc(nt,'MULTIPLY',large,.48)),[(.25,(.24,.21,.12)),(.48,(.66,.65,.42)),(.72,(1.,.98,.85))])
    mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.84
    nt.links.new(rgb,mix.inputs[1]);nt.links.new(varcol,mix.inputs[2])
    fading=calc(nt,'DIVIDE',split.outputs[1],56.)
    haze=nt.nodes.new('ShaderNodeMixRGB');haze.inputs[2].default_value=(.55,.66,.76,1)
    nt.links.new(fading,haze.inputs[0]);nt.links.new(mix.outputs[0],haze.inputs[1])
    nt.links.new(haze.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=.96
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.021;bump.inputs['Strength'].default_value=.72
    nt.links.new(fine,bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
def sky():
    nt=sc.world.node_tree;n=nt.nodes;z=n.new('ShaderNodeSeparateXYZ')
    nt.links.new(n.new('ShaderNodeTexCoord').outputs['Generated'],z.inputs[0])
    ramp=colour_ramp(nt,calc(nt,'MULTIPLY',calc(nt,'ABSOLUTE',z.outputs[2],0),2.75),[(0,(1.88,1.80,1.50)),(.21,(.91,1.47,2.10)),(.76,(.27,.81,1.61)),(1,(.16,.53,1.3))])
    sky=n.new('ShaderNodeMixRGB');sky.inputs[1].default_value=(.83,.89,1.,1)
    nt.links.new(n.new('ShaderNodeLightPath').outputs['Is Camera Ray'],sky.inputs[0]);nt.links.new(ramp,sky.inputs[2])
    nt.links.new(sky.outputs[0],n.get('Background').inputs[0]);n.get('Background').inputs[1].default_value=1.06
def orchard():
    shader();sky();light()
    sun=D.objects['Afternoon'];sun.location=(-6,-3,7);point(sun,(0,0,0));sun.data.energy=3.79
    sun.data.angle=.075;sun.data.color=(1,.825,.563)
    D.objects['Edge'].data.energy=1.95
    cam=camera(sc,(.85,-9.3,1.62),(5.15,2.,1.65),0);cam.data.lens=30.
    cache={};checks=[]
    def place(name,lod,loc,theta,s):
        key=(name,lod)
        if key not in cache:cache[key]=load(name,lod);ob=cache[key]
        else:
            ob=cache[key].copy();bpy.context.collection.objects.link(ob)
        ob.location=loc;ob.rotation_euler.z=theta;ob.scale=(s,)*3
        return ob
    for sign in [-1,1]:
        for row in range(2):
            for j in range(9):
                y=-5.5+j*4.75+row*2.3+(sign+1)*.82
                x=sign*(5.22+row*4.85+rng.uniform(.02,.31))
                lod=0 if j<=3 and row==0 else (1 if j<=6 else 2)
                ob=place('TRE-02',lod,(x,y,0),rng.randint(0,3)*pi/2,rng.uniform(.87,1.018))
            for j in range(36 if not row else 17):
                x=sign*(3.91+rng.uniform(0,1.32)+row*3.8)
                y=-5.9+j*.91+row*1.85+rng.uniform(-.10,.14)
                name='FLR2-01' if (j+row)%3==0 else 'FLR2-02'
                ob=place(name,0 if y<4 else 1 if y<9 else 2,(x,y,0),rng.uniform(0,tau),rng.uniform(.64,1.04))
    bpy.context.view_layer.update()
    for ob in sc.objects:
        if not ob.name.startswith(('TRE-02','FLR2')):continue
        bbox=[ob.matrix_world@Vector(b) for b in ob.bound_box]
        gap=min(abs(p.x) for p in bbox)-1
        assert gap>=2, (ob.name,gap)
        checks.append((ob.name,round(gap,4)))
    Path('Tests/row.json').write_text(json.dumps(dict(cameraHeight_m=1.62,nominalLaneWidth_m=2,instances=len(checks),minimumGapFromPathEdge_m=min(k[1] for k in checks),individualChecks=checks),indent=2))
    print('ROW',len(checks),min(k[1] for k in checks),flush=True)
    w=int(os.getenv('RES',1200));render(sc,'L1_EyeLine',w,round(w*9/16))
orchard()

