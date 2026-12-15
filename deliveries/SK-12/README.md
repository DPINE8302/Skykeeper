# The Night Interval · Moonreach / M4 · SK-12-v001

Sol • AST-01 only • Batch 02 • private candidate for CORE. Start with **render/night.png**, **qa/motion.mp4**, **qa/scale.png** and **qa/views.png**. These are a Cycles lighting study, an isolated joint study, an approach diagram and an orthographic LOD comparison. No Unity or CORE acceptance claim.

The armillary uses a high meridian with two stud bearings, a heavy gilt equator with a lapis edge, a finer index ring and a revolving star at the centre. The dial stands at the edge of a compass apron so that a visitor can reach it without passing under the rings. The primary silhouettes remain separate at distance. Reference: Atlas AST-01, M-02, Family-09, Sheet-05, Moonreach overview and player view. Newly modelled geometry, custom silhouettes, surface maps and review stage. No downloaded art, third-party models or generated substitute imagery.

## Which file to use

- **source/AST-01.blend**: editable metric master with independent ring transforms, six visible mesh nodes and twelve packed maps. **glb/AST-01_LOD{0,1,2}.glb**: use one visible level at a time and synchronize local poses. Every imported level measured exactly **6 × 6 × 6 m**. LOD0 17,764 / LOD1 6,740 / LOD2 1,744 triangles, within 18,000 / 7,000 / 2,000. Named empties and mesh groups are not extra catalogue items.
- **source/Moonreach-Review.blend**: standalone lighting set only. Layers of ridge geometry, lakeside terrace, window lights, distant water and night sky are illustrative and not deliverable site modules. The stage was authored from the same geometry before adding non-rendered paint UVs. The expanded triangle/material-tag/position/normal/UV0 signature for all first and final GLBs was identical. See qa/atlas.json. The review stage is not a collider, world-placement test or authoring master. The early beauty render records WIP before a 2.5 mm floor-inlay correction.
- **collision/AST-01_COL.glb**: proposals in a different file, not art. Disable renderers, replace the boxes or cylinders with native primitives where possible and attach moving shapes to matching visual pivots. There are 29 fixed and 64 motion shapes, one nonblocking USE_Control, 1,376 proxy triangles. Bent rings are separate convex sectors; never convexify a whole annulus into one disc. The block volumes simplify moving pin tips, engravings, star and dial. Overlap inside a rigid assembly is intentional. Exclude self-collision, review sensor layers, profile the compound cost and disable moving detail where the platform is not interactive. No moving concave mesh or physics configuration is supplied.

## Installation proposal

Read Cartesian coordinates here as glTF right-handed metres, **Y up, +Z front**. Neutral root is the centre of the pavement underside. A +Z-forward Unity import may mirror X and reverse winding/tangent sign. Do not duplicate the importer's handedness conversion. Reuse local transforms, not raw Euler numbers after axis conversion. The independent asymmetric Blender → glTF → Blender test is recorded in qa/axis.json.

| Node | Location | Operation |
|---|---|---|
| Frame / Sight_Centre | (0, 3.40, 0) | Fixed meridian / geometric centre |
| Equator_X | under Frame, zero offset | X, +63° at rest |
| Ecliptic_Y | under Equator_X, zero offset | Y, +56° at rest |
| Alidade_X | under Ecliptic_Y, zero offset | X, −41° at rest |
| Sight_Front, Sight_Back | local (0, 0, ±0.50) under Alidade_X | Survey line passes through centre. Not a mandated puzzle target. |
| Control_Y | (0, 1.164, 2.17) | Separate rotating horizontal dial. No encoded solution. |
| Socket_Use | (0, 1.10, 2.38) | Provisional hand/focus target, approached from +Z |
| USE_Control | (0, 1.10, 2.78), 0.95 × 1.20 × 0.82 m | Nonblocking trigger; independent of the dial's rotation |

M-02 and the published 5.40 m shell cannot enclose the full 6 m height. The 6 m room depth also leaves no approach. **Do not rescale.** Place on an open terrace by the observatory, pending CORE approval. Recess the 33 mm apron in a dedicated circular floor cutout; do not cover the dial pattern with a second floor. The review stage leaves it proud so the rim is readable. Use one level walk collider, not the individual inlay faces. Reserve unobstructed sky and a minimum 7.54 m diameter promenade for the proposed 1.80 m visitor at radius 0.32 m. Additional clearance for cameras, balustrades and service traffic is required. The proposed operation stop is (0, foot level, 2.80): horizontal reach 0.42 m.

## Surface recipes

Brushed, polished and pale brass share MAT-04. Contact edges catch light against oxidized MAT-08 fittings. MAT-03 lapis and MAT-01 ashlar anchor the reading line. UV0 is a repeating metric map, not a lightmap. Area-weighted density is 512.25 / 512.35 / 512.77 texels/m on the three exported levels. BaseColor is sRGB; ORM is linear, R=1 (no baked AO), G=roughness, B=metallic. For URP Lit, remap metallic to R and 1−G to smoothness A. Consolidate identical maps by hash. Do not use visual shine as an interaction signal.

The dial and each turning ring have unique **UV1** per moving group and level with a four-pixel chart margin. The 12 indexed PNGs under maps/paint/ are optional authoring-page material masks, not twelve more runtime textures. Node extras identify page and size. index.json maps palette indices to material names. UV1 is intentionally not shared between LODs and preserves separate faces for edits. Triangles were checked for positive-area UV overlap by separating axes. The page packing prioritizes readability and editability over occupancy; trim this authoring channel and weld equivalent vertices in the runtime build if it is not used. Do not use autogenerated lightmaps to overwrite desired paint data; fixed meshes have UV0 only. CORE owns probes, distance thresholds, batching and any static GI.

## What was measured

- qa/reimport.json and qa/audit.json: three factory-clean Blender imports plus independent GLB byte inspection. Packed images present; no external URIs, degenerate triangle/UV0 faces, invalid lengths of normals/tangents, reversed normals, boundary or >2-use edges within each mesh under 1 μm positional welding. This is an assembled device, not one boolean-unioned body.
- qa/arcs.json: each adjacent pair rotated separately at every integer degree, all levels. **3,240 sampled relative poses** with no triangle intersections. Rotating their common ancestor does not change that pair's result. qa/travel.json: 73 synchronized poses per level at five-degree steps, 14 pair tests per pose, zero reported crossings. The stress path uses angles (63+a, 56−5a, −41+7a) and dial a; those angles are test inputs, not game logic.
- qa/support.json: a separate geometric bound for each adjacent ring pair checks the entire relative revolution under ideal rigid rotation. For each parent triangle choose a unit separating direction, project its nearest vertex and compare to the maximum over all rotated child vertices (axial projection + radial support). A positive gap separates the whole triangle from the swept child. No unresolved triangles; smallest lower bounds by LOD are 8.34 / 6.76 / 2.00 mm. This depends on the exact pivot chain and unit scale. It is not a native physics test.
- qa/proxies.json: after reimport, minimum conservative radial separation bounds between neighbouring concentric proxy layers are 32.3, 66.8 and 20.2 mm, rounded down. This does not assert a homogeneous gap at the visible bearings.
- qa/scale.png and qa/travel.json: 72 promenade + 14 approach positions × 4 heights × 7 phases per level. Sampled minimum horizontal-obstacle margin 43 mm, sampled vertical margin 2 mm above inlay. qa/envelope.json additionally bounds arbitrary centred rotations using vertex spheres, fixed-mesh radial extrema and the Y dial's cylinder. Excluding the nonblocking sensor, that leaves about 41 mm at the stop and ≥195 mm around the promenade including the proxy set. This bound assumes fixed pivots and the documented route. No exhaustive continuous contact claim for every joint combination.
- qa/source-check.json: both editable files opened in a second process with scripts disabled and all textures packed. qa/motion.mp4 shows independent turns about the actual axes in a diagnostic rasterizer, not motion capture, game code or a native Unity session.

CORE still needs to approve siting and movement limits, fit the real player and camera, map interactions to the puzzle, profile collider cost, verify URP response and review LOD handovers under the lake lighting. No shared gameplay code, solved state or S2 coupling.

## Reproduce in a fresh copy

Blender 4.3.2, Python 3.12, NumPy, SciPy and Pillow. The diagnostic plate and motion study need a C++ compiler, DejaVu Sans and ffmpeg with H.264 support. Inspect scripts before running; use an empty destination with the source directory copied in. Mesh data is procedural, but file timestamps and sampling noise can vary. Never use a rebuild's hash as proof of transfer.

    mkdir -p glb maps qa render collision
    python3 source/maps.py
    for script in make reopen orientation proxies sweep arcs envelope; do
        blender -b --factory-startup --python-exit-code 1 -P source/$script.py
    done
    for script in audit paint support plate scale motion; do
        python3 source/$script.py
    done
    blender -b --factory-startup --python-exit-code 1 -P source/render.py -- night 1440 128
    blender -b --factory-startup --python-exit-code 1 -P source/source_check.py

For studio views replace “night 1440 128” with front, rear, side or wire, followed by width in pixels and sample count. CHECKSUMS.sha256 lists every original member except itself. Verify inside the extracted directory with sha256sum -c CHECKSUMS.sha256.
