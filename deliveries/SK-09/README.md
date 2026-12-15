# The last cutting • L-02 orchard cottage

**SK-09 • Batch 02 • Pippa • two standalone art candidates**  
Source study: Atlas 1.2 at 41ae84cd4b199ec6bfe628617dfa96798dff52be. Family 08 / 07, Sheet 01 / 10 and Lantern player image. The worn gauge, linen pad, binding spool, lapis alignment marker and fresh scion indicate a job in progress. The lamp repeats the blue and brass at a smaller scale. Both objects are original meshwork with generated texture tiles. No downloaded geometry or third-party art in the package.

![Workbench and seated lamp, Cycles on reimported GLBs](review/Context.jpg)

The plank floor and masonry wall are studio geometry, never game content. The lamp is **not** fused to the bench. All measurements are metres. Front is +Z in glTF with Y up; Blender convention is -Y front with Z up. Each asset's root is on the support plane, centred on its footprint. No prefab, live room edit or Unity acceptance.

| ID | Imported X × Y × Z at all LODs | Triangles 0 / 1 / 2 | Atlas primitives | Technical evidence |
| --- | --- | ---: | ---: | --- |
| AGR-04 grafting bench | 1.50 × 0.90 × 0.70 | 2,992 / 988 / 228 | 6 / 6 / 5 | [Readback](review/AGR-04-readback.json) |
| LMP-01 oil lantern | 0.24 × 0.45 × 0.24 | 2,950 / 702 / 248 | 7 / 7 / 5 | [Readback](review/LMP-01-readback.json) |

## AGR-04 • binding station

![Bench beauty and wireframe. Below: front, right, back.](review/AGR-04.jpg)

- Splayed, strapped pine trestles. All four feet on Y=0, all levels. Usable planks at Y=0.823, total height 0.9 including spool. `COL_Box` is a **marker**, size 1.50 × 0.824 × 0.70 at (0, 0.412, 0); CORE must author the actual collider. Reserve a further 0.294 m at front for the drawer and character avoidance.
- `Drawer` moves along +Z by up to 0.294. No triangle hits against frame and worktop at 99 positions per LOD (297 total). Maximum front extent from root 0.643. `SOCKET_Drawer` marks the closed grip; add the same offset when open.
- `Scion` is replaceable, with its origin at the bound end. `SOCKET_Scion` marks foreground inspection. Rule, brass alignment guide and thread are part of the bench, not extra assets. The separate gauge is dropped at distance; interaction should use near geometry.
- [Open-drawer detail and top view](review/BenchStudy.jpg) • [source reopen, feet and motion](review/reopen.json).

## LMP-01 • eight-post wick lantern

![Lamp beauty and wireframe. Below: front, right, back.](review/LMP-01.jpg)

- Set base on `SOCKET_Lamp` = (0.488, 0.823, −0.130) relative to AGR-04. Reimported LOD0 base circle: 53/64 rays at 73 mm radius reach the plank plane; the rest see bevels or seams. No triangle contact with any non-top bench component. The centre seating ray matched the socket on every LOD.
- Reservoir, brass flutes and circle handle frame an independent emission mesh. `Flame` pivot and `SOCKET_Wick` coincide at (0, 0.144, 0), preserved at all LODs. The carry and hang markers are at Y=0.424 and 0.440 respectively. `Wheel` spins around local Z on the two closer meshes. The far silhouette omits wheel and glass. Loose prop: no solid collision geometry. Use a separate pickup trigger if required.
- `MAT-42_Light` emission strength 12. `MAT-09_Glazing`: alpha 0.105, blended. CORE should review URP alpha sorting, bloom, colour space, wheel scaling and emissive extension fallback. Keep the flame renderer and any local point light in the **same** on/off state. These stills use a small additional studio point light; it is not in the GLB. [On vs off from same camera](review/Light.jpg).

## Interaction, room proxy, limits

![Human scale](review/Scale.jpg)

The 1.75 m mannequin is a scale reference only. Assumed shoulder to marker: 0.605 m to scion, 0.679 m to the closed grip while bending, 0.616 m to the lamp's wheel. These are distances, not an IK solve. Approach with drawer closed, then stand back outside the reserved projection before opening. `out/Proof-Bench.blend` is a 96-frame, 24 fps demonstration: turn the wheel, illuminate, pull out, close, extinguish. [All frames reopened and sampled](review/animation.json); no animation is baked into the runtime assets.

![L-02 static route and swept circle](review/Route.svg)

[L-02 proxy plan](L-02.json) • [route, shoulder and seating evidence](review/circulation.json). One possible workbench centre (7.50, 12.32), front toward decreasing plan depth. A 0.30 m radius circle at 2,118 poses kept at least 0.156 m beyond its radius from padded plan segments and the fully reserved drawer footprint, including the route through pantry and sleeping zone back to entry. No other furniture, moving doors, terrain, camera or player motor in this test. The proxy placement isn't a committed room design.

## Source, materials and runtime options

![Near, mid and far](review/LOD.jpg)

The private package contains six packed editable source blends, the motion proof, six individual-material GLBs and six **alternative** atlas GLBs. Pick **one** set. The second export is not additional content.

- `out/*.blend` editable pre-triangulation. `out/*.glb` individual named tiles (MAT-07 pine, MAT-04 brass, etc.), with texture images embedded. UV0 repeats intentionally at nominal 256 pixels/m. This isn't a unique lightmap UV set. Generate UV2 where static baking is required.
- `out/atlas/*.glb` groups opaque slots by node while retaining wheel, sprig, drawer, glazing and emission where present. At LOD0: 29→6 and 16→7 primitives, **not** measured draw calls. Assign one shared surface material across both in engine; avoid retaining the duplicate embedded atlas images. [Atlas regions and UV error](review/atlas.json) • [reimport comparison](review/atlas-import.json) • [colour and ORM](review/Materials.jpg).
- 2048 × 1024 base colour (sRGB) and ORM (linear, R=1, G=roughness, B=metal). For URP Lit, repack R from B and A from 1−G in a metallic/smoothness map. Eight-pixel padding around regions; review distant mip bleed and material aliasing on target hardware. Geometry provides edge breaks. No normal map. All vertex positions compared unchanged after optimized reimport, no collapsed texture triangles, finite unit tangents/normals within 0.00012 error. [Binary checks](review/vectors.json).

### Rebuild in a clean directory

Blender 4.3.2 with Python NumPy/Pillow, Python 3 and ImageMagick. Run the following next to the scripts; avoid overwriting the delivered archive. The candidate ZIP contains SHA256SUMS for its individual files. Rebuilds may differ at the byte level.

```bash
set -eu
mkdir -p out review
python3 maps.py
b() { blender -b --factory-startup -t 2 --python-exit-code 1 -P "$@"; }
b bench.py
b lamp.py
b validate.py -- AGR-04 LMP-01
python3 atlas.py
b atlascheck.py
python3 vectors.py
b proof.py
b reopen.py
b context.py
python3 route.py
b gallery.py -- proof AGR-04 LMP-01
bash boards.sh
python3 pack.py
```

**Decision for CORE:** review the bench footprint and pickup/grip, actual door swing and equipped player clearance, LOD thresholds, materials and illumination in the native scene. No room approval or engine performance is implied by Blender QA.

