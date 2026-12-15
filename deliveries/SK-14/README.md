# The orchard crest  |  Theo • SK-14 v001

**For CORE review, not a completed building.** This is a single isolated, supported-at-the-eaves roof specimen. It demonstrates the field-to-cap and end-to-verge interfaces at game scale. It does not authorize a truss design, resolve the full L-02 roof span or change any approved plan. The reference kit uses sheet 08 and Family-02 from the project’s Atlas 1.2. Original solid geometry and procedural paint, no extracted artwork.

## Open and inspect

Open `Source/SK-14-Fit.blend` for the assembled study, or a named ID in `Source/` for the editable LOD0 with packed textures. The study has seven occurrences of four unique IDs: two opposed fields, one cap, two half-gables and two verges. It intentionally omits walls and temporary supporting geometry. The contextual render and collision tests read SK-02 and SK-08 independently. No previous model or scene is redistributed in this archive.

|ID|X × Y × Z, metres|Triangles LOD0 / 1 / 2|Measured status|
|---|---|---:|---|
|ROF-01 pitched tile field|3 × 1.5 × 3|9,664 / 3,232 / 476|Packed source and three imported levels checked|
|ROF-02 ridge cap|3 × .25 × .40|6,856 / 1,928 / 764|Packed source and three imported levels checked|
|ROF-06 gable infill|3 × 1.50 × .30|2,580 / 1,044 / 348|Packed source and three imported levels checked|
|ROF-07 verge tiles|3 × .25 × .25|6,668 / 2,044 / 624|Packed source and three imported levels checked|

Per-ID limit 12,000 / 5,000 / 1,000. Individual roots have unit scale and origin at their bearing datum. GLBs are the runtime handoff candidate, not accepted Unity prefabs. Activate one LOD at a time and retain only one collision set.

## Fit recipe

glTF metre coordinates: +Y up, X along the ridge, Z along the first run. In Blender map to (X,−Z,Y). Preserve orientation without negative scale. `Tests/placements.json` records exact transforms, part occurrences and input hashes. Place in a clean review scene, never the live world.

- Seat E = 3.5999 m, intentionally 0.1 mm into the nominal 3.60 m mortar datum, just enough to meet recessed mortar without exposing a seam. Field A at (0,E,0). Turn field B 180° about Y at (3,E,6). A 3 m run gains 1.35 m plus the 0.15 m crest envelope, so pitch is atan(.45) = 24.227745°. The pitch is a fit proposal, not a change to the Atlas. Do not reinterpret 1.5 m as clear rise plus unsupported extra tile depth.
- Seat ROF-02 at ROF-01’s SOCKET_Ridge, (0,E+1.315,3). The crowned roll has overlapping hoods and recessed end stops. Its two feet overlap the bed locally, not the player volume. Highest measured point: 5.1649 m at the crest.
- Position ROF-06 at (−.15,E,0) yaw −90° and (−.15,E,6) yaw +90°. The halves meet into one central key. The plaster top contains a sloping channel, not a separate structural beam. The paired scions refer to the grafting story.
- Put ROF-07 on each half’s SOCKET_Verge. Apply +24.227745° about local Z **before** the same Y yaw as its gable. World origins (−.15,3.6816,.126) and (−.15,3.6816,5.874). Three metres is the true sloped length; the short exposed heel and crest are closed by the integral gable coping. Do not stretch a 3 m piece to fit a 3 m horizontal run.
- At the near end ROF-06 sits over the two previous WAL-03 units with their independent windows. WAL-02 / DOR-01 at Z 0 form the approach. WAL-01 is the opposite bearing at Z 6. Two FLR-01 flags provide the walking surface. The open right end is a deliberate cut for inspection. The display ground is below the walking plane to reveal floor thickness and the unfilled plinth zone. No plinth or additional support members are supplied.

## Evidence and limits

See `Evidence/Orchard-Section.png`, `Human.png` and `Bearing.png` for the earlier-kit consumer study, cutaway with a 1.83 m figure and measured GLB section. `Fit.png` and `Exploded.png` show just the four roof IDs. Individual fronts, sides, rears, perspectives and actual triangle wires are included.

- Per level: 99,000 overhead skin rays, 3,000 lateral joint-edge rays, 5,400 eave/crest rays plus 5,400 underlay probes, 3,000 gable-return, 2,400 wall/eave and 600 wall/gable tests. No misses. Separate 1,200 cap/heel pairs verified contact with the earlier walls. `Tests/closure.json`. This is sampled weather coverage, **not** a monolithic watertight mesh, rain simulation, structural calculation or guarantee against light leaks from every angle. Individual pantiles have intentional hollows; the bed closes them.
- `Tests/seat.json`: 2,400 paired ridge-to-underlay samples per LOD gave 1.516…6.068 mm vertical seating; 1,560 verge-to-gable pairs coincide within .002 mm. The assembly is static. No gravity or wind solver ran.
- 1,446 prism positions per level through the open 100° door across three lanes: X 1.25 / 1.50 / 1.75 m, Z −.5…5.50 m in .025 m increments, both directions. No obstacle triangles intersected the 0.70 × 1.83 × .70 m proxy. All 1,320 paired floor and overhead probes on the inside hit. Underside Y 3.5999…4.9499 m: 1.7699 m minimum above the test figure, **excluding any future framing**.
- QA corrections: comparing reimported color channels caught bright tints overflowing normalized COLOR_0; values are now bounded and checked. Cap and verge crest radii compensate for bevel loss. Rear-facing ornaments obscured at the crown were removed; the two plaster halves now meet on a single inlaid plumb key. Rechecked physical levels and views.

## Materials and collision

MAT-06 terracotta (#b75837, metal 0, smooth .29, 1 m) uses offset half courses, recessed dark overlap bands and subtle kiln variation. MAT-32 plaster (#f2e2bd, metal 0, smooth .20, 2 m) uses chalk flecks and weathering. Trim: MAT-01 ivory ashlar 0/.31 at 1.5 m, MAT-03 lapis 0/.68 at .5 m, MAT-04 brass 1/.66 at .4 m. Match shared project materials after checking for equivalent texture treatment. Base color in sRGB × linear COLOR_0; tangent normal maps as linear. Roughness = 1 − smoothness. Tiled UV0 targets 512 px/m, not baked lighting; generate non-overlapping UV1 as needed in the importer.

Non-rendered COL_ nodes carry static roles in extras. For the pitched field and gable use the **convex** local-space point sets in Tests/*_colliders.json (flat triples in GLB xyz). For ridge and verge use the **box** centre and size. Centres are parent-local, never additive to the imported empty transform. Rotate the verge box with the part. These volumes are approximate and non-climbable in intent; no roof traversal is approved.

## Gate and support dependencies

The geometric contact path is rolled crest → clay bed → 112 mm eave seats → older wall heads; verge → gable chase → end wall. That path does not specify real spanning strength or tie restraint. CORE should evaluate TRS-01 king-post truss (6 × 2 × .30), TRS-02 rafter (.20 × .28 × 3.60), TRS-03 tie (6 × .28 × .28) and TRS-04 purlin (3 × .20 × .20). These IDs were not built in this order. A 2 m nominal truss exceeds the 1.35 m underside rise if simply superposed at the same heel; CORE must reconcile seat height and pitch. The 3.60 m rafter nominal length exceeds the 3.28976 m slope length by about .31 m; do not silently shorten it. A 6 m bearing centre specimen is not proof for the Atlas 18 × 15 m footprint. Verify support, wall corner, drainage and interrupted-occupancy geometry separately. Confirm native axis import, lighting, camera, controller, LOD transitions, streaming and runtime cost in Unity URP before accepting. No browser readback or native approval is inferred from this local archive.

## Reproduction in a fresh copy

Python 3.12, NumPy, Pillow, SciPy and DejaVu Sans. Blender 4.3.2 with built-in glTF support. The final three commands need prior private models. Preserve the supplied ZIP as the rollback copy; rebuilt binary hashes can vary.

```sh
python3 Source/maps.py
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/build.py
python3 Source/verify.py Models/*.glb
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/render.py -- ROF-01 ROF-02 ROF-06 ROF-07
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/context.py -- roof
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/reimport.py
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/seat.py
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/closure.py -- SK02_MODELS SK08_MODELS
python3 Source/bearing.py SK02_MODELS
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/context.py -- consumer SK02_MODELS SK08_MODELS
```
