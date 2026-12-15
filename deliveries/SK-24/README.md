# Morning transit / AST-02
SK-24 • Batch 04 • v001 • Sol /root/sol • private candidate for CORE • order #41

A civic telescope for Moonreach. Deep blue panels sit between gilt rims. A thin constellation crosses the barrel and splits into eight points on the drum below. The open crescents keep the sky visible behind it. Family-09, Sheet-05 and Moonreach player studies guide the silhouette. The Crown dawn reprise is a separate review stage, not a second model, world placement or approved view.

## Inspect and restore
In the private ZIP, open source/AST-02.blend (editable packed master) and source/Transit-Review.blend (dawn stage with the shipped LOD0 at +17°, display only). For runtime evaluation, use glb/AST-02_LOD0.glb, LOD1 and LOD2 independently, plus collision/AST-02_COL.glb. Never import the whole review stage as an asset. The ZIP has CHECKSUMS.sha256 for member verification. Private Git contains recipes, QA data and small previews, not binaries.

| Level | Parked X × Y × Z, metres | Triangles | UV0 area-weighted px/m |
|---|---|---:|---:|
| 0 | 1.800 × 2.200 × 3.000 | 16,756 | 512.58 |
| 1 | 1.800 × 2.200 × 3.000 | 5,424 | 512.50 |
| 2 | 1.800 × 2.200 × 3.000 | 1,260 | 512.96 |

All three fresh Blender 4.3.2 imports match. Measured zero missing UV0, collapsed UV0/geometry faces or bad normals. Byte audits check winding against shading, tangents, external references and joined-position boundary edges within each mesh. Decorative relief comprises closed contacting or overlapping solids within a rigid group, not a unioned manifold for fabrication. No negative scaling. First cowl design stood 4 mm high; phase-shifted ribs and revised profile restore the true envelope. Review LOD transitions at distance: LOD2 simplifies the sky glass into the blue barrel and removes fine calibration inlays.

Six surface slots at LOD0. MAT-04 brass with a paler burnished contact variant, MAT-08 bronze, MAT-01 ashlar, MAT-03 lapis and MAT-27 dark reflective painted sky-glass override. Original sRGB albedo and linear ORM (R neutral, G roughness, B metallic). For URP Lit supply metallic in R and inverse roughness in A. CORE must evaluate gloss, batches, sharing, mips, normal maps if needed, and editor/native budget. No shader or simulated optics supplied. Metric UV0 tiles repeat. Separate UV1 per moving mesh has its own four-pixel chart border and indexed material/paint mask under maps/paint. Nine pages total, no intersecting triangle pairs measured within any page. Pages are editing aids, not runtime or global lightmap textures. Deduplicate repeated maps across tiers; CORE assigns static lighting UVs separately.

## Mechanical contract for the fictional scene
Proposals only. glTF RH, metres, Y up, objective along +Z in park. Blender local (x,−z,y) maps from these vectors. The root at (0,0,0) is floor centre. Verify importer handedness in Unity via orientation and object names; do not assume a signed-angle conversion.

* Azimuth_Y pivots at root. Its children include Altitude_X and Vernier_X. Candidate 0…360° pan, no gameplay link.
* Altitude_X at (0,1.860,0) shares the exact Sight_Centre. Positive sky elevation = negative glTF local X rotation. Proposed range −8°…+36°. Sight_Front and Sight_Ocular lie ±1.500 on the local Z axis; largest measured midpoint residual across sampled poses ~1.2e−7 m. Socket_Eye 1.565 m behind centre is a virtual marker, not physical eye placement. The real mesh is opaque.
* Vernier_X at (+0.638,1.307,−0.072) turns independently. Socket_Use (+0.773,1.307,−0.072) denotes the hand-circle centre, not the moving grip. Grip centre travels on a 0.169 m radius starting at y=1.138. No imposed linkage ratio. At park the illustrated 1.80 m reference body stands at X +1.280, Z −0.072, lateral reach 0.507 m.
* Keep yaw locked at 0° during the final approach and occupancy. There is only 0.060 m to the plinth with a 0.32 m survey body radius. Free pan intersects the station reserve; release only after body centre clears 1.859 m from the floor origin, plus engine margin. This is a setup requirement, not deployed logic.

Collision is an independent, non-rendering proposal: 2 fixed hulls, 29 rigid motion hulls and 1 use trigger, 1,072 triangles in total. Match parent names exactly, preserve the wheel and tube transforms. Do not turn the trigger into solid geometry. Primitive envelopes intentionally simplify the arcs, fasteners and surface details. Review child collider count, physics margin, and continuous motion in Unity. Proxy and visual child groups are alternate representations; do not collide them with each other.

## Clearance evidence
qa/travel.json and qa/proxies.json: reloaded triangle trees, 89 half-degree sky poses × 5 cross-group checks plus 360 azimuth and 360 independent dial samples on each of four imports, 4,660 pair checks, zero overlapping surfaces. The nearest-vertex fields are samples only; they are not minimum distance proofs.

qa/envelope.json separately bounds the entire continuous travel. Each vertex's rotated height and depth are extrema of sine/cosine combinations over the permitted interval. The largest planar radius then covers all yaw values. A triangle lies within the convex volume enclosing its vertices. Across three tiers and proxy reserve **radius 1.539 m and top 3.017 m** including rounding. For each cradle triangle, either its X interval misses the barrel, or its top lies below a conservative lower supporting line for the rotating barrel. For local Z ≥1.18 m the hood clears the entire fork by over 89 mm projected on the forward axis. The tightest continuous cradle/barrel axis margin is approximately 14 mm. Other group separations use vertical and lateral supporting planes. The tightest visual wheel-to-cradle X bound is only 1 mm; the proxy bound is 14 mm. Do not automatically inflate proxies or extend the range.

qa/rooms.json and qa/room-reserve.png: isolated flat plans from the Atlas; +X right and +Z inward, door at (doorX,0). Proposed origins M-08 (7.5,4.5), K-15 (3,10.5). Wall half-thickness 0.10 m, clear doors 1.5 × 2.4 m. M-08 meridian room 15 × 9 m and K-15 horizon room 6 × 18 m leave swept clearances 2.861 and 1.361 m to walls. Standing and entry-to-records route checked against exact axis-aligned wall segments; the free portions stay at least 0.791 / 0.342 m off the moving reserve after the player radius. 0.583 m remains below the 3.60 m wall datum, not a roof guarantee. No walkable building claimed. Omitted: moving doors, glazing and apertures, clerestory, furnishings, costume, character reach and terrain. CORE verifies actual celestial sightlines, room fit, physics, URP, placement, LOD transitions, interaction and Mac performance.

## Evidence and reproducibility
render/night.png is a Cycles dawn-stage render, not a site screenshot. render/beauty-tilt.png and wire.png are the early +22° and parked studio views. qa/AST-02-views.png shows each level from four directions and the tiles. qa/standing.png gives a true common scale. qa/transit.mp4 is a 216-frame, 12 s direct diagnostic raster of the exported parts. No Unity, solve state or engine animation claimed.

Run in a disposable copy; do not overwrite the immutable handoff. Dependencies: Blender 4.3.2, Python 3.12, NumPy, Pillow, SciPy, g++, ffmpeg, DejaVu Sans. Make glb, maps, render, qa and collision directories when rebuilding from the small Git tree. From the package root use:

    python3 source/maps.py
    blender -b -t 2 --factory-startup --python-exit-code 1 -P source/make.py -- all
    for i in reopen travel proxies orientation; do blender -b -t 1 --factory-startup --python-exit-code 1 -P source/$i.py; done
    for i in audit paint envelope plate rooms scale; do python3 source/$i.py; done
    python3 source/motion.py
    blender -b -t 2 --factory-startup --python-exit-code 1 -P source/render.py -- night 1376 74
    blender -b -t 1 --factory-startup --python-exit-code 1 -P source/source_check.py

motion.py refuses to overwrite an earlier diagnostic. Work in an empty qa directory. Studio alternatives: render.py -- beauty-tilt 900 24 or -- wire 900 24. Binary byte equivalence of new Blender outputs is not implied.
