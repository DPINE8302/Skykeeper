"""Read-only release checks; run in unpacked root after QA artifacts are populated."""
from pathlib import Path
from PIL import Image
import hashlib,subprocess,json
D=Path(__file__).resolve().parents[1]
def q(name):return json.loads((D/'qa'/(name+'.json')).read_text())
for n in ['station','axis','source-check','register']:assert q(n)
imports=q('reimport');audits=q('audit');atlas=q('atlas')
assert len(imports)==len(audits)==len(atlas)==3
for i,(r,a,m)in enumerate(zip(imports,audits,atlas)):
 assert a['file']==r['file']==m['file']=='AST-03_LOD'+str(i)+'.glb'
 assert hashlib.sha256((D/'glb'/a['file']).read_bytes()).hexdigest()==a['sha256']
 assert a['triangles']==r['triangles']<=[18000,7000,2000][i]
 assert r['dimensions']==[1.4,1.6,1.4] and len(r['meshes'])==5
 assert not any(r[k]for k in ['missingImages','badNormals','degenerateFaces','zeroAreaUV','missingUV'])
 assert all(not a[k]for k in ['degenerate','badNormals','badTangents','backwardsNormals','externalRefs'])
 assert all(not(z['boundaryEdgesAt1um']or z['coincidentEdgesAt1um'])for z in a['shells'])
 assert abs(a['texelsPerM_weighted']-512)<1
 assert len(m['pages'])==4 and all(not p['overlap_pairs'] and (D/'maps'/'paint'/p['page']).exists()for p in m['pages'])
assert all(not z['contacts']for z in q('travel'))and sum(z['group_pair_tests']for z in q('travel'))==14400
assert all(r['margin']>.005 for r in q('envelope')) and len(q('envelope'))==4
assert len(q('register')['stops'])==24 and all(r['pointer_depth_wins']for r in q('register')['stops'])
for f in ['qa/AST-03-views','qa/keeper-station','qa/register','render/beauty','render/wire','render/night']:
 im=Image.open(D/(f+'.png'));im.verify()
assert len(q('source-check'))==2 and all(not p['missing'] and p['packed_bitmaps']==16 for p in q('source-check'))
video=D/'qa'/'procession.mp4'
subprocess.run(['ffmpeg','-v','error','-threads','1','-xerror','-i',str(video),'-f','null','-'],check=True)
assert int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',str(video)]))==216
print('Preflight passed: 3 LOD imports, 4 motion assemblies, 24 stops, 12 UV1 pages, 2 packed sources, 6 PNGs, 216 video frames.')
