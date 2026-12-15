# SK-17 · Cloudwood grain & roots · Fern
**Batch 03 · 2/2 modelled, exported, reimported and source-checked.** [Order #24](https://github.com/DPINE8302/Skykeeper/issues/24) · [Integration notes](README.md) · [v001 receipt](v001.json). [OneDrive website fresh download](https://github.com/DPINE8302/Skykeeper/issues/24#issuecomment-7744397908) verified byte-for-byte by Alise. CORE owns Unity acceptance.

![Near models](Preview/SK-17_Showcase.jpg)

| Asset | Size X × Y × Z (m) | LOD 0 / 1 / 2 tris | Mechanical evidence |
| --- | --- | --- | --- |
| FLR2-09 Golden grass / MAT-16 | 1 × .85 × 1 | 5,000 / 940 / 160 | [100 heads, 24 phases](Tests/attachments.json) |
| FLR2-12 Exposed root mat / MAT-20 | 3 × .4 × 2 | 4,964 / 988 / 160 | [30/12/5 connected parts](Tests/profile.json) |

[Four views](Preview/FourViews.jpg) · [LODs](Preview/LODs.jpg) · [Materials](Preview/Pigments.jpg) · Wires [09](Preview/FLR2-09_wire.jpg) / [12](Preview/FLR2-12_wire.jpg) · [Player scale](Preview/C1_Transect.jpg) · [1.62 m eye](Preview/C1_Eye.jpg) · [Edge](Preview/C1_Margin.jpg) · [Wind](Preview/GroundWind.jpg).

**Release fixes:** revised seed-head bend after six inconsistent mean normals; refitted detached feeder, raised a low scar and changed root caps. All 25 near roots now grounded and five scars attached. [6,120 rays](Tests/raycasts.json) within 0.000001 m of contact across 24 instances on 18° test banks. Minimum wind-padded gap from reserved route and doorway 2.135 m; ladder 1.223 m. [Six swept volumes](Tests/traversal.json) outside all vegetation bounds. No physical colliders on understorey, so preserve exclusion. This is a neutral proof, not a production site.

[36,636 position and UV corner signatures](Tests/corners.json) matched, [two masters reopened](Tests/reopen.json), [six GLBs and six maps rebuilt identically](Tests/repeat.json). [Four-direction silhouette comparison](Tests/silhouettes.json). CORE: check mip coverage, grass overdraw and wind seams, feeder detail and transitions, actual path/terrain fit, Unity import and Mac performance.

**SK-17-v001.zip** • 74 entries • 10,866,014 B • SHA-256 `178e7b76cf316591900e58b0478ed73498541e1a447f41b1d243474529de611b`. No production binaries in Git.

