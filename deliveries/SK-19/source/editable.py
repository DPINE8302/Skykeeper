"""Read-only verification of the packed editable .blend, not a Unity import."""
import bpy, bmesh, json, os, hashlib, numpy as np
from pathlib import Path
base=Path(__file__).resolve().parents[1];os.chdir(base)
bpy.ops.wm.open_mainfile(filepath=str(base/'source/SK-19.blend'))
results={'version':bpy.app.version_string,'packed_textures':{},'meshes':{},'geometry_hashes':{},'sources':{}}
for image in bpy.data.images:
    if not image.filepath:continue
    results['packed_textures'][image.name]=dict(packed=bool(image.packed_file),size=list(image.size),space=image.colorspace_settings.name)
for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    bm=bmesh.new();bm.from_mesh(o.data)
    diag={'triangles':sum(len(f.verts)-2 for f in bm.faces),'boundary_or_nonmanifold':sum(not e.is_manifold for e in bm.edges),
    'inconsistent_edges':sum(not e.is_contiguous for e in bm.edges),
    'unreferenced':sum(len(v.link_faces)==0 for v in bm.verts),
    'connected_components':0,'inverted_components':0,'zero_volume_components':0}
    pool=set(bm.faces)
    while pool:
        q=[pool.pop()];volume=0
        while q:
            face=q.pop()
            vv=list(face.verts);origin=vv[0].co
            for a,b in zip(vv[1:],vv[2:]):volume+=origin.dot(a.co.cross(b.co))/6
            for e in face.edges:
                for f in e.link_faces:
                    if f in pool:pool.remove(f);q.append(f)
        diag['connected_components']+=1
        diag['inverted_components']+=int(volume<0)
        diag['zero_volume_components']+=int(abs(volume)<1e-11)
    results['meshes'][o.name]=diag
    if any(diag[k] for k in ['boundary_or_nonmanifold','inconsistent_edges','unreferenced','inverted_components','zero_volume_components']):print('REVIEW',o.name,diag)
    bm.free()
for f in sorted(Path('exports').glob('*.glb')):
    results['geometry_hashes'][f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
with open('qa/editable.json','w') as f:json.dump(results,f,indent=2)
print('PACK',results['packed_textures'])


