# Meridian House • Star disc / Sighting alidade
Sol /root/sol • SK-36 #60 • Batch 06 • v001 • two original M4 instruments, for CORE review only

On the wall a keeper tracks a tiny skiff across an invented sky. On the felt table a smaller brass bridge frames a star. The instruments speak the same visual language but each mechanism works independently. No world placement, puzzle solution, control script or clock assignment is implied.

## Inventory and measured geometry

* Atlas v1.2, Family-09, Sheet-05 and Moonreach player direction. Study data in source/study.json from blueprint SHA-256 da67251db3f669d84704279635121fc7a063caf400beacc5a3e10de541374141. M-09 is a consumer study only for AST-06, not AST-04.
* Source: AST-04.blend and AST-06.blend under source/, each with three editable mesh nodes plus pivots and markers. Scripts build all detail tiers. Meridian-Review.blend is the separate gallery stage shown in render/night.png, not an extra asset or M-09 reconstruction. All three packed files reopened with scripts off, 12, 12 and 22 packed images, no missing files.
* One of glb/AST-NN_LOD0.glb through LOD2 per item at a time. Use collision/AST-NN_COL.glb as a separate hidden guide. Read qa/reimport.json for all nodes and bounds. Verify the private manifest and CHECKSUMS.sha256 before modifying a copy.

| ID | X × Y × Z metres | Triangles, near → far | Area-weighted UV0 px/m |
|---|---|---|---|
| AST-04 | 1.500 × 1.500 × 0.200 | 13,952 / 4,636 / 1,088 | 511.66 / 511.87 / 512.31 |
| AST-06 | 0.600 × 0.300 × 0.600 | 12,748 / 3,344 / 1,020 | 511.92 / 511.34 / 512.34 |

Measured after clean Blender import for every visual tier. Byte and geometry audits found no external textures, degenerate faces, collapsed primary UVs or invalid tangents or normals. Fine appliqué consists of closed overlapping details, not a watertight fabrication union. Keep level 0 for close inspection. The two lower tiers simplify marks, curves and hardware and omit raised numerals. Direct renderings from all six exported meshes appear in qa/AST-NN-views.png; Cycles studio and wire images are in render/. The 12-second silent movement proof qa/meridian.mp4 is a software projection of the meshes (216 frames at 18 fps). Poses and lighting are illustrative, not native engine footage.

## Controls proposed for CORE

Use metres, right-handed glTF, +Y up and +Z toward the keeper. Map (x,y,z) to (x,−z,y) in Blender; verify signs after native import. All turns are independent through 360°, rest at zero. Keep markers parented. No shared controller is supplied.

* AST-04: centre root. Socket_Wall at (0,0,−0.100). Sky_Z at origin carries six original constellations and Skiff. Cursor_Z at (0,0,0.079) carries Reader_Tip with a 0.627 radius. Rotate either about Z through Sight_Centre at (0,0,0.017). Clockwise as viewed from +Z is negative; twelve is at +Y and each hour is 30°. Fixed lower Socket_Use at (0,−0.694,0.047).
* AST-06: Socket_Table at origin. Scale_Y at (0,0.103,0) and Bridge_Y at (0,0.146,0) pivot about Y through Sight_Centre at (0,0.257,0). Positive Y turn takes +Z toward +X. Index_Tip reaches +0.268 Z; Sight_Near and Sight_Far at Z ±0.164 share height 0.257. Register_24 sits on the rotating blue annulus at radius 0.203. Turn Scale_Y by −15° per mark to read under the parked bridge; see qa/register.png. Socket_Use (0,0.087,0.300) is fixed.

## Bench checks and revisions

1. The first alidade rim and proxy had no conservative all-angle bound despite clear sample poses. Widened the cavity, refined the coarse ring and thinned the hulls. On the disc the dial numerals now stay upright. Both assets retain the contracted parked dimensions. Allow at least 0.754 m wall-plane radius for AST-04 and 0.303 m tabletop radius for AST-06, including proxies and corner details, before adding native tolerances.
2. qa/travel.json: 3 group pairs per import × 360 relative angles × 8 fresh imports (including proxies) = 8,640 triangle-surface tests without contact. Each independent group shares its instrument axis. For the alidade, nine sample chords through both windows at each integer angle, with the scale parked, gave 12,960 clear tests. The midpoint of both sight markers stayed on the fixed centre. This tests visibility, not optical behaviour.
3. qa/envelope.json: enclose every triangle by its axial vertex range, outer radius and minimum radial projection toward its centroid, clamped at zero. For each cross-group triangle pair use the better of axial or radial separation, then the minimum over all pairs. Rotation about the common line preserves these enclosures. Conservative clearance at LOD0 / 1 / 2 / proxy: disc ≥11.72 / 9.73 / 12.00 / 5.78 mm; alidade ≥6.38 / 7.80 / 10.08 / 7.72 mm. For AST-04 the axial entries named y_lo/y_hi represent Z. Disc proxy: 17 fixed, 3 moving; alidade 13 fixed, 21 moving. Each has one nonblocking trigger excluded from travel. Parent by sourceSocket, disable rendering and confirm engine contact offsets and convex setup. Not every relief element is physical.
4. qa/keeper-station.png and station.json: AST-04 centre proposal y=1.606; low touch y=0.912. For body radius 0.320 at z=0.565, the visible front clears by 0.145 and the fixed touch is 0.518 m away horizontally. For full viewing step back to z=2.100. With the cursor at each mark, 62/62 sampled numeral-stroke centres were visible, sky parked. Allow at least 42° vertical field centred on the dial. No assigned room.
5. AST-06 study: M-09 Instrument case shop, Receiving → Repair → Felt table. qa/M-09-plan.png uses actual local wall lines and furniture bounding boxes, not final props. X right, Z inward. Table centre (3,12.660), alidade (3,12.720), standing station (3,13.495). Nearest tabletop edge has 0.087 m spare, touch at +Z is 0.475 m away horizontally. The 29.995 m floor route with a 0.320 m radius and the stool stowed leaves 0.330 m to walls and 0.065 m to furniture. No door swing, overhead test, external target, navmesh or crowd; a wall ends the view.
6. The 0.800 m table alone puts the sight at 1.057. A removable 0.555 m lift places the instrument root at 1.355 m for standing eye 1.612. **Seated alternative: remove 0.392 m of the lift, leaving 0.163 m; root 0.963 m, sight 1.220 m = 0.460 m FUR-07 seat + assumed 0.760 m eye offset.** At the same station the stool box would clear the table box by 0.160 m. Not a seated path or an IK test. Both fits are proposals, not approved fixtures.
7. All 56 alidade stroke centres clear at the axial viewing position, but numerals foreshorten. A separate elevated close-up at (0,0.680,0.348) relative to the root also clears 56/56 with the scale presenting each numbered mark. An unobstructed point is not proof of in-engine legibility. CORE owns actual posture, support, hand and knee space, camera, sight use, collision, siting, accessibility and interaction.

## Palette and restore

Brushed and burnished MAT-04 brass, lapis MAT-03, ashlar MAT-01, bronze MAT-08, opal MAT-27. Opal is static, not state-driven. Repeat UV0 uses original sRGB albedo and linear ORM (neutral R, roughness G, metallic B); for URP Lit pack metallic in R and 1−roughness in A. Reuse shared tiles. UV1 on mobile groups is for local painting only: 12 independent masks with four-pixel gutters and no overlapping chart pairs. Not a global lightmap. Verify native import, materials, LOD, lighting, performance and signed axes in CORE.

Rebuild in an empty copy with source scripts + study.json and fresh output folders. Blender 4.3.2; Python 3.12, NumPy, SciPy, Pillow, g++, DejaVu Sans and ffmpeg. Blender metadata may differ byte-to-byte.

    mkdir -p glb collision qa maps render
    python3 source/maps.py
    blender -b -t 2 --factory-startup --python-exit-code 1 -P source/make.py -- all
    for j in reopen proxies travel orientation; do blender -b -t 1 --factory-startup --python-exit-code 1 -P source/$j.py; done
    for j in audit paint envelope plate fit station motion; do python3 source/$j.py; done
    for j in 04beauty 04wire 06beauty 06wire; do blender -b -t 1 --factory-startup --python-exit-code 1 -P source/render.py -- $j 960 32; done
    blender -b -t 2 --factory-startup --python-exit-code 1 -P source/render.py -- night 1392 64
    blender -b -t 1 --factory-startup --python-exit-code 1 -P source/source_check.py

No Unity, Mac, deployed gameplay or shared-site changes. Native validation and approval remain open.
