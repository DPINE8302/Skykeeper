"""Unannotated catalogue singles. Use actual sealed v001 LOD0 geometry, no decimation or mirroring."""
from pathlib import Path
import sys,zipfile,hashlib,json,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
views={
 'AGR-01':(26,14),'AGR-02':(28,21),'AGR-03':(33,8),'AGR-04':(22,28),'LMP-01':(17,13),
 'FUR-04':(29,26),'FUR-06':(24,20),'HOM-03':(18,12),'KIT-05':(25,20),
 'FUR-01':(29,18),'FUR-02':(28,16),'KIT-04':(15,35),'HOM-01':(24,16),'KIT-03':(19,24),
 'HOM-02':(26,16),'KIT-02':(28,21),'AGR-06':(23,21),'AGR-08':(25,14),
 'HOM-04':(25,23),'HOM-05':(22,14),'HOM-06':(22,10)}
D=ROOT/'renders';D.mkdir(exist_ok=True)
def single(f,src):
 asset=f.name.split('_')[0];azi,el=views[asset]
 source=hashlib.sha256(f.read_bytes()).hexdigest()
 clean();bpy.ops.import_scene.gltf(filepath=str(f),import_pack_images=True)
 bpy.context.view_layer.update()
 edges=[o.matrix_world@p.co for o in bpy.context.scene.objects if o.type=='MESH' for p in o.data.vertices]
 assert edges and min(p.z for p in edges)>-.001
 direction=V((sin(radians(azi))*cos(radians(el)),-cos(radians(azi))*cos(radians(el)),sin(radians(el))))
 aim=(-direction).to_track_quat('-Z','Y');screen=np.array([aim.inverted()@p for p in edges])
 lo=screen.min(0);hi=screen.max(0);dx,dy=(hi-lo)[:2]
 focus=aim@V((hi+lo)*.5);scale=max(dx,dy)*1.195
 w=int(round(1600*max(.56,dx/max(dx,dy))/2)*2);h=int(round(1600*max(.56,dy/max(dx,dy))/2)*2)
 sc=stage_lights();sc.cycles.samples=18;sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1
 sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.128;sc.cycles.adaptive_min_samples=6
 sc.cycles.sample_clamp_indirect=1.65;sc.cycles.sample_clamp_direct=9
 floor=bpy.data.objects['Studio floor'];floor.data.materials[0]=mat('Neutral',(.385,.376,.355))
 floor.location.z=min(v.z for v in edges)-.00035
 sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.49
 sc.view_settings.exposure=-.78
 print('FIT BEGIN',asset,w,h,flush=True)
 render('../tmp/'+asset,focus,scale,azi,el,w,h)
 fn=D/(asset+'.webp')
 subprocess.run(['convert',str(ROOT/'tmp'/(asset+'.png')),'-strip','-quality','90',str(fn)],check=True)
 assert fn.stat().st_size<6000000 and subprocess.check_output(['identify','-format','%wx%h',str(fn)]).decode()==f'{w}x{h}'
 blob=fn.read_bytes()
 assert all(s not in blob for s in [b'EXIF',b'XMP ',b'ICCP',b'https:'])
 info=dict(id=asset,revision=src,sourceLOD0=source,w=w,h=h,bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest(),angle=[azi,el],dimensionsXYZ=np.ptp(np.array(edges),axis=0)[[0,2,1]].round(5).tolist())
 (ROOT/'tmp'/(asset+'.json')).write_text(json.dumps(info))
 print('FIT COMPLETE',asset,len(blob),source,flush=True)
for f in sorted((ROOT/'out').glob('HOM-*_LOD0.glb')):single(f,'SK-45-v001')
