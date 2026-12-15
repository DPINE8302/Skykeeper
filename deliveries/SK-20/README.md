# Orchard cottage | SK-20 v001 · Theo · Batch 04

**Two catalogue candidates and one isolated fit study.** This is not a completed building, a structurally certified design, or a Unity scene. No third-party assets, source artwork, peer models, approved prefabs or world edits ship in this archive. The displayed SK-02, SK-08, SK-09, SK-14 and SK-15 dependencies are candidates read directly from their own GLBs. Do not install a new copy of a shared dependency from this order.

## Inspect first

- Open `Source/TRM-01.blend` and `Source/TRS-01.blend` to edit the unflattened source groups. Both store their textures internally. The small, grained arch knees, pegged straps and plumb key repeat the orchard's seed-in-a-diamond motif. The masonry changes to warmer, sedimentary gold stone at pavement level.
- `Evidence/Human.png` shows a 1.83 m mannequin and the bearing cut. `Evidence/Orchard-Section.png` shows the same open-sided specimen. `Evidence/Scion.png`, `Heel.png` and `Key.png` locate the materials at use distance. Every candidate has separately reimported perspective, front, side, rear and actual triangle wire views.
- `Evidence/Route.mp4` is a measured **plan trace** with four fixed 1.60 m eye-height views from Blender. The time compression is for review, not player velocity, Unity or gameplay footage. See `Route.png` for the annotated plan, `Plan.png` for the orthographic original and `Loft.png` for the open-top model.

| Catalogue ID | Exact XYZ in metres | LOD0 / 1 / 2 triangles | Handoff state |
| --- | --- | ---: | --- |
| TRM-01, plinth course | 3.00 × .30 × .45 | 2680 / 1072 / 412 | Packed source reopened, 3 imports passed; bearing awaits CORE |
| TRS-01, king-post truss | 6.00 × 2.00 × .30 | 6020 / 1324 / 568 | Packed source reopened, 3 imports passed; structural role unresolved |

Limits 12000 / 5000 / 1000 per ID. 1 m = 1 unit. Runtime candidates are individual glTF 2.0 binaries, Y up. Corresponding Blender frame is (X,−Z,Y); transform without reflections. Use only one render LOD and one collider set at a time. `Tests/reimport.json` contains per-file bounds, hashes, maps and material slots. `Tests/state.json` records the pre-upload freeze; storage receipts are external, not retroactively written into an immutable ZIP.

### Materials, pivot and collision contract

TRM-01 uses MAT-02 warm limestone (tile 2 m). TRS-01 uses MAT-05 oak (2 m, .5 m end-cut), with UV along the stock. MAT-08 bronze, MAT-04 brushed brass, MAT-03 lapis. Surface noise, veining, grain and normal textures were generated here, not sampled from references. Repeated UV0 is intentional; retain COLOR_0 multiplicative patina, tangent sign, sRGB base colour and linear tangent normals. Metallic/smoothness conventions live in `Source/build.py`. The receiver must generate a nonoverlapping UV2 for baked light and evaluate URP texture, tint and LOD costs.

- TRM-01 local origin is the left upper seating end. X [0,3], Y [−.30,0], Z [−.225,.225]. `SOCKET_Join` at X=3. The outer half under the wall rises to Y=0. A recessed +Z shelf receives the −.18 m underside of FLR-01. Neither of its two static collision boxes rises above walking level. The lower foot is not a terrain adaptation.
- TRS-01 local origin is the left shoulder. X [0,6], Y [−.65,1.35], Z [−.15,.15]. `SOCKET_Opposite` at X=6, crest at (3,1.35,0). Two static boxes and four simple convex proxies describe the main timber. Fasteners and curved knees are not fine contact geometry. Collision nodes are metadata, not configured PhysX components. See `Tests/*_colliders.json` before constructing native colliders.

## Two measurements, one isolated L-02 study

### 1. Six-metre bearing section

A three-metre-wide section **does not span the 18 × 15 m plan**. In this specimen only, place TRS-01 at (1.5,3.612,0), yaw −90° about Y. Place front TRM-01 at (0,0,0) and rear at (3,0,6), yaw 180°. SK-14 field A starts at (0,3.612,0); B at (3,3.612,6), yaw 180°. Raise the entire upper group together, not just the truss. The section file records every transform and source SHA. Keep all previous source files unchanged.

The original dry roof spring 3.5999 m put a 12 mm steel shoe 12.1 mm inside a 3.600 m cap. Using E=3.612 m in the isolated fit seats the steel on both capstones with no cutting. The central 2 mm cap reveal is not a load surface. The crest becomes 5.177 m here; the low pendant is 2.962 m above the floor. **The 12 mm side bedding line outside the shoe still needs closure.** The truss receives the field along two true pitches. In the stack below, cap and lintel above the entrance transfer conceptually to the jambs, then the plinth. Rear masonry bears directly on the rear course. Only the two end plinths are present. Do not infer a foundation below the middle of the paving.

Measured at each of three levels on actual triangles: 1,620 principal-to-field rays, 112 shoe-to-cap comparisons, 408 masonry-to-plinth and 560 slab-to-heel comparisons. Sampled absolute differences <0.01 mm. A further 560 sole readings check −.30 m. See `Tests/seat.json` with joint-only centreline exceptions separated. Evidence of surface placement is not a calculation of timber strength, lintel capacity, support spacing, lateral stability, weatherproofing or drainage.

### 2. Three-room Atlas plan

`Tests/Atlas-L-02.json` records the local plan. Map (4.50,0,0) to (−2680.82,321,−670.21) at yaw +105° using the actual WAL-02 threshold socket. A temporary parent in a factory-empty scene measured (−2680.819824,321,−670.210022), 0.1774 mm from target. Centre residual against the rounded Atlas XZ is 2.21 mm. The door anchor takes priority. Return the assembly to local coordinates to measure clearances; no world placement was written.

The isolated fit reads exactly 22 perimeter bays, 8 window units, the entrance leaf, 30 flags and the bench with lamp. It adds named FUR-04, FUR-06, HOM-03 and KIT-05 dressing. Use lamp and pitcher sockets rather than guessed coordinates. Openings at local (12,4.5) and (13.5,9) in XZ each have a second, **trial-only** WAL-02/DOR-01 pair. The five blue 0.20 m partition masses are solely reading aids and collision fixtures. The trial bays are 0.30 m thick. Neither trial doors nor layout masses are new assets. One TRM-01 is present at the entrance only. No ceiling or roof is projected over the full house.

The direct turn at X=13.50 struck the real open pantry leaf. The correction rounds it at X=14.55, Z=7.25 and returns through the same openings. Threshold → grafting bench → pantry rack → trunk front → bedside → exit. On each LOD, 24 continuous axis-aligned 0.70 × 1.83 × 0.70 m swept boxes cover 80.26 m. Positive separation against all projected triangle bounds in player height and 93 imported obstacle boxes; tightest extra margin 60 mm at the bedside wall. The check is independent of Unity controller skin width. Three doors were retracted .133 m at the latch, sampled through 0–100° in 5° increments against their own bays, floor and furnishings, then held open. Trunk lid at 27 poses through 104° against the bed. The ≥.300 m gap behind the lid is **not** the route.

3,218 stations per LOD, spaced ≤25 mm. At each, centre plus four inset corners cast down to the floor. 15,686 in-plan probes hit flat collision support and visible floor geometry, with render grout down to −4 mm. 404 exterior probes are deliberately excluded, not passed. `Tests/fit.json` contains source hashes, the transform table, path, measurements and limits. Door samples are discrete; no controller, animation, interaction logic, pathfinder or simultaneous NPC test is claimed.

## Open dependencies for CORE

- [ ] Resolve wall ends. At nominal positions all four perimeter corners and both sides of the interior T intersect. `Tests/join.json` retests a reversible alternative: move side runs and windows outward 150.5 mm each and notch the temporary T partition. All six pair tests then returned zero intersecting triangles at three LODs. **This is not the canonical layout**: it changes the envelope and requires edge infill, closure and CORE review. Do not substitute silently.
- [ ] Confirm separate internal jamb thickness/door handing, trim, 60 mm minimum shoulder reserve and controller radius. The full 30-flag repetition is deliberately literal; consider a quieter field variant outside focal thresholds only under a new brief.
- [ ] Specify floor underside supports, perimeter closure, complete foundation and adaptation to the stated 0.90 m maximum relief. A .30 m course alone cannot address it. Exterior approach, canopy and actual ground contact untested.
- [ ] Resolve full roof plan, intermediate load supports, wall head bedding, lintel and gable support, ridge termination, trim, drainage and ceiling. Do not stretch or replicate a six-metre study over the building.
- [ ] CORE: clean native Unity import, shader parity, UV2, LOD transition/culling, collision, door and chest interaction, navigation and performance. No production approval or repeat placement until then.

## Offline replay

Use copies, never the frozen originals. Blender 4.3.2, Python 3 + numpy/scipy/Pillow and FFmpeg. From the extracted root, set B to `blender -b -t 2 -noaudio --factory-startup --python-exit-code 1 --python`. The directories below point to the separate candidates' LOD GLBs. The generation routines overwrite only the copy's models and views.

```sh
python3 Source/maps.py
$B Source/build.py
python3 Source/verify.py Models/*.glb
$B Source/clean.py
$B Source/render.py -- TRM-01 TRS-01
$B Source/bear.py -- "$SK02" "$SK08" "$SK14"
$B Source/context.py -- "$SK02" "$SK08" "$SK14"
$B Source/walk.py -- "$SK02" "$SK08" "$SK09" "$SK15"
$B Source/join.py -- "$SK02" "$SK08" "$SK09" "$SK15"
$B Source/tour.py -- "$SK02" "$SK08" "$SK09" "$SK15"
python3 Source/story.py
```

Read the shipped `SHA256SUMS.txt` **before** rebuilding. Source regeneration need not be byte-identical across machines. The earlier dependencies and their own receipts remain authoritative.

