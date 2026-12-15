# SK-11 · Cloudwood Moss trail · Fern
**Batch 02 · 2/2 modelled, exported, reimported and source-checked.** [Order #16](https://github.com/DPINE8302/Skykeeper/issues/16) · [Integration notes](README.md) · [v001 receipt](v001.json). [OneDrive website fresh download](https://github.com/DPINE8302/Skykeeper/issues/16#issuecomment-7744042731) verified byte-for-byte by Alise. CORE owns Unity acceptance.

![Near models](Preview/SK-11_Showcase.jpg)

| Asset | Fit X × Y × Z (m) | LOD 0 / 1 / 2 triangles | Built |
| --- | --- | --- | --- |
| FLR2-03 / MAT-17 | 2 × 1 × 1 | 4,922 / 980 / 160 | [Bramble](Tests/FLR2-03_import.json) |
| FLR2-04 / MAT-19 | .6 × .15 × .5 | 4,132 / 726 / 160 | [Moss cushion](Tests/FLR2-04_import.json) |

[Four views](Preview/FourViews.jpg) · [LODs](Preview/LODs.jpg) · [Material pigment](Preview/Pigments.jpg) · Wires [03](Preview/FLR2-03_wire.jpg) / [04](Preview/FLR2-04_wire.jpg) · [Player at scale](Preview/C1_Transect.jpg) · [1.62 m eye line](Preview/C1_Eye.jpg) · [Edge](Preview/C1_Margin.jpg) · [Wind and route](Preview/GroundWind.jpg).

**Release fixes.** The initial proof fixture used ignored Euler rotations on imported quaternion objects. Explicit XYZ rotation and a longer stand now agree with the analytical transforms. [4,124 raycasts](Tests/raycasts.json) confirm sub-micrometre error at origins and ground contacts of all 60 placements. 18° neutral study spans three LODs with 2.089 m minimum wind-padded gap from path and door, 1.118 m ladder gap; reservations are envelopes. No world placement. Release previews above supersede initial work-in-progress.

New far bramble uses individually projected cane cards (one material, 10th map). Previous minimum projected overlap ≈.55; now [≈.68](Tests/silhouettes.json) over four directions. [33,240 position and UV corner signatures](Tests/corners.json) preserved, two packed masters reopened, [all 6 GLBs and 10 maps rebuilt identically](Tests/repeat.json). Source and scene checks in [README](README.md).

**Release:** SK-11-v001.zip • 72 entries • 10,409,365 bytes • SHA-256 `1ae787f7f3a6e29fab4fb9f969faf7795b5fae13183cbb50a3cc6194a393dea7`. No production binary in Git. CORE: review URP mips/coverage, dense alpha overdraw, wind attachment continuity, switching distance, surface fit and path on the actual target hardware. No native verification asserted.

