"""Read the three authored First Light FBX meshes in Blender. Invoked by herbarium_pack.py."""
import hashlib
import json
from pathlib import Path
import sys

import bpy
import numpy as np


def values(rows, key, count, dtype='<f4'):
    data = np.empty((len(rows), count), dtype)
    rows.foreach_get(key, data.ravel())
    return data


def check(condition, name, reason):
    if not condition:
        raise ValueError(f'{name}: {reason}')


def read_mesh(obj, expected, base_map, folder, level):
    mesh = obj.data
    name = obj.name
    check(len(mesh.uv_layers) == len(mesh.color_attributes) == len(mesh.materials) == 1,
          name, 'expected a single pigment atlas, UV set and wind layer')
    images = [n.image for n in mesh.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE']
    check(len(images) == 1 and Path(bpy.path.abspath(images[0].filepath)).name == base_map,
          name, 'relative pigment link does not match the handoff')
    check(np.allclose(np.array(obj.matrix_world), np.eye(4), atol=.0001), name,
          'pivot or units differ from the soil-relative, metre-scale geometry')
    mesh.calc_loop_triangles()
    check(len(mesh.loop_triangles) == expected['triangles'], name, 'triangle count mismatch')
    pos = values(mesh.vertices, 'co', 3)
    shape = hashlib.sha256(np.round(np.sort(pos, axis=0), 5).tobytes()).hexdigest()[:20]
    check(shape == expected['shape_key'], name, f'FBX position checksum mismatch ({shape})')
    check(mesh.has_custom_normals, name, 'original corner normals missing')
    normals = values(mesh.corner_normals, 'vector', 3)
    uv = values(mesh.uv_layers[0].data, 'uv', 2)
    layer = mesh.color_attributes[0]
    wind = values(layer.data, 'color', 4)
    src = values(mesh.loops, 'vertex_index', 1, '<i4').ravel()
    if layer.domain == 'POINT':
        wind = wind[src]
    else:
        check(layer.domain == 'CORNER', name, 'unsupported color attribute domain')
    check(np.all((wind >= -1e-6) & (wind <= 1.000001)) and np.all(wind[:, 3] == 1), name,
          'invalid linear vertex colors')
    roots = pos[src, 2] < .00005
    check(np.count_nonzero(roots) == expected['pin_count_sampled'] and not np.any(wind[roots, 0] > .0001),
          name, 'wind pins differ from authored soil contacts')
    check(abs(wind[:, 0].max()-expected['max_sway']) < .0001, name, 'sway range differs from handoff')
    check(np.all((uv > 0) & (uv < 1)), name, 'unmapped or wrapped atlas coordinates')
    check(np.allclose(np.linalg.norm(normals, axis=1), 1., atol=.002), name, 'invalid normal')
    check(np.allclose([pos.min(0), pos.max(0)], expected['bounds_m_z_up'], atol=.00002),
          name, 'FBX bounds mismatch')
    # Preserve every corner domain. Hard facets and painted seams may use the same position.
    triangles = values(mesh.loop_triangles, 'loops', 3, '<i4')
    np.savez(folder / f'{folder.name}-{level}.npz', pos=pos[src], normal=normals,
             uv=uv, wind=wind, triangles=triangles)


def read_plant(folder):
    info = json.loads((folder / (folder.name+'.json')).read_text())
    inputs = info['integration']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # The source writes LINEAR Breeze colors. The usual sRGB color conversion
    # would shorten the motion of all but the uppermost branches.
    bpy.ops.import_scene.fbx(filepath=str(folder / inputs['fbx']), use_image_search=False,
                             use_custom_normals=True, colors_type='LINEAR', use_anim=False)
    objects = {obj.name: obj for obj in bpy.context.scene.objects if obj.type == 'MESH'}
    check(set(objects) == {m['mesh'] for m in info['meshes']}, folder.name, 'unexpected FBX objects')
    for level, expected in enumerate(info['meshes']):
        name = expected['mesh']
        check(name == info['id']+f'_LOD{level}', name, 'authored LOD names out of order')
        read_mesh(objects[name], expected, inputs['base_map'], folder, level)
    print('Verified FBX', folder.name, flush=True)


if __name__ == '__main__':
    root = Path(sys.argv[sys.argv.index('--')+1])
    for folder in sorted(root.glob('FL[0-9][0-9][0-9]')):
        read_plant(folder)
    (root / 'blender.txt').write_text(bpy.app.version_string)
