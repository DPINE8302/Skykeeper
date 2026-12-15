# Orchard cottage • window & courtyard  |  Theo • SK-08 v001

**Scope:** L-02 on Apple lane, first construction fit pilot only. Three original parts, not three buildings, additional finished rooms or a world edit. The orchard knot repeats the lintel’s lapis and gilt. The fixed fan admits light above the moving shutters, whose straight top edges clear the arch at every tested angle. The measured front-row study follows WAL-03 / WAL-02 / WAL-03 and is staged outside the actual world.

## Review first

In Blender 4.3.2 open `Source/SK-08-Fit.blend`. Play frames 1–120 at 24 fps. Frames 1, 29 and 48 show shut / 71° / fully open. Toggle the QA collider collection to inspect wire boxes. This fit file includes only SK-08 parts and studio helpers, never peer models. Editable individual LOD0 parts are in `Source/<id>.blend` with packed maps. `Models/` contains standalone GLBs with material, transform, UV and proxy metadata. Never instantiate three colliders or three visible LODs on top of each other.

|ID|Triangles LOD0 / 1 / 2|GLB size X × Y × Z, m|Fresh check|
|---|---:|---|---|
|WAL-03|5,232 / 1,680 / 732|3 × 3.6 × .30|Packed source reopened; all three levels imported|
|WIN-01|5,100 / 2,476 / 972|1.5 × 1.8 × .14 closed|Packed source reopened; paired pivots and recess tested|
|FLR-01|4,172 / 2,124 / 556|3 × .18 × 3|Packed source reopened; repeated grid and approach tested|

Per-asset envelope: 12,000 / 5,000 / 1,000 triangles. GLB counts cover rendered geometry. The timeline is an editable reference for runtime animation, **not** an animation baked into the production GLBs.

## Fit in metres

Coordinates are glTF right-handed, +Y up, +Z into L-02, exterior −Z. In Blender: (X,−Z,Y). Confirm target axis mapping against a one-metre witness; do not assume an untested engine conversion. Roots have identity scale. Left-sill WAL-03 occupies X 0…3, Y 0…3.60, Z ±.15. The opening spans X .75…2.25, Y .85…2.65; spring Y 2.05. Place WIN-01 root on the wall’s **SOCKET_Window** (1.50,.85,0). Do not add .12 m to that socket: MAT-09 is *already* at Z −.030…−.026; outer sill Z −.150. See `Evidence/Section.png`, a triangle intersection at X 1.20.

Keep Pivot_L and Pivot_R separate; they carry the shutters and COL_L / COL_R. Hinge centres in wall space: X .786 and 2.214, Y .85, Z −.144. Rotate about local +Y from 0 to +142° / −142° respectively, in glTF convention. Do not turn the fixed arch, jambs, pane or pintles. Reserve at least 0.72 m beyond the exterior plane for the leaf alone (observed maximum ~0.702 m); keep players and dressing clear of that moving region. Include capsule radius and engine tolerances separately. Folded panels stay within this 3 m bay.

FLR-01 origin is its minimum X/Z corner at the upper surface, X and Z 0…3; Y −.180…0. Snap in 3 m multiples, no vertical offset, including on either side of the entry at Z 0. The carved backing is 4 mm below the walk plane; the rosette is not a raised disk. Use one continuous floor BoxCollider with its **top** at 0. Decorative grout is not a player step.

COL_ nodes are named empties with size_xyz and role in extras, duplicated as readable JSON in Tests. Centres are **parent local**. Do not double-apply the empty’s translation. Use compound wall boxes, a separate lower glazing barrier and the dedicated moving timber proxies. The upper fan is visual; no overhead gameplay collision has been assumed. Do not use a solid panel through an opening or add collider geometry for small brass knobs. Preserve shutters’ pose during LOD swaps. All LODs retain the 20-segment arch. A 12-segment distant version exposed up to 36.80 mm of vertical mismatch at the spring during staggered changes; it was replaced. Use shared transitions where possible. Tests/arch.json evaluates every wall-to-frame LOD pairing at 1,499 positions. At the measured section no through-gap exceeds 0.01 mm. The LOD0 stone bevel seats the fixed trim by up to 1.81 mm vertically; moving leaf clearances were tested separately.

## Surface contract

|Tag|Surface|Metal / smoothness|UV period|
|---|---|---|---|
|MAT-01|Ivory ashlar|0 / .31|1.5 m|
|MAT-03|Lapis|0 / .68|.5 m|
|MAT-04|Brushed brass|1 / .66|.4 m|
|MAT-08|Bronze|1 / .44|.5 m|
|MAT-09|Glazing|0 / .89|Untextured; alpha .30 BLEND|
|MAT-11|Teal lacquer|0 / .55|1 m|

Original tileable color and tangent-normal pairs target 512 px/m (brass rounds to 205 pixels). MAT-01 is byte-identical to SK-02; the smaller lapis, brass and bronze maps use the same pigment, scale and response with local variations in grain. Prefer shared material instances after CORE checks equivalence. Read BaseColor in sRGB; normal and vertex COLOR_0 as linear. Multiply base by vertex color for weathering. Roughness = 1 − smoothness. UV0 repeats for trim efficiency; it is not a non-overlapping bake layout. Generate static lightmap UVs in the target pipeline. Test transparent sorting and backfaces against exterior/interior lighting.

## What was exercised

- `Tests/reimport.json`: temporary asymmetric axis witness, packed-source reopen, actual GLB reads, scale, pivots, dimensions, triangle counts and embedded images. No unverified Unity results.
- 143 pose pairs per level, 1° increments: zero mesh-BVH intersections with stone, fixed muntins, glass or the opposite moving leaf. Intended knuckle contacts are excluded. A separate 569-pose-per-level box test exposed an overly thick 44 mm moving proxy near the jamb at 133.5°. The proxy now matches the 31 mm frame and its 1.5 mm offset. Recheck: 0 SAT contacts, smallest sampled separating-axis gap 3.436 mm. A contact skin larger than that margin needs engine review. The visual streams stayed unchanged after this non-visible correction. `Tests/proxies.json`, `Tests/streams.json`, `Tests/mechanism.json`.
- Repeated 2 × 2 specimen, 9,584 seam rays at each level: no missing support and a maximum visible grout depth of .004 m. Collision gap and step both 0. The earlier dark coplanar streak at the sill was removed by lowering its internal bed. Simplified distant fan and knuckle detailing keep the matching arch under budget.
- `Tests/approach.json`: real SK-02 v001 wall and open door, real SK-08 side bays, one shutter pair open and one shut. For each level, 0.70 × 1.83 × 0.70 m prism moved both directions in 0.025 m increments from Z −2.5 to +2.5 at X 4.25 / 4.50 / 4.75. 1,206 positions, zero obstacle-triangle hits and 2,412 support probes with no misses. Samples, not continuous physics.
- `Evidence/`: front, side, rear, perspective and imported wires per ID, floor top, shutter poses, material views, cut section, scale mannequin and contextual render. Read-only references: WAL-02 / DOR-01 from SK-02, AGR-02 from Pippa, TRE-02 and FLR2-01 / FLR2-02 from Fern. They appear only in studio images and checks; no reference mesh bundled. The view is a local interface study, not L-02 placement, a room count, or an engine screenshot. Atlas Family-01, Family-02, Family-03 and Sheet-08 informed this original work.

**CORE gate:** test Y-up/handedness and scale, common 3 m snap, controller/camera passage, move/obstruct shutters, verify transparent shading and static baking, LOD pairing under rotation, unload/reload and target performance in native Unity URP before any construction scaling. Director approval, OneDrive verification and native acceptance are external to this immutable archive.

## Reproduce only in a copy

Python 3.12 with Pillow, NumPy and SciPy; DejaVu Sans; Blender 4.3.2 plus bundled glTF exporter. The last three commands require the named separate archives. Compare supplied checksums to the supplied files, not rebuilt binary containers.

```sh
python3 Source/maps.py
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/build.py
python3 Source/verify.py Models/*.glb
python3 Source/section.py
python3 Source/streams.py
python3 Source/proxies.py
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/reimport.py
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/render.py -- WAL-03 WIN-01 FLR-01
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/context.py -- fit floor
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/arch.py
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/approach.py -- SK02_MODELS
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/context.py -- scale SK02_MODELS
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/context.py -- context SK02_MODELS SK05_MODELS AGR-02_LOD0.glb
```
