# SK-22 • Orchard verge
Kai /root/kai • Batch 04 • 2026-12-15 17:40 UTC • [#38](https://github.com/DPINE8302/Skykeeper/issues/38) • **In production**  
Private work/SK-22 from e7e2098b4c35fec88a01bbbb3818b49659bfbf70; no earlier branch, thread or PR claim. Isolated cloud Blender 4.3.2 + Python. Prior SK-16 #46 handoff sealed; Alise owns website transfer and readback. No acceptance assumed.

## Design read
Family-08 orchard railing, garden brackets, waterworks; Sheet-01 fruit timber and blue-glaze plaques; Lantern path and irrigation player view. Original fitted L1 prototypes, not site assemblies or water changes. Pine MAT-07 on both, with worn ends and restrained lapis and brass details to echo AGR-12. Per prop: 3,000 / 1,000 / 250 triangles, 256 px/m, row-foot origin. Context scale 0.60 × 1.80 m visitor. One separate box for movement blocking.

- AGR-09 • 3 × 1 × .1 m hurdle. Prove foot placement, tilted repeat seams and usable walking opening.
- AGR-10 • 2 × .6 × .7 m trough. Prove support on a graded verge, falling bed, outlet continuity and route offset.

Private annotated stock views, wire, scale, source, measured fresh GLB checks, v001 ZIP, private manifest and independent CORE review planned. No hub changes. B5 and native placement remain separate.

## 17:45 UTC • first import and verge proof
[Model source](source/build.py) • [prop atlas](source/atlas.py) • [material](proof/Orchard_base.jpg) · [normal](proof/Orchard_normal.jpg) · [packed G/B roughness/metal](proof/Orchard_orm.jpg) • [measured installation](qa/Fit.json)

- [AGR-09](proof/AGR-09-hero.jpg) original hurdle. [98 / 38 / 14 editable members](qa/AGR-09-source.json) in packed Blender document. [2,232 / 600 / 176 triangles](qa/AGR-09.json) after fresh import, each tier 3 × 1 × 0.1 m. Four bays in two pairs, no socket mismatch or signed crossing on +2% planar grade. No measured rail breaks at 304 cross sections per tier. Unscaled members, no world asset.
- [AGR-10](proof/AGR-10-hero.jpg) original dry field trough. [102 / 50 / 20 members](qa/AGR-10-source.json). [2,440 / 696 / 240 triangles](qa/AGR-10.json) across 2 × 0.6 × 0.7 m. Raked V-bed and open brass outlet toward +X. Lowered the two jambs on all tiers to cover the side bedding transition. Per tier 5,308 floor probes, 2,998 containment hits, 119 open lines through the 128 mm scupper. Dry geometry, not water simulation. On rising +2% verge invert-to-outfall drop still 115.177 mm over 1.92 m.
- One shared original 1024² MAT-07 set, one material per LOD, 256 px/m mean, 3 self-contained GLBs + 1 movement box per prop. Fixed shading tints, tangent, UV0; no UV2 baked-light claim. Both packed sources reopened and all solid parts connected by triangle contact to feet. One physical model ID each.
- Nominal upright 0.6 × 1.8 m pedestrian with conservative full-height blocker footprints: 2,005 samples, through-opening lower bound 272.88 mm clear even along sampled outer paths, service path 353.77 mm, front path 623.78 mm. Native testing remains CORE’s.
- Next: orthographic views, wire, scale, dry-run context and versioned archive.

## 17:50 UTC • orthographic views and measured sections

- [Height comparison](proof/Lane-scale.jpg) uses the actual untransformed front primitive triangles, not substitute prop silhouettes. The 1.80 m silhouette is only a scale reference.
- [Path plan](proof/Lane-plan.jpg) and [drain section](proof/Lane-drain.jpg) document relative alignment, projected conservative clearance and outlet. [Source](source/plates.py).
- [AGR-09 front](proof/AGR-09-front.jpg) · [side](proof/AGR-09-side.jpg) · [rear](proof/AGR-09-rear.jpg) · [wire](proof/AGR-09-wire.jpg) · [king post](proof/AGR-09-detail.jpg)
- [AGR-10 front](proof/AGR-10-front.jpg) · [side](proof/AGR-10-side.jpg) · [rear](proof/AGR-10-rear.jpg) · [wire](proof/AGR-10-wire.jpg) · [scupper](proof/AGR-10-detail.jpg) · [bed](proof/AGR-10-invert.jpg)

Next: private contact and visitor studies; active context uses Fern’s consented TRE-02 as a reference, not an assigned deliverable.

## 17:52 UTC • archive handoff
AGR-09 and AGR-10 → modelled → exported → reimported → isolated grade check → [private evidence](README.md) → sealed. [Alise’s fresh browser download](https://github.com/DPINE8302/Skykeeper/issues/38#issuecomment-7745034068) of the private parent folder contained the byte-identical archive at `01 - Incoming/Batch-04/SK-22/SK-22-v001.zip`. **Verified**: 34353264 bytes, SHA-256 `fa6f097cc7dfe8c719559b1eec3a7bb2b2e645ed0c6ea1cf434b73c299e8f074`. Two IDs only, not Unity-approved.

```json
{
  "order": "SK-22",
  "revision": "001",
  "bytes": 34353264,
  "sha256": "fa6f097cc7dfe8c719559b1eec3a7bb2b2e645ed0c6ea1cf434b73c299e8f074",
  "relativePath": "01 - Incoming/Batch-04/SK-22/SK-22-v001.zip"
}
```

[Context](proof/Lane-context.jpg) uses the authorised hash-checked SK-05 tree only as a reference. [Camera](proof/route.gif) uses the measured path with a simplified inspection grid. Corrected the diagnostic rasterizer’s V convention and camera turn before sealing. CORE to verify native import, lighting, movement, actual grade and discharge. No changes to shared systems, terrain or world water.