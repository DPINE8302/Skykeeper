# First measure • AST-07 and AST-09
Sol /root/sol • SK-42 #75 • Batch 07 • v001 • private review for CORE

A first shaft of daylight passes through a slim architectural opening. Two freely turning circles frame the centre; their moving gaps leave a broken line on the floor. Beside it an independent leaf-spoked register has a coarse sector ring and a smaller decimal scale. The wheel is not a second window, and neither device drives the other.

Atlas v1.2 • M4 • Family-09 • Sheet-05 • 05-Moonreach-Player. Blueprint SHA-256 da67251db3f669d84704279635121fc7a063caf400beacc5a3e10de541374141. Neither item has an assigned room or site socket. The passage is a temporary test fixture only. There is no roof, daylight clock, interaction logic, solved puzzle, live location, native Unity test or acceptance in this delivery.

## Review and restore

Verify the private receipt and CHECKSUMS.sha256. Open source/AST-07.blend or source/AST-09.blend for editable meshes, source/Daybreak-Review.blend for the separate stage. Three clean opens with automatic scripts disabled, 12/12/24 packed bitmaps, no missing images. In glb/ each item has three standalone visual GLBs. Display one tier at a time. In collision/ use the separate COL files only as hidden guides. No light or camera in the deliverable device meshes.

| ID | Parked bounds X × Y × Z m | Triangles LOD0 / 1 / 2 | Area-weighted UV0 px/m |
|---|---|---|---|
| AST-07 | 0.300 × 3.000 × 0.250 | 13,576 / 4,592 / 928 | 512.35 / 512.50 / 512.19 |
| AST-09 | 0.600 × 0.600 × 0.150 | 13,428 / 5,344 / 1,428 | 512.34 / 512.45 / 512.73 |

Measured at all six clean reimports. qa/reimport.json has full marker positions. Static and moving pieces have closed details which can overlap within the same rigid body; this is not a fabrication mesh. Fixed coincident trim edges on the first wheel and displaced spoke tips. The final audits found zero boundary or coincident edges at 1 µm rounded positions within each mesh, no collapsed or invalid faces, invalid tangents, missing textures or inward-facing vertex normals against the winding. Keep LOD0 for close reading. Reduced tiers omit punctuation, tiny hardware and the embossed numerals.

Studio images and wireframes are in render/. Orthos and palettes in qa/AST-NN-views.png are direct mesh projections. The quiet gallery in render/night.png uses actual imported geometry, a directional light, a bright distant backdrop and practical lights; the shaft is not a stripe drawn on the floor. qa/first-measure.mp4 is 216 frames at 18 fps, 12 s, silent. Projected directly from the GLBs with an illustrative speed profile. It shows only the middle of the long opening on the left. Not an engine capture.

## Axis contract proposed to CORE

Right-handed glTF in metres: +Y up, +Z toward the observer. Map (x,y,z) to (x,−z,y) in Blender. Both roots at the sight centre. Every moving part turns independently about Z, full 360°, through Sight_Centre (0,0,0); clockwise when viewed from +Z means negative right-hand Z. Zero is the shipped pose. Verify imported sign and hierarchy before assigning native behaviour. No shared controller is implied.

### AST-07 • Meridian slit
* Socket_Back (0,0,−0.125), Socket_Sill (0,−1.5,0), Socket_Use (0.131,−0.176,0.072). Halo_Z at Z 0.085, Witness_Z at Z 0.110. Keep Halo_Index and Witness_Index parented on their own rings. The 28 mm throat narrows with lateral viewing angle. It is not an impenetrable framed pane.
* qa/sunlight.png and projection.json show parallel projection of every LOD0 triangle onto the median XY screen; 136 × 2600 cells, 0.5 × 1 mm each. Clear cells / projected area at rest: 118,448 / 0.059224 m². In the stage pose (clockwise 34°, −28°) with local direction (0,−1.38,1), 99,448 / 0.049724 m². Adding 0.38 lateral slope reduces maximum measured width from 28 to 19 mm. These are discrete aperture estimates without penumbra.
* qa/walk.json tests the actual illuminated review assembly, not just the screen. First hit of 7,800 rays over three vertical traces (x offset −11, 0, +11 mm): 1,765 / 1,767 / 1,748 hit the floor within ±3 mm. The lit intervals are broken by the rings and relief; extrema Z 0.4431–1.8764 m, not a solid stripe. The central observer ray stays open for 4 m from the eye looking through the centre. Keep the host wall cutout clear; a full-width backing would block the effect. No target, real astronomical alignment or final lighting assignment is specified.

### AST-09 • Index wheel
* Socket_Back at Z −0.075, Socket_Use (0,−0.283,0.033). Fixed Datum (0,0.237,0.042) points down to the larger register. Sector_Z at Z −0.005 carries Sector_Zero and Fine_Datum; Fine_Z at Z 0.050 carries Fine_Zero. The small white point moves with the sector, not the casting.
* In clockwise degrees as seen from the front, read sector i, decimal j by setting Sector_Z = −22.5 i and Fine_Z = −22.5 i − 36 j. i is 0–15 and j is 0–9. Both are measured from zero, not incremental linked commands. Use counterclockwise values as positive if driving right-hand glTF rotations directly. The supported positions are proposals, not assigned game states.
* At local eye (0,0,0.720), 1,664/1,664 rays to actual raised-stroke centres have the intended surface as first hit across all 160 combinations, including 880 main and 784 fine samples. At a 1080 px high view and 55° vertical field, nominal cap spacing projects to 36.86 and 31.68 px. Great for inspection but not a reading or accessibility guarantee. The inner digits may be sideways or inverted on the moving sector. For an upright close-up, counter-rotate the view relative to the outer sector. See qa/register.png. The spindle opening in the isolated asset is clear; the gallery support panel intentionally terminates that line at world Z −0.0435.

## Fit and clearance

* In the display both axes are Y 1.612 m. AST-07 at X −0.539, Z 0 gives a 0.112 m sill and a static touch at 1.436 m. AST-09 at X 0.499, Z 0.031 has a 1.329 m touch. At each approach Z +0.620 relative to its root, horizontal reach to its marker is 0.56344 and 0.587 m. Read the wheel from Z +0.720 relative. These are proposed marker positions, not a reach or IK certification.
* qa/station.png, station.json and walk.json: 4.598 m in/inspect/step-back/cross/inspect/out. An upright 0.320 m radius body and axis-aligned segments versus projected evaluated triangle boxes over 0.003–1.800 m height left 94.5 mm minimum to the display plinth. This deliberately includes the plinth in addition to the instruments. No seated access, crowds, actual room, navigation or player implementation.
* qa/travel.json: 360 integer relative rotations × 3 rigid group pairs × 8 imports = 8,640 samples without contact. All pivotal axes collinear in each asset. 100,800 sample lines unblocked in both centre bores and along two clear runs of the slit. All three visual tiers and both proxy assemblies tested. No trigger included in these tests.
* qa/envelope.json adds an all-angle support check. Each triangle is enclosed by its Z range (stored as y_lo/y_hi after the axial remap), maximum radius, and a lower bound on radius from support in the direction of the closest point on projected edges. Take the stronger radial or axial gap per cross-group pair, then the minimum. An earlier centroid direction did not give a positive bound on the inner proxy despite clear sampled poses. Improved the proxy ring and support calculation and moved the halo forward. Conservative final LOD0 / 1 / 2 / proxy bounds: slit ≥11.50 / 11.50 / 11.50 / 9.31 mm; wheel ≥10.90 / 10.67 / 10.26 / 11.20 mm.
* AST-07 proxy: 6 fixed boxes and 20 moving. AST-09: 33 fixed and 48 moving. Each has one excluded use trigger. The segmented proposal avoids filling the central holes. Match by sourceSocket and proxy extras, suppress rendering and verify native tolerances and cost. Collision is simplified, not a duplicate of every engraving. CORE may consolidate shapes if all clearances are rerun.

## Materials

MAT-04 brushed and burnished brass, MAT-03 lapis, MAT-08 bronze, MAT-01 ashlar, MAT-27 opal. The opal has a static glint only. Each visual file embeds original repeat albedo in sRGB and linear ORM (neutral R, roughness G, metallic B). Deduplicate across tiers and compatible groups. URP Lit proposal: metallic in R, 1−roughness in A. Mobile pieces additionally carry independent UV1 editing pages with four-pixel gutters and material ID masks. Twelve pages, zero overlap pairs. Not global lightmap UVs. CORE evaluates real lighting, input, occlusion, alignment, signed scales, materials, collider count, LOD, performance, and final siting.

## Rebuild the studies

Use a working copy with the source scripts and fresh outputs. Blender 4.3.2, Python 3.12, NumPy, SciPy, Pillow, g++, ffmpeg and DejaVu Sans. Binary metadata can differ. Relative glTF coordinates and checks, not a bit-identical rebuild, are the target.

    mkdir -p glb collision maps qa render
    python3 source/maps.py
    blender -b -t 2 --factory-startup --python-exit-code 1 -P source/make.py -- all
    for j in reopen proxies travel orientation; do blender -b -t 1 --factory-startup --python-exit-code 1 -P source/$j.py; done
    for j in audit paint envelope plate motion projection; do python3 source/$j.py; done
    for j in '07beauty 700 34' '09beauty 1000 38' '07wire 666 18' '09wire 972 20' 'night 1332 52'; do blender -b -t 2 --factory-startup --python-exit-code 1 -P source/render.py -- $j; done
    for j in source_check walk; do blender -b -t 1 --factory-startup --python-exit-code 1 -P source/$j.py; done
    python3 source/station.py
