"""Evidence only; Blender Cycles stills from the actual fit. No saved scene or peer exports."""
import bpy,sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import *
from plan import make
peers=[Path(s).resolve() for s in sys.argv[sys.argv.index('--')+1:]]
s=reset()
s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.58,.72,.95,1.)
s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.70
s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.sample_clamp_indirect=1.65
light((17,11,-2),3.0,.12,(1,.84,.69),target=(9,0,7.5),sun=True)
light((4,6,12),650,4.1,(.95,.83,.73),target=(7.,1.,11.6))
light((14,5,4),460,2.8,(1.,.88,.75),target=(12.5,.93,2.0))
light((16,5,14),330,2.7,(1.,.76,.54),target=(16.,1.,11.))
groups,r,moves,lid=make(0,peers)
camera((9.,30.,7.5),(9.,0.,7.5),21.3)
s.camera.rotation_euler=(0.,0.,0.)
do('Plan',1278,1080,10)
for name,eye,target,lens in [
    ('A-Threshold',(4.5,1.60,-2.8),(4.5,1.29,2.05),22),
    ('B-Bench',(7.5,1.60,10.10),(7.46,.78,12.19),28),
    ('C-Pantry',(14.20,1.60,3.32),(12.39,1.05,2.00),25),
    ('D-Bed',(13.50,1.60,11.1),(16.35,.83,12.79),24)]:
    camera(eye,target,4,lens,False)
    do(name,800,520,19)
camera((-2.0,29,-11),(9.,.8,7.5),25.9)
do("Loft",1140,970,13)

