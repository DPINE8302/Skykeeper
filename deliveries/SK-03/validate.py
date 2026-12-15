"""Readback checks for exported orchard kit. Clean Blender scene for each GLB. No Unity emulation."""
import sys,os,json,struct,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
from mathutils.bvhtree import BVHTree
def rounded(a,n=6):return [round(float(x),n) for x in a]
def raw(fn):
 b=fn.read_bytes();magic,version,total,jn,chunk=struct.unpack_from('<4s4I',b)
 assert magic==b'glTF' and version==2 and total==len(b) and chunk==0x4e4f534a
 j=json.loads(b[20:20+jn]);assert len(j['buffers'])==1 and not j['buffers'][0].get('uri')
 assert all('bufferView' in i for i in j['images'])
 assert all({'POSITION','NORMAL','TEXCOORD_0','TANGENT'}<=set(p['attributes']) for m in j['meshes'] for p in m['primitives'])
 nodes={n['name']:n for n in j['nodes']}
 for n in j['nodes']:assert np.allclose(n.get('scale',[1]*3),[1]*3)
 return dict(sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),mapCount=len(j['images']),
  materialIDs=[i['name'] for i in j['materials']],primitives=sum(len(m['primitives']) for m in j['meshes']),nodes={n:v.get('translation',[0,0,0]) for n,v in nodes.items()}),nodes
def extract(o):
 v=np.array([o.matrix_world@p.co for p in o.data.vertices]);f=np.array([list(p.vertices) for p in o.data.polygons])
 assert np.isfinite(v).all()
 return v,f
def bvh(v,f):
 return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def press_fit():
 # Compare complete rotating handle (outside spindle radius) to all of frame+collar over a dense sweep.
 sc=bpy.context.scene
 f=extract(sc.objects['Frame']);Vf=bvh(*f)
 v,fac=extract(sc.objects['Screw']);rho=np.hypot(v[:,0],v[:,1]-.17)
 fac=fac[(rho[fac].max(1)>.11)&(v[:,2][fac].max(1)>2.15)]
 pv,pf=extract(sc.objects['Platen']);vf,vfaces=extract(sc.objects['Vat']);vat=bvh(vf,vfaces)
 bad=[];minimum=10
 for i,a in enumerate(np.linspace(0,-8*pi,289)):
  dz=.089*a/tau
  vs=(v-[0,.17,0])@np.array([[cos(a),sin(a),0],[-sin(a),cos(a),0],[0,0,1.]])+[0,.17,dz]
  hand=bvh(vs,fac)
  if hand.overlap(Vf):bad.append('handle '+str(i))
  minimum=min(minimum,vs[fac,2].min()-f[0][:,2].max())
  if bvh(pv+[0,0,dz],pf).overlap(vat):bad.append('platen '+str(i))
 print('Sweep',bad[:5],minimum)
 assert not bad and minimum>0
 return dict(samples=289,stroke_m=.356,pitch_m=.089,turns=4,handle_swept_radius_m=round(float(rho.max()),5),handle_frame_min_vertical_gap_m=round(float(minimum),5),platen_vat_intersections=0,handle_frame_intersections=0,scope='Transformed mesh sweep, exact samples, no Unity simulation; spindle bore represented by socket, not a threaded cutout.')
def qa(asset,l):
 clean();root=import_model(asset,l);bpy.context.view_layer.update()
 j,n=raw(ROOT/f'out/{root.name}.glb')
 j['meshStats']={};allv=[];bad=0;badUV=0;tris=0
 for o in root.children_recursive:
  if o.type!='MESH':continue
  v,f=extract(o);allv.extend(v);tris+=len(f)
  surf=v[f];areas=np.linalg.norm(np.cross(surf[:,1]-surf[:,0],surf[:,2]-surf[:,0]),axis=1)*.5
  bad+=int(np.sum(areas<1e-10))
  uv=np.array([q.uv for q in o.data.uv_layers.active.data]).reshape(-1,3,2);assert np.isfinite(uv).all()
  e=uv[:,1]-uv[:,0];d=uv[:,2]-uv[:,0];areaUV=np.abs(e[:,0]*d[:,1]-e[:,1]*d[:,0])*.5
  badUV+=int(np.sum(areaUV<1e-11))
  j['meshStats'][o.name]=dict(triangles=len(f),boundsMin=rounded(v.min(0)),boundsMax=rounded(v.max(0)))
 p=np.array(allv);extent=np.ptp(p,axis=0)
 j.update(readback='Blender '+bpy.app.version_string+' fresh glTF import',triangles=tris,minimumXYZ=rounded(p.min(0)),maximumXYZ=rounded(p.max(0)),boundsXYZ_glTF=rounded(extent[[0,2,1]]),degenerate=bad,collapsedUV=badUV)
 j['basis']='boundsXYZ_glTF is Y-up; meshStats / minimumXYZ / maximumXYZ are Blender Z-up'
 assert np.allclose(root.location,[0]*3)
 print('FIT',root.name,j['boundsXYZ_glTF'],tris,'degenerate',bad,'collapsedUV',badUV,flush=True)
 if not l and asset==1:
  assert np.allclose(n['SOCKET_Runoff']['translation'],[0,.43,1.],atol=.0001)
  j['test']=press_fit()
 j['withinBudget']=tris<=[3000,1000,250][l]
 if not l:
  j['meetsEnvelope']=bool(np.allclose(extent[[0,2,1]],[(2,2.4,2),(.5,.4,.4),(.6,2.5,.7)][asset-1],atol=.001))
 assert not bad and not badUV
 return j
if __name__=='__main__':
 for asset in map(int,sys.argv[sys.argv.index('--')+1:]):
  results=[qa(asset,l) for l in [0,1,2]]
  (ROOT/f'review/AGR-{asset:02d}-readback.json').write_text(json.dumps(results,indent=2))

