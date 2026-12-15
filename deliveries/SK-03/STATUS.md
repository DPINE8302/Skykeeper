# SK-03 · Workshop / Pippa
Batch 01 · Pippa (session /root/pippa) · 2026-12-15 16:42 UTC
Base: f7062820bedb3c67f37333b9d51c5dc89fa27748 · work/SK-03 · Blender 4.3.2 / Python / GitHub repo operations. Cloud-only; local gh unconfirmed; OneDrive web verification pending, no plugin. Durable private fallback if needed.

Building AGR-01 screw press → AGR-02 loaded harvest basket → AGR-03 pruning ladder. Consumer: L-03 Press bed in L3; preserve L1 catalogue code; Theo checks 1.5 × 2.4 m passage; Fern receives ladder footprint and reach. CORE reviews. 
- Lantern overview: bright russet orchard against pale sunlit stone; cool lapis is a small focal accent.
- Sheet-01 and Family-08: rake the press cheeks into four feet; band pronounced vertical staves. Rounded brass handgrips and woven basket, blue binding and short ladder feet recur.
- Risk: a 2 m-wide press cannot come through a 1.5 m doorway assembled. Assemble at L-03 inside, preserve work aisle. Verify handle sweep and model a feasible loading path rather than tipping through the platen.

Hold for independent review after issue evidence, ZIP verification and PR. No Unity acceptance implied.

## First fit · 16:50 UTC
[Fresh GLB render and wireframe](review/First-fit.jpg) · [readback](review/AGR-01-readback.json).
AGR-01 at 2 × 2.4 × 2 m. 2954, 818, 248 triangles; 289 positions, four turns, 356 mm travel; 15 mm minimum vertical gap between handle and frame. Separate screw/platen. Integration requires a reachable operator position, e.g. 550 mm step or pull aid at the side; not included in this order. OneDrive via coordinated browser slot pending. Next: load and tip AGR-02.

## Cross-kit tests · 16:59 UTC
AGR-02 [readback](review/AGR-02-readback.json) [door](review/Door.jpg) [apple transfer](review/Transfer.jpg): real WAL-02 and DOR-01, 201 poses, 100° open; 111 keyed poses with fold-away bail and lead apple, no intersections against AGR-01; procedural demonstration not physics. AGR-03 [readback](review/AGR-03-readback.json) [orchard check](review/orchard-proof.json): 0.6 × 2.5 × 0.7 m all LODs. 0.30 m rung intervals, four shoes at ground, no tree contact at TRE-02 offset. No gameplay, unreviewed. Gallery rendering. Upload pending.

### Texture consolidation • 17:04 UTC
[Workshop](review/Workshop.jpg) · [Perspective](review/Perspective.jpg) · [1.75 m reference](review/Scale.jpg) · [Tree fit](review/Harvest.jpg) · [PBR map pair](review/Materials.jpg). Optimized import alternative: 60 → 17 near glTF primitives total; all nine optional atlas GLBs clean-imported with matching vertex positions. Local staged source and receipts only. [Next-order notes](Lantern-backlog.md).

### SK-03-v001 • 17:05 UTC
Local immutable archive 31,232,031 B, with per-file hashes and verified manifest. [Receipt](v001.json) · [Readback and review guide](README.md). 3/3 IDs at clean GLB reimport. [Alise’s OneDrive web readback](https://github.com/DPINE8302/Skykeeper/issues/3#issuecomment-7743214352) **VERIFIED** at 17:10 UTC: private, 31,232,031 bytes, byte-for-byte match with SHA-256 `3953e5f12d1909b5055d3d957aea000c77d6dd911d300487282a225cd81f93c0`. Unchanged v001. CORE Unity review pending. CORE to check Unity URP import, colliders, interaction height, camera, LOD and gameplay. No native approval or integration by Pippa.