# Last setting at the cider press

**SK-21 · Batch 04 · Pippa · [#39](https://github.com/DPINE8302/Skykeeper/issues/39) · private review candidate v001**

The blue stitched fall is on the opposite end from the serving place. That keeps hot ceramic off the embroidery and gives the bowl a full plank to stand on. The same little seed clasp appears in the rail and the back pad. The slip-painted leaves on the outside of the dish give way to a small sun as it empties.

![Perspective of the measured table, chair and serving bowl](review/Service.jpg)

Three unique models. Not a room delivery. Family-06 and Sheet-10 were consulted against the Atlas 1.2 definitions at `e7e2098b4c35fec88a01bbbb3818b49659bfbf70`. Art and geometry authored for this set; no external models. Cloud assignment #39 under #9. Awaiting CORE's independent review for native Unity URP fit and use.

## Individual checks

Asset | glTF X × Y × Z, metres | LOD0 / 1 / 2 triangles | Clean import
---|---|---|---
FUR-01 · keyed oak trestle | 1.80 × 0.80 × 0.90 | 2560 / 600 / 204 | [bounds, UV, nodes, SHA](review/FUR-01-readback.json)
FUR-02 · woven rush chair | 0.55 × 0.90 × 0.55 | 2616 / 642 / 156 | [bounds, UV, nodes, SHA](review/FUR-02-readback.json)
KIT-04 · glazed serving bowl | 0.30 × 0.14 × 0.30 | 2948 / 796 / 212 | [bounds, UV, nodes, SHA](review/KIT-04-readback.json)

Each board shows the exported LOD0 model, its triangle wire, and front / side / rear. The bowl is deliberately rotationally regular. [Detail: alternating reed](review/Weave.jpg) · [Detail: glazed interior](review/Slip.jpg) · [1.75 m review mannequin](review/Scale.jpg).

### FUR-01 · MAT-05
![Trestle model and wire](review/FUR-01.jpg)

The top is made of five long boards with pinned breadboard ends. A pegged stretcher holds two footed trestles in line. Separate HarvestRunner mesh. All four foot quadrants touch the floor. The seating side is glTF +Z before applying the study transform. The plated ends, peg heads and cloth fold were revised after an initial coplanar-face and clipping test. Final [surface check](review/surface.json) found no matching same-facing overlapping flat triangle pairs in the measured bins, and no runner/top triangle crossings. This is a targeted screen, not a certificate of a single watertight mesh: wooden joints and inlays intentionally embed in the body.

### FUR-02 · MAT-05
![Woven chair and wire](review/FUR-02.jpg)

Separate seat warp, seat weft, back warp, back weft, back pad and pegged frame in the near and medium versions. Reed ribbons have true over/under depth: 132 seat + 84 back crossings at LOD0 and 49 + 28 at LOD1. Opposed rays found the intended alternating depth at all 293 crossing centres. No warp/weft triangle intersections. Preserve **two-sided** rendering for the reeds and linen. The distance chair uses filled seats and a simpler pad. The chair bands stand slightly proud, rather than sharing a surface with the feet.

### KIT-04 · MAT-31
![Glazed serving bowl and wire](review/KIT-04.jpg)

A single turned section from the underfoot recess through the rolled rim to the hollow basin. At near and medium LOD the centre floor is 116 mm below the rim (113 mm at distance). Paired rim-grip sockets and a serving point are markers, not attached hands, fluid or game logic. The shallowest LOD fills in the recess under the foot.

## Motion and route

[Measured contacts](review/service.json) · [proxy plan](review/Route.svg) · [clearances](review/room.json) · [source reopen and playback](review/proof.json)

![Sampled circuit at eye level, from the Blender review camera](review/Circuit.webp)

The private ZIP contains `out/Proof-Service.blend`. At 24 fps, play **1–144** for chair pull, dish lift and return, then **145–757** for a continuous entry, turn around the pulled chair and return through both openings. The low-bandwidth loop above samples the actual circuit every sixth frame from 343 to 559. The neutral walls, door leaves and grey press reserve are proxy solids; only the three table-setting assets count. [Full-size camera snapshots](review/Walk.jpg).

- Table and chair touch ground. Chair faces the table from glTF **(−0.108, 0, +0.750)** with 180° yaw, sliding out 0.600 m to Z +1.350. Across all three LODs, 121 tests each (5 mm pitch) gave no table intersection and no less than 25 mm spacing. Knee and shin box trials clear the mesh. The simplified movement box is not a seated-player IK test.
- The bowl rests at the table's `SOCKET_Bowl`, glTF **(−0.108, +0.794, +0.172)**. Every tested foot vertex had flat support within 0.01 mm. No table hits in 120 positive lift samples per LOD up to 0.24 m. Shoulder estimates: 0.537 m to each grip when seated and 0.627 m to the pulled chair back when bending. No body animation, grasp solver or character acceptance.
- The test uses an isolated [L-03 proxy](L-03.json), not placement data for the game. Rotate the complete local setting 180° about glTF Y then translate to plan X 18, depth 12 for the study. Walls 0.20 m thick; doors held open; square swing reserves checked separately against furnishings. A 4 × 4 m press keep-out is not an installed press. The 0.30 m radius route cleared 2,093 samples per LOD at ≤2 cm pitch. Tightest **extra** margin 0.225 m. Static swept-chair and tabletop footprints are at least 4.10 m from the reserved press area. The full chair travel, not just a closed pose, is reserved.
- **Consumers:** FUR-01 is dressing for L-03 and B-12 among other sites. FUR-02 has no attached consumer in the catalogue. KIT-04 is allocated to B-12, not L-03. This combined setting is an isolated fit study only. No placement, room count, B-12 fit, navigation bake, door operation, or Unity claim follows from it.

## Receiver notes

Use one export family, not both. Independent, packed editable Blender 4.3 files are in `out/`, beside nine standard GLBs. The nine alternative `out/atlas/` GLBs share a material definition across a 2048 × 1024 base-colour and ORM set. [Atlas view](review/Materials.jpg) · [packing and UV drift](review/atlas.json) · [fresh geometry comparisons](review/atlas-import.json) · [tangent/UV checks](review/vectors.json).

- Standard tile base density 256 px/m; motif UVs art-directed independently. Colour uses sRGB; ORM is linear, R white (no baked AO), G roughness, B metallic. For URP convert metallic from B and smoothness from 1−G; do not just plug ORM into a Unity metallic texture slot. Runtime atlas leaves 10 px each side for wrapping. Check mip bleed at distance and rebind identical embedded images to shared textures in the target pipeline.
- 89 standard primitives become 31 across all nine alternative files, not a runtime draw-call measurement. The measured atlas UV drift was <0.0001 texel. Vertex-position error after fresh alternate imports was zero to the reported precision. Finite tangent frames, no collapsed UV triangles. UV0 intentionally tiles; generate lightmap UVs independently if baking.
- Feet are at the local origin plane; chair/table each have one `COL_Box` empty with recommended glTF sizes. No collider on loose ceramic. CORE should bind movement collision only if needed and resolve interaction layers, especially legs entering the simplified table box. CORE also owns LOD thresholds, two-sided material confirmation, actual seating, native shadows, real door traversal, performance and approval.

### Reproduce privately

Use an isolated directory; Python 3 with NumPy and Pillow, Blender 4.3.2, ImageMagick. Existing ZIPs are immutable. Regenerate only in a clean copy.

```bash
set -e
mkdir -p out review tmp
python3 maps.py
B(){ blender -b --factory-startup -t 2 --python-exit-code 1 -P "$1.py" -- "${@:2}"; }
B table; B chair; B bowl
B validate FUR-01 FUR-02 KIT-04
B service; B surface; B room; python3 route.py
python3 atlas.py; B atlascheck; python3 vectors.py
B gallery FUR-01 FUR-02 KIT-04
B details; B proof render
B motion; python3 motion.py encode
bash boards.sh FUR-01 FUR-02 KIT-04
python3 pack.py
```

The ZIP includes per-file SHA256SUMS. Browser verification and receiving decisions belong to the signed issue record, not a mutable copy of the archive.
