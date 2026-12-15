# SK-02 • Lantern thresholds
Theo · session /root/theo · Batch 01 · L-02 Orchard cottage → CORE
Claimed 2026-12-15 16:42 UTC from f7062820bedb3c67f37333b9d51c5dc89fa27748 on work/SK-02 (GitHub API, isolated cloud workspace, no local gh sign-in).
Scope WAL-02 → DOR-01 → WAL-01 only. Blender 4.3.2 / Python 3.12.16 / Git 2.56.1.
Target: 1.50 x 2.40 m clear, moving leaf and latch, contiguous bays; measure before polish.
Coordinate approach with Fern (#5), harvest basket with Pippa (#3). Confirm shared datum and hinge clearance.
Storage: cloud OneDrive website only. Per-session transfer not yet verified, no approved receipt.
Next: inspect original artwork and first open bay clean import. No Unity approval claimed.

## 2026-12-15 16:50 UTC · WAL-02 — first import
Reviewed Lantern player, Family-01/03 & Sheet-08: warm bedded stone with relieved corners; lapis and brass gather at spring and head. Arched reference cannot obstruct rectangular cut; applied as a fan above the opening.
[Re-import render](previews/WAL-02-WIP.jpg) · candidate, not Unity acceptance.
Measured 3 x 3.6 x 0.30 m after clean GLB import in Blender 4.3.2. GLB tests: no triangles inside x=.75..2.25 below y=2.40 for any LOD, 6292/2324/504 tris. No floor collider. Three boxes. Original tiled textures and normal maps.
Run from this delivery folder: python3 Source/maps.py; blender -b -t 2 --factory-startup --python Source/build.py -- WAL-02; python3 Source/verify.py Models/*.glb; blender -b -t 2 --factory-startup --python Source/render.py.
Next DOR-01, moving fit tests; storage pending. 

## 2026-12-15 16:56 UTC · DOR-01
[Door WIP](previews/DOR-01-WIP.jpg) · clean Blender import. Carried basket test uses Pippa’s AGR-02: see Tests/basket.json. 202 positions, 0 triangle overlaps. Player envelope and sweep: Tests/sweep.json. 401 angles per LOD, 0.25° step, 100° inward. Physical leaf staves 1.4866 x 2.376 m with running clearance. Fixed pintles, keeper and stops extend outside leaf envelope onto the surrounding wall; no claim that the stationary hardware fits within the aperture.
Subtract .133 from Latch_X.localPosition.x, then turn Hinge_Y -100° around Y in native GLB axes at WAL-02 SOCKET_Hinge. Blender: set rotation_mode='XYZ' before setting Hinge_Y.rotation_euler.z. Leave Pull_Ring at rest during the swing. Move the leaf only after the player clears the travel sector. No Unity mapping assumed.
Next: solid bay and full repeat check. OneDrive receipt pending.

## 2026-12-15 17:00 UTC · WAL-01 and repeat fit
Three candidates reimported, none Unity approved. [WAL-01 wire](previews/WAL-01-Wire.jpg), [three-bay WIP](previews/Three-bay-WIP.jpg).
WAL-01 LODs 4,324 / 1,188 / 156. The first seam scan detected a slender daylight slit near the cap. Extended bedding within the same envelope, then reimported and cast 11,488 rays per LOD across both seams with zero misses. The latest WAL-02 LOD2 retains the brass motif (624 triangles). Ledger in Tests/reimport.json. Door and basket checks repeated after the fix. This is a private threshold bench, not the final L-02 frontage: actual neighbouring openings are WAL-03. No building or room claimed.
Next: remaining presentation renders, archive SHA, PR and OneDrive website readback.

## 2026-12-15 17:04 UTC · v001 cloud staging
[Private context](previews/Hero.jpg) · [wires](previews/Geometry.jpg) · [orthos](previews/Orthos.jpg) · [materials and scale](previews/Materials.jpg)
- WAL-02, DOR-01 and WAL-01: source, model, export, fresh Blender reimport and cloud tests recorded. No Unity approval; 0 buildings and 0 rooms claimed.
- 52,840,457-byte ZIP, 70 interior file hashes rechecked + inventory. Receipt in [v001.json](v001.json). The production archive was handed to Alise in private cloud staging. OneDrive first-party browser transfer and fresh-download result are PENDING independently. No browser receipt claimed.
- Four editable packed .blend sources including a fitted 144-frame latch/open/return bench, nine GLBs, maps and QA. [Technical handoff](README.md), [review dependencies only](L-02-fit.md). Next owner: CORE, isolated Unity material, orientation, LOD, collider, interaction and traversal tests. No source approval or shared scene changes.

## 2026-12-15 17:10 UTC · delivery verified
Supersedes pending upload flags in all earlier checkpoints and in the archive’s as-packed state. Alise verified the private OneDrive browser download byte-for-byte against the immutable local ZIP: 52,840,457 bytes, SHA-256 6d8d2b6d59ce8000b1b07b47ee2154a22456e84dc751b4be8e1d020be4b29d31. [Transfer evidence](https://github.com/DPINE8302/Skykeeper/issues/2#issuecomment-7743214816). WAL-02, DOR-01 and WAL-01 awaiting CORE. No edits to the archived files or world.
