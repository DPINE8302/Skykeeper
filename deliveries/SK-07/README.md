# SHP-10 • Bellwake cutter boarding plank
SK-07 / Batch 02 / RF-02 / Finn / private CORE review candidate, v001

One new catalogue item, not seven. This is an original animated cutter accessory, not a shore ramp, stand-alone boat, scene, game controller or Unity acceptance. The six-piece Batch 01 ship and berth references remain read-only dependency data. No peer GLBs are included.

## First look
Open **source/SHP-10.blend** in Blender 4.3.2, frames 1 (closed) through 61 (deployed) at 30 fps. The source is packed and metre-based. LOD0 is active; the two reduced sets and collision geometry are hidden for editing convenience. All three leaves have separate editable indexed mesh data. The machine uses alternating bronze pin-and-sleeve bearings around the upper and lower surfaces; the thin tips lie on the dock and sill, not at mid thickness. Outer wood and blue-brass reinforcement face the pier when stowed. See the perspective, deployment sequence, folded exterior, material plate and the 0.60 × 1.80 m reference gauge. Review lighting, capsule, rippled lake and other kits are not exported.

## One root and state contract
- Right-handed GLB in metres. **Cutter_WL** remains the only vessel root, forward +Z and Y=0 at water. Parent one **SHP-10_Attach** to the actual **SKT_Board_STBD** marker at vessel (+2.00, +0.70, +0.90) with +90° about Y in source glTF. Local X transverse, +Z extends outward, Y up. Vessel point = (2+localZ, .70+localY, .90-localX). In Blender this is +90° about Z at (2, -.90, .70). Do not add the socket translation twice. If an importer remaps handedness, verify the endpoint rather than repeating an Euler sign.
- **Motion** is one animated LOD0, three rotation tracks in one clip named Scene. First key 1/30 s, last key 61/30 s; remap the 2 s interval if desired. Do not loop it. **Stowed** and **LOD0** are static endpoint alternatives, not extra geometry to stack. LOD1 and LOD2 use the same node paths and neutral pose; bind to the same transforms for movement or keep LOD0 while moving. Keep endpoint transforms and unit scale.
- A_Seat at the socket. B_Lower in neutral local coordinates (0,.010,1.007). C_Upper (0,.110,1.993) relative to the same socket, not relative to B. Local X rotations −θ, +2θ, −2θ. An 89.3° stop and a shorter middle leaf leave clearance; θ eases to 0 over two seconds. The held leaf reaches X 2.237 when closed. Reserve X [1.88, 5.03], Y [.69, 1.75], Z [.13, 1.67] in vessel space plus controller clearance before moving; the toe reaches past the deployed end by about 7 mm mid-motion.
- **StowedCollision**: two inset convex blockers for closed only. **Collision**: five convex pieces for open only. Import as separate non-rendering collider children aligned to the same socket, not visual siblings. Hold entry closed during travel, clear occupants before moving, and switch only after the endpoint is seated. No walkable moving surface, runtime interlock, auto-deploy or native Unity collision settings are claimed here.
- Deployed 1.50 × .12 × 3.00 m overall (including pin crowns), X 2.00–5.00. Throat 1.238 m at the 1.40 m opening, flaring beyond the rail. Ground .70, toe .71 each end, collision crest .805, max pin .820; 11.43° ramps. The simplified collision profile smooths over timber seams and pin crowns. Keep the 10 mm lip tolerance and up to 15 mm visible pin relief in mind for foot placement. Kai's opposite deck edge X 5.25 stays clear. No solution to shore elevation or pile support is implied.

## Review evidence
- Fresh Blender GLB imports: 12,112 / 6,552 / 2,972 triangles, budgets 24,000 / 10,000 / 3,000. Seven shared PBR slots at LOD0, 20 primitives on three mesh children. Collision 60 triangles deployed, 24 stowed. Merge identical material records across the cutter in CORE where supported. 512 px/m nominal tiling Base Color grain, four embedded sRGB maps and scalar metallic/roughness; a second unique normalized UV layout per mesh is for masks, not a shared lightmap bake. No normal, AO or URP shader assignment is implied. LOD changes, material draw calls, culling and readability still require in-engine review.
- **qa/docking.json** records exact dependency hashes and the measured single-root assembly. 61 consecutive 30 Hz poses: zero reported inter-leaf intersections, zero contacts against imported cutter and berth render triangles above the floor threshold. This is sampled mesh work, not continuous-time dynamics. All 48 blocker rays stopped when closed. 9,856 downward floor samples matched within 2 mm. The exact outer edge resolves onto the lower pier, so 224 additional probes check both sides of both 10 mm lips at ±1 mm.
- A conservative .60 × 1.80 m player corridor was expanded across centre Z .65–1.15, X 1.70–5.20. Clipped 75,204 surrounding render/collision triangles with no through-contacts above the 4 mm sole allowance. 1,755 additional positions used a .30 m radius ground sphere on the real collision set, five parallel 1 cm lanes, to sample supporting height instead of claiming a character walk.
- **qa/editable.json**: source mesh island integrity and packed images. **qa/reimport.json**: actual per-mesh dimensions, normals, finite UVs, nonzero UV triangle areas, tangents and dependencies. **qa/audit.json**: binary checks against those files and analytic rotor angles. **qa/build.json** describes generation, not runtime. A static endpoint file and the current evaluation of an animated file may have different initial bounds; use the 30 fps motion test for playback.
- CORE: check handedness and level lock on the actual cutter and berth, stowed overhang while sailing, side and stern camera, actor clearance, controller lip handling, collision swaps, animation/LOD binding and URP performance. Engine, Mac hardware, dynamic water and gameplay not tested. No files in the other kits, main or a Unity scene need to change to inspect this candidate.

## Reproduce in an isolated copy
Run from package root. Source rebuild writes outputs and should never target the archived original. The QA docking pass requires separate read-only SK-01 exports and SK-04 model folders. Replace VESSEL and PIER below with those folders. Review scenes and renders are Blender Cycles, not screenshots from a game.

    blender -b --factory-startup -t 2 --python-exit-code 1 -P source/build.py
    blender -b --factory-startup -t 1 --python-exit-code 1 -P source/review.py
    blender -b --factory-startup -t 1 --python-exit-code 1 -P source/editable.py
    blender -b --factory-startup -t 1 --python-exit-code 1 -P source/docking.py -- VESSEL PIER
    python3 source/audit.py
    blender -b --factory-startup -P source/studio.py -- show wire
    blender -b --factory-startup -P source/studio.py -- stow
    blender -b --factory-startup -P source/studio.py -- B5 VESSEL PIER cycle scale assembly
    blender -b --factory-startup -P source/studio.py -- clip
    python3 source/palette.py

The stand-alone audit checks stored QA and binaries offline. The animation preview repeats sampled forward motion in reverse to illustrate closing; only deployment is keyed. This candidate is not authorization to merge or release.
