# SK-32 · Switchback / 01

Theo · private Batch 06 · Atlas 1.2 · work/SK-32 · #64. Shared circulation rig only. **Three candidates; not a staircase approved for use.** No designated house, support wall, underpass, floor or ceiling. No game build, prefab, Unity playtest, site, world or repeat placement. CORE owns those decisions.

## Open and inspect

Start with `Source/SK-32-Bench.blend` (packed re-imported LOD0 rig with studio light, floor and camera, not an export source). The three named .blend files are the editable originals. On disk, `Evidence/Measured.png` overlays measured stations and a low-angle orbit on an orthographic plan; `Walk.mp4` is the separate 24.33 s eye-level movement study. Git retains compact boards in previews instead of the production files. This branch also includes an **earlier** work-in-progress contact sheet; final stills replace those earlier three-quarter views.

| ID | X × Y × Z m | root datum / local convention | LOD0 / 1 / 2 triangles |
|---|---|---|---|
| STR-01 straight flight | 3 × 1.80 × 3.30 | lower front left; +Z rises, full tread at +0.15 | 8,880 / 2,224 / 904 |
| STR-04 half landing | 3 × .18 × 1.80 | top front left; stone extends down, not up | 2,932 / 1,428 / 420 |
| STR-11 landing rail | 3 × 1 × .15 | bottom left, depth centred about Z=0 | 7,300 / 2,412 / 766 |

Visual target: Family 03 and construction sheet 08. Alternate ashlar joints and small tooling marks across the nosings. Blue markers count first, sixth and last rise. A low braid warns of the guarded rear edge without raising a trip lip. The ten turned limestone balusters per rail retain the same rhythm across LODs. At X=3 the meeting creates a paired post, not a post in the walking line. The top of the grip sits at .90; finials reach 1.00. This is a game object, not a real-world handrail standard.

Atlas convention in this document: X right on plan, Y up, Z inward; glTF metres. Blender (X,-Z,Y). Preserve root origin and 1:1. Verify handedness in target importer with an asymmetric witness; Blender's forward-facing perspective reads across the opposite screen axis from our Atlas-direction diagnostic film. Each GLB contains one LOD only. Choose LOD by screen size in target, reuse one collider set, share the three materials across files. These are not native colliders or prefabs.

## Single bench recipe

- First run at (0,0,0), +Z. Its Join feeds the first half at (0,1.80,3.30). Second half at (3,1.80,3.30) flush. Effective clear depth to rear guard: 1.65 m.
- Second flight at (6,1.80,3.30), yaw 180° so its width spans X=3..6. Travel exit at (4.5,3.60,0). No negative scale.
- Rail roots (0,1.80,5.025) and (3,1.80,5.025). Blocker spans Z=4.950..5.100 and Y=1.80..2.80. Two level pads Z=-1.75..0 used only for simulated endpoints, lower X=0..3 / Y=0 and upper X=3..6 / Y=3.60. Teal surfaces in the film only. They are not shipped as new assets.
- Use local `COL_*` empties' shape and size_xyz in glTF metres, cross-check `Tests/*_colliders.json`. A single box over the whole run is wrong. 12 stepped boxes per flight, one flush deck per half and one guard stop per rail. No collision lip on the inlay. The boxes model walk contacts, **not the underside**. 1,036 LOD0 vertices extend below the stepped boxes, worst .22133 m. If the sides/underside can be approached, add a convex **static** closure via the eight local points in `Tests/STR-01_soffit.json`, not a replacement ramp. All sampled GLB vertices at all three LODs fall within this union; 33,001 samples along its cap stay at/below tread tops. This optional hull is separate metadata, **not embedded**. Ground and camera probes below used only stepped boxes and real meshes, not that optional hull.
- The vertical gap at the side between high and low runs is a fall risk. Reserve lower/upper pads, continuous side guards or walls, centre separation and landing returns; do not expose these open edges to gameplay. Neither the empty space below nor another storey is cleared.

## QA / limits

Tests/reimport.json: fresh Blender 4.3.2 read of nine GLBs and reopen of three packed single-asset files; also packed/reopened the assembled bench. Separate binary audit verifies finite normals, UVs, tangent data, tint, winding, non-degenerate triangles and texture embedding. Draco not required or used. Generated tiling UV0, intentionally repeating, **not a unique baked-lightmap UV**. CORE generate UV2 if baking. Match sRGB base × Patina COLOR_0, linear tangent-space normal, metallic/smoothness from Tests/Atlas.json; 768 px / 1.5 m ashlar, 256 / .5 m lapis, 205 / .4 m brass. A plain material ignoring vertex tint will lose variation.

Tests/motion.json: evidence per imported LOD. 24 rises × five off-joint triangle hits each = 120 heights; 402 seam witnesses over X=2.999,3,3.001 at Y=1.794..1.800 (the lowest point is recessed grout, collision stays at 1.800). 474 positive-Z floor rays on the forward centreline. 540 stations each way, maximum plan spacing .025 m, 12.43597 m one way in plan. The turn follows a 1.50 × .83 m semi-ellipse, minimum measured horizontal guard margin .220028 m **after** the body radius.

A .70 m diameter × 1.83 m high capsule snapped to the box top under its centre would clip upcoming risers at 530/1,080 stations. We compute the lower hemisphere tangent to the highest reachable box and add 2 mm clearance. Peak elevation correction .151106 m, minimum sampled body separation .001224 m. This is an offline positional envelope, not a controller integration, time-stepped sweep or claim of walkability. Verify step offset, slope limit, skin, head bob, capsule/motor response, side collision, foot placement, ceiling, NavMesh and entry/exit in engine.

1.60 m eye: no mesh within 90 mm at sampled stations. Nominal chase 2.35 m back and .54 up from 1.40 m pivot: 7,560 triangle rays clear and zero expanded-box contacts per LOD. Free low orbit: 81/3,240 contacts per LOD; **do not run a fixed orbit**. Clamp .035 m short of first contact against .16 m expanded boxes. Shortest arm 1.305 m; zero residual sampled contacts. The illustrated case at X=1.50, Z=1.60, focus Y=2.448 shortens a rightward orbit from X=3.850 to X=2.805. Recheck with actual walls, rails, floor and native camera near plane.

Walk.mp4: software projection of 38,224 actual LOD0 triangles, textures, tint and simplified diffuse light. First-person lens follows every other trace sample plus yaw at the top pad. Cycles stills, not this diagnostic shader, are the material reference. ffprobe decoded 584/584 frames at 960 × 540, 24 fps. No synthetic engine footage or runtime FPS claim.

## Reproduce in a scratch copy

Use Python with NumPy, scipy and Pillow; Blender 4.3.2; g++ C++17, ffmpeg and ffprobe for the optional movement study. From the extracted root, first verify `sha256sum -c SHA256SUMS.txt`. Work in another directory copy: rebuilds replace generated outputs. Metadata order and timestamps may change hashes.

```sh
python3 Source/maps.py
scene() { blender -b -t 2 -noaudio --factory-startup --python-exit-code 1 --python "Source/$1.py" -- "${@:2}"; }
scene build STR-01 STR-04 STR-11
python3 Source/verify.py Models/*.glb
scene clean
scene walk
python3 Source/soffit.py
scene render STR-01 STR-04 STR-11
scene context
python3 Source/materials.py
python3 Source/diagram.py
python3 Source/film.py
```

Use Bash for that helper. No peer or external geometry needed. The package inventory records checks at freeze; subsequent independent transfer evidence is posted separately to #64.
