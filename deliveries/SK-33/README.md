# The baker's ration stamps

**SK-33 · Batch 06 · Pippa · [#61](https://github.com/DPINE8302/Skykeeper/issues/61) · private v001 candidate**

![Dry bread oven, with the independent service crock in place](review/Bakery.jpg)

Three little plaques beneath the counter repeat the wheat mark on the crock. They give the player something to compare with the ration stamps at the forum, as the L-08 story suggests. A shallow dry-wood bay and a flour-marked counter make this a bakery, not another version of the cookstove.

Two unique props. The bread oven is assigned to L-08 / L3. The separate crock has no registered consumer in Atlas 1.2, so its use here is an isolated fit trial. Family-06, the prop sheet and the then-current base `e7e2098b4c35fec88a01bbbb3818b49659bfbf70` inform the set. The vault and crock were independently authored with no external models. No use of fire, no room completion or live Unity claim.

## Model checks

Asset | Width × height × depth | LOD0 / 1 / 2 triangles | Fresh imported geometry
---|---|---|---
HOM-02 bread oven · MAT-32 plaster | 2.40 × 2.10 × 1.80 m | 2528 / 516 / 180 | [bounds, UVs, SHA](review/HOM-02-readback.json)
KIT-02 bread crock · MAT-31 ceramic | 0.38 × 0.28 × 0.38 m | 2660 / 680 / 204 | [bounds, UVs, SHA](review/KIT-02-readback.json)

**HOM-02.** Hollow plaster barrel vault, brick reveal, inset rear wall and asymmetric side flue. The near mesh chips away plaster at the base, exposing an uneven line of masonry. The logs and three plaques are fitted detail, not extra catalogue items. The opening stays clear in all versions, even when the lid is parked. The far oven drops the log pile, trim and small inlays.

![Oven model / wire / front / side / rear](review/HOM-02.jpg)

**KIT-02.** The rolled rim and lid are separate continuous sections. The lid's undercut flange also gives it a stable resting face off the jar. The brass bail, its mount and the grip marker follow the lid rather than the jar. Keep LOD0 for use; the reduced versions simplify the foot and pull. [Closed detail](review/Seal.jpg) · [resting cover and inner cavity](review/Crumb.jpg).

![Bread crock / wire / front / side / rear](review/KIT-02.jpg)

## Opening and work test

![Actual movement from the Blender proof](review/Operation.webp)

- Lift the lid **90 mm**, translate it **462 mm** to the baker's left, then lower it **256 mm** onto the apron. Reverse these steps to close it. All 492 positive-clearance poses against the oven and the jar were free of intersections. Contact on the jar and the parked flange was checked separately by vertical rays. The minimum sampled closed bearing width was 18.4 mm across 432 angular samples. The loop eye passed a 14 mm radius bundle of 32 parallel rays at each LOD.
- A 500 × 400 × 115 mm bread envelope passed from the work side to the back of the vault through 113 positions per LOD. The envelope is a mathematical clearance check, not an extra game asset. [Actual triangle and contact results](review/service.json).
- A 1.75 m scale mannequin appears only in [the scale study](review/Scale.jpg). At each LOD, 166 shoulder-to-grip rays cleared the oven and crock through lift, carry, set-down and both contact poses. Maximum straight-line distance 0.627 m rounded up. A separate probe enters the opened crock; the baker can also reach the stone landing at 0.610 m. No long-hand reach into the vault, hand IK or use animation is implied.

## Approach and circulation

[Plan](review/Routes.svg) · [route measurements](review/room.json) · [motion samples](review/clip.json) · [reopen and playback log](review/proof.json)

![Studio camera enters, approaches, opens the crock and visits the repair passage](review/Walk.jpg)

Open the private archive's `out/Proof-L-08.blend`. Frames 1–120 isolate the opening and closing action. From 121–1520 the camera walks in, sees the mouth, moves to the crock, repeats the closure action, checks supply and repair circulation and returns outside. The file was reopened and every frame checked against the generated path or closure limits. The compact clip samples only the first action.

The study maps to local plan X = 10.50 − Blender X and depth = 14.88 + Blender Y. The back of the oven is 20 mm from the inside wall plane. At each LOD the route cleared 4,021 sampled positions at ≤2 cm pitch, including segment endpoints. Minimum spare clearance **0.160 m beyond the 0.300 m radius**. A separate swing-square check keeps furnishings out of the door zones. Walls, held-open leaves and dressing reserve are proxy volumes; the active game, doors, passage height and NavMesh were not tested.

## Handoff to CORE

- Six editable sources and one keyed proof reopened with packed images. Six self-contained standard GLBs and six alternate shared-atlas GLBs. Pick **one** export family. Separate the movement and interaction masks: the recommended single `COL_Box` is an empty at glTF (0, 1.05, .9), size (2.4, 2.1, 1.8) and intentionally covers the opening for locomotion. No solid world collision on loose ceramic. Back-to-wall origin, glTF +Z front, counter height 0.925 m. The two bearing sockets are `SOCKET_Crock` and `SOCKET_ParkLid`.
- Applied glaze faces stand just ahead of the surface. An early coincident edge stud and overlapping end faces in the log bay were repositioned; the final [targeted coplanar check](review/surface.json) was clear. This is not a manifold-union test. Intentional overlaps at constructed masonry and timber joints remain.
- [Maps](review/Materials.jpg) · [packing](review/atlas.json) · [alternate clean imports](review/atlas-import.json) · [tangents and UVs](review/vectors.json). UV0 uses 256 px/m as the base tiling density; motifs have dedicated UVs. The 2048² atlas reduces 100 source primitives to 27 across six alternatives, not a measured draw-call count. Max UV drift under 0.0001 texel and zero vertex difference at recorded precision. Base colour sRGB; ORM linear with white R, roughness G, metallic B. For URP repack metallic from B and smoothness from 1−G.
- CORE retains approval for native material and texture bindings, LOD transitions, actual interaction setup, mounting, lighting, playability and performance. No publication or production ZIP in ordinary Git.

### Rebuild privately

Blender 4.3.2, Python 3 with NumPy and Pillow, ImageMagick. Start from a fresh copy, never replace a sealed archive.

```bash
set -e
mkdir -p out review tmp
python3 maps.py
B(){ blender -b --factory-startup -t 2 --python-exit-code 1 -P "$1.py" -- "${@:2}"; }
B oven; B crock; B validate HOM-02 KIT-02
B service; B surface; B room; python3 route.py
python3 atlas.py; B atlascheck; python3 vectors.py
B gallery HOM-02 KIT-02; B details; B proof render
B motion; python3 motion.py encode
bash boards.sh HOM-02 KIT-02
python3 pack.py
```
