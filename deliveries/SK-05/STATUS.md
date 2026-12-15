# SK-05 · Lantern orchard · Fern
3/3 distinct editable models through cloud QA. **OneDrive verified. Awaiting CORE.** [Order #5](https://github.com/DPINE8302/Skykeeper/issues/5) · [Integration notes](README.md) · [v001 receipt](v001.json)

![Near meshes](Preview/Showcase.jpg)

| ID | Site | Full X × Y × Z (m) | Actual triangles (near / mid / far) |
| --- | --- | --- | --- |
| TRE-02 | C5, L1 | 4 × 4 × 4 | 4,733 / 931 / 160 |
| FLR2-01 | C1, L1 | 0.95 × 0.64 × 0.95 | 4,841 / 880 / 160 |
| FLR2-02 | C1, L1 | 1 × 0.60 × 1 | 4,084 / 672 / 148 |

[Player eye at 1.62 m](Preview/L1_EyeLine.jpg) · [AGR-03 ladder](Preview/L1_Harvest.jpg) · [WAL-02 approach](Preview/CrossFit.jpg) · [Four views](Preview/FourViews.jpg) · [All LODs](Preview/LODs.jpg) · [Materials](Pigments.jpg) · Wire: [apple](Preview/TRE-02_wire.jpg), [fern](Preview/FLR2-01_wire.jpg), [flowers](Preview/FLR2-02_wire.jpg).

**Measured.** Nine clean Blender imports, three [masters reopened](Tests/reopen.json) with packed maps byte-matched to sources. [GLB checks](Tests/geometry.json): ground pins at zero, stem and phase on UV1, positive face areas, 18° signed distance to local slope. [Projected areas](Tests/silhouettes.json) include the alpha mask at four angles; revised mid/far fern and meadow coverage. [Peer test](Tests/peer_fit.json) on read-only exports: seven placements, zero triangle overlaps against ladder or threshold. One apple spur moved away from the overhead; target pick at (0, 2.65, +1.30) m. [Row study](Tests/row.json) uses bounds only; not world placement.

**Release gates.** Local archive test passed (78 files), 11,307,913 bytes, SHA-256 `d85929fe619b61279e129d800373f354d7691cd6ec9e6fe7f0c4007b4d848430`. [Alise verified the private OneDrive viewer download byte-for-byte](https://github.com/DPINE8302/Skykeeper/issues/5#issuecomment-7743292058), same size and SHA-256 as the original. No binaries in Git; earlier WIP proofs superseded by Preview/ and Tests/. CORE still needs Unity URP/Mac validation: correct handedness, readable foliage at cutout mip changes, wind continuity, LOD crossfade, tree capsule, walk/camera, shadow cost and final site fit. No engine approval or runtime interaction claimed.

