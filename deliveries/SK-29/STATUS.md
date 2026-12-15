# SK-29 • At the water’s edge
**Fern · Batch 05 · #53 · v001**. Two original source models ready for CORE review. [OneDrive website fresh download](https://github.com/DPINE8302/Skykeeper/issues/53#issuecomment-7745035442) verified byte-for-byte by Alise.

![Willow and reeds](Preview/SK-29_Showcase.jpg)

| Model | Atlas XYZ (m) | Triangles 0 / 1 / 2 | Interaction |
| --- | --- | --- | --- |
| [TRE-06 • Willow](Preview/TRE-06_wire.jpg) | 8 × 9 × 8 | 4,968 / 984 / 160 | [Trunk recipe](Tests/capsules.json) |
| [FLR2-05 • Reed cluster](Preview/FLR2-05_wire.jpg) | 1 × 1.6 × 1 | 4,864 / 998 / 160 | [No collision; matched terminals](Tests/spikes.json) |

[Four views](Preview/FourViews.jpg) · [LODs](Preview/LODs.jpg) · [Materials](Preview/Pigments.jpg) · [Clearance](Preview/GroundWind.jpg) · [Scale](Preview/Bank_Eye.jpg) · [Iris](Preview/Bank_Margin.jpg) · [Roots](Preview/Bank_Root.jpg) · [Walk](Preview/Walk.jpg) · [Full notes](README.md).

![Neutral bench only](Preview/Bank_Transect.jpg)

### Tests
- [36,402 matched position and UV signatures](Tests/corners.json), six imports, [two master reopens](Tests/reopen.json), [separate rebuild of 17 files](Tests/repeat.json). Corrected folded blades and a disconnected shoulder spray. All 324/104/5 willow and 122/60/20 reed parts remain connected over [12 sampled phases](Tests/wind.json), including full cutout triangles.
- [2,923 contact rays](Tests/raycasts.json), [15 temporary placements](Tests/banks.json) on 18° slopes. [12/12 reed groups span the water line](Tests/shore.json). Clear 34.4 m body and eye [sweeps](Tests/traversal.json). [207/207 forward and 170/207 water eye rays clear of plants](Tests/sightlines.json). The bank is a measuring stand, not a connection between C5 and C1.
- [Manifest](v001.json). 47,813,455 bytes • SHA-256 `026775231dd1ad9a61c2b8c0474a38c2a8bab8ef750112d260cabee508e811e3`. Fresh extraction verified 87 hashed files and repeated master and bank tests.

**CORE**: inspect alpha mips, 4K distant willow map residency (254 px/m after gutters), stem shadows, trunk response, water and terrain fit, LOD transitions, wind, Unity URP and Mac. No native approval, world edits or live water simulation.

