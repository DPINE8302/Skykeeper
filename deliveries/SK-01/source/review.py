"""Fresh GLB reimport with dependency, render budget and geometry checks."""
from pathlib import Path
import bpy,json,os,numpy as np,sys,struct
import bmesh
from mathutils import Vector as V
here=Path(__file__).resolve().parents[1]
os.chdir(here)
audit={}
for glb in sorted(Path('exports').glob('*.glb')):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb.absolute()),merge_vertices=False)
    with glb.open('rb') as f:
        f.seek(12);n,typ=struct.unpack('<II',f.read(8));j=json.loads(f.read(n))
    record={'root':[(o.name,list(o.location)) for o in bpy.context.scene.objects if o.parent is None],
       'embedded_images':len(j.get('images',[])),
       'external_uris':[it['uri'] for it in j.get('images',[])+j.get('buffers',[]) if 'uri' in it],
       'sockets':{o.name:np.round([o.location.x,o.location.z,-o.location.y],4).tolist() for o in bpy.context.scene.objects if o.type=='EMPTY' and o.parent},
       'primitives':len([p for m in j.get('meshes',[]) for p in m['primitives']]),
       'tangents':all('TANGENT' in p['attributes'] for m in j.get('meshes',[]) for p in m['primitives']),'parts':{}}
    for obj in bpy.context.scene.objects:
        if obj.type!='MESH':continue
        mesh=obj.data
        verts=np.array([obj.matrix_world@v.co for v in mesh.vertices])
        verts=verts[:,[0,2,1]];verts[:,2]*=-1
        lo=verts.min(axis=0);hi=verts.max(axis=0)
        uv=[]
        for lyr in mesh.uv_layers:
            arr=np.array([l.uv for l in lyr.data]);u,v,w=arr.reshape((-1,3,2)).transpose((1,0,2))
            a=v-u;b=w-u
            uv.append(dict(finite=bool(np.isfinite(arr).all()),range=[float(arr.min()),float(arr.max())],zero=int(np.sum(np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])<1e-14))))
        rec={'min':lo.round(5).tolist(),'max':hi.round(5).tolist(),'size':(hi-lo).round(5).tolist(),'tri':len(mesh.polygons),'UV':uv,
             'materials':[m.name for m in mesh.materials],'zero_area':sum(1 for f in mesh.polygons if f.area<1e-12),
             'bad_normals':sum(1 for v in mesh.vertices if v.normal.length<.98),'finite_positions':bool(np.isfinite(verts).all())}
        record['parts'][obj.name]=rec
        print('CHECK',glb.name,obj.name,rec['size'],rec['tri'],'bad',rec['zero_area'],rec['bad_normals'],[p['zero'] for p in uv],record['tangents'])
    audit[glb.name]=record
with open('qa/reimport.json','w') as f:json.dump(audit,f,indent=2)

