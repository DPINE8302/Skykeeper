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
def drawer_fit():
 sc=bpy.context.scene;v,f=extract(sc.objects['Drawer']);blocks={k:bvh(*extract(sc.objects[k])) for k in ['PineTrestles','WorkSurface']}
 bad=[]
 for i,y in enumerate(np.linspace(0,-.294,99)):
  moving=bvh(v+[0,y,0],f)
  for k,b in blocks.items():
   if moving.overlap(b):bad.append([i,k])
 print('Slide hits',len(bad),bad[:4],flush=True)
 assert not bad
 return dict(travel_m=.294,samples=99,drawerFrameHits=bad,openFrontProjection_m=round(-float(v[:,1].min())+.294,5))
def lamp_fit(j,n):
 o=bpy.context.scene.objects['Flame']
 slot=n['SOCKET_Wick']['translation'];pivot=n['Flame']['translation']
 assert np.allclose(slot,pivot)
 assert o.parent and o.type=='MESH'
 energy=[]
 for mat in o.data.materials:
  bs=next(nd for nd in mat.node_tree.nodes if nd.type=='BSDF_PRINCIPLED')
  energy.append(float(bs.inputs['Emission Strength'].default_value))
 assert len(energy)>0 and max(energy)>0
 return dict(wick=slot,flamePivot=pivot,emissionStrength=energy,dedicatedFlameNode=True)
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
 if asset=='AGR-04' and not l:
  j['test']=drawer_fit()
 if asset=='LMP-01':j['test']=lamp_fit(j,n)
 j['withinBudget']=tris<=[3000,1000,250][l]
 j['meetsEnvelope']=bool(np.allclose(extent[[0,2,1]],{'AGR-04':[1.5,.9,.7],'LMP-01':[.24,.45,.24]}[asset],atol=.001))
 print('Gate',root.name,j['withinBudget'],j['meetsEnvelope'])
 assert not bad and not badUV
 return j
if __name__=='__main__':
 for asset in sys.argv[sys.argv.index('--')+1:]:
  results=[qa(asset,l) for l in [0,1,2]]
  (ROOT/f'review/{asset}-readback.json').write_text(json.dumps(results,indent=2))

