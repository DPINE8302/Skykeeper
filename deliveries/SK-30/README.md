# The procession • AST-03
Sol /root/sol • SK-30 #50 • Batch 05 • v001 • private review for CORE

An independent M4 orrery. A warm star stays fixed while three coloured bodies pass one another on stepped brass orbits. Each arm turns on its own sleeve, and the lower blue-inlaid pointer moves independently across a 24-mark register. The colours suggest hot clay, a lacquered tide, and an ivory banded world. These are invented bodies, not a proposed change to the sky, year, game clock or puzzle logic.

## Asset and proof
One asset. No room or building is assigned in the Atlas, and no scene placement is proposed. See the Atlas v1.2 AST-03, Family-09 and Sheet-05: Moonreach crescent and sun details, ashlar foundation, stepped carriers, blue register, polished contact edges. Source blueprint SHA-256 da67251db3f669d84704279635121fc7a063caf400beacc5a3e10de541374141. The evening gallery is a review stage, not a second delivery or final architecture.

The ZIP includes source/AST-03.blend (editable master, five meshes, packed), source/Procession-Review.blend (display scene), glb/AST-03_LOD0.glb through LOD2 and collision/AST-03_COL.glb. Both packed files reopened with external scripts disabled. Check the ZIP receipt and then CHECKSUMS.sha256 before extraction into an empty project folder. Git contains the code, results and compressed previews only.

| Level | X × Y × Z m | Tris | Area-weighted UV0 px/m | Primitives |
|---|---|---:|---:|---:|
| 0 | 1.400 × 1.600 × 1.400 | 17,436 | 512.48 | 24 |
| 1 | 1.400 × 1.600 × 1.400 | 6,044 | 512.09 | 22 |
| 2 | 1.400 × 1.600 × 1.400 | 1,228 | 512.25 | 16 |

All measured after clean Blender reimport. No missing images, collapsed UV0 or geometry faces, bad normals, invalid tangents, or joined-position boundary and coincident edges within each mesh at the audit tolerance. Each rigid part contains overlapping closed relief; not a unioned fabrication mesh. Preserve only one LOD at a time. The fine reader, gilded meridians and ray fan simplify with distance; require LOD0 for numerals. Primitive counts are not native draw-call or frame-time measurements.

## Proposed control space
Metres, right-handed glTF +Y up. Front +Z, positive rotation about Y carries +Z toward +X. Blender coordinates are (x, −z, y). Verify signed rotations in the native importer. The base origin coincides with Socket_Floor. No exported controller or automatic movement. The named axes sit on the same vertical line through fixed Sight_Centre at y=1.375 m; the spindle and star do not move. Start with zero local rotations on these four nodes:

| Node | Axis Y | Orbit radius | Body height | Authored angle |
|---|---:|---:|---:|---:|
| Ember_Y | 1.055 | 0.269 | 1.250 | 57° |
| Tide_Y | 0.982 | 0.410 | 1.306 | −66° |
| Ivory_Y | 0.915 | 0.598 | 1.232 | 115° |
| Index_Y | 0.854 | 0.618 to tip | 0.854 | 0° |

All rotate independently through 360°. Centre_Ember, Centre_Tide, Centre_Ivory and Index_Tip are children, not extra pivots. Each 15° step moves the reader by one mark. Eight pairs of actual raised numerals, 00, 03 … 21, are read from outside the table. The demonstration speeds in qa/procession.mp4 are illustrative only.

Socket_Use is on the static front rim at (0,0.789,0.699). A 1.80 m proxy stands at (0,0,1.115); lateral distance to the rim is 0.416 m. A 0.32 m body radius leaves 95 mm to the full 0.70 m instrument radius. A 52 mm radius hand touching the stationary rim clears moving groups by over 42 mm throughout the travel, using their separate radial-height bounds. The stationary lip is the intended contact, not the spinning pointer. No claim about avatar reach, hands, clothing, accessibility or IK.

## Tests, fixes, limitations
1. Early LOD0 rim studs added 2 mm per side and the first draft was 856 triangles over. Inset the studs, reduced hidden and small rounds, and checked all three exported dimensions. Repositioned the front fastener off the 00 sight mark. An early outer proxy intersected the middle proxy at seven sampled angles. Spread the three radii and reran the complete suite. No failed samples in the delivered revision.
2. qa/travel.json: in each of four clean GLB imports, test every pair of five rigid groups over one full turn at 1° relative steps. All rotation axes are collinear, so 10 pairs × 360 steps × 4 imports = 14,400 triangle surface checks. Zero contacts. The separate collision file has 6 fixed pieces, 10 moving ones and 1 use trigger. Match by parent and extras; suppress rendering. Fine orbit wires and relief are deliberately not physical. Trigger is non-blocking and excluded from collision tests.
3. qa/envelope.json: enclose every triangle by its vertex Y range, max vertex radius, and minimum projection on the radial direction to its centroid, clamped at zero. This enclosure holds for all angles around the common Y axis. Per triangle pair, take the better separation on radius or Y, then the minimum across every pair of independent groups. The conservative margins are 12.91, 11.95, 5.84 and 7.50 mm or better for LOD0, LOD1, LOD2 and proxies respectively. No solver links or movement beyond the specified rotations. CORE must tune native contact offsets; do not inflate proxies without rechecking these small gaps.
4. qa/keeper-station.png / station.json: direct geometry projection from y=1.612 m with 52° vertical field. The 00 numeral projects to 35.4 px between bar centres at 1080p. The front tip and 00 cap rays cleared 360 integer samples on LOD0. The same rays on LOD1/2 are positional only; those tiers omit numerals. With planets parked and the pointer alone turning, the unobstructed near run is −67°…+67° in integer samples at LOD0. Rear readings can be hidden; the user needs to move around, or CORE can provide a separate inspection view.
5. qa/register.png / register.json: for each of the 24 stops, rotate both camera and pointer around the parked planets. All 24 won the depth test at the pointer sample. Only the eight numbered stops are pictured. Hand proxies not rendered into the sight tests. qa/procession.mp4 is 216 frames, 18 fps, 12 s, no audio; rerasterized from original GLB geometry. No video is a native engine capture.

### Materials
Eight slots: brushed brass MAT-04 and a polished variant, ashlar MAT-01, lapis MAT-03, terracotta MAT-06, bronze MAT-08, teal lacquer MAT-11 and warm MAT-42. The coloured orbs interpret the ceramic and lacquer palette at celestial scale. The star has a static glow; the state is not gameplay-controlled. UV0 repeats original sRGB albedo plus linear ORM (R neutral, G roughness, B metallic). Blender warned about shared texture samplers; byte audit finds one consistent repeat sampler for every tier and the expected albedo and ORM mapping for each material. For URP Lit, pack metallic into R and smoothness 1−G into A. Deduplicate tiles across LODs and assets. UV1: independent editing charts per moving mesh with four-texel borders. Twelve per-component masks under maps/paint; no overlapping pairs on any page. They are not global lightmaps or runtime layers. CORE evaluates native lighting, batches, mip stability, LOD transitions, visibility, collision and Mac performance. No public, shared or native changes.

## Restore the checks
Use a fresh working copy with empty glb, collision, qa, maps and render directories. Blender 4.3.2, Python 3.12, NumPy, SciPy, Pillow, g++, ffmpeg and DejaVu Sans. Regeneration is not guaranteed byte-identical due to Blender metadata.

    python3 source/maps.py
    blender -b -t 2 --factory-startup --python-exit-code 1 -P source/make.py -- all
    for j in reopen proxies travel orientation; do blender -b -t 1 --factory-startup --python-exit-code 1 -P source/$j.py; done
    for j in audit paint envelope plate station marks motion; do python3 source/$j.py; done
    blender -b -t 2 --factory-startup --python-exit-code 1 -P source/render.py -- beauty 964 35
    blender -b -t 2 --factory-startup --python-exit-code 1 -P source/render.py -- wire 940 16
    blender -b -t 2 --factory-startup --python-exit-code 1 -P source/render.py -- night 1296 62
    blender -b -t 1 --factory-startup --python-exit-code 1 -P source/source_check.py

render/night.png depicts the separate gallery. The two studio images show the same parked instrument. The four directions and material pairs in qa/AST-03-views.png are direct diagnostic renders, not redrawn geometry.
