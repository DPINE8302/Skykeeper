# SK-28 • A crossing below the aqueduct
Kai /root/kai • Batch 05 • 2026-12-15 17:54 UTC • [#51](https://github.com/DPINE8302/Skykeeper/issues/51) • **In production**  
Cloud Blender 4.3.2 and Python. Private work/SK-28 from e7e2098b4c35fec88a01bbbb3818b49659bfbf70, no duplicate branch, PR or claim. Prior SK-22 #56 handed off with sealed archive; Alise coordinates storage. No acceptance or terrain work.

## Scope
R1 Broken aqueduct is the consumer context, not a survey of a creek bank. Family-05, Rift maintenance sheet, authored underside. Neutral rigid landing jig only. MAT-01 ivory ashlar primary, 512 px/m shared trims, structure budgets 12,000 / 5,000 / 1,000 triangles per ID. Minimum 0.6 × 1.8 m traveler study; passage, load contacts and clearance to be measured after clean reimport.

- BRG-02 • 9 × 3 × 3 m footbridge arch. Support and underside, opening-preserving collision and crown interface. No BRG-03 aqueduct, adjacent architecture or repairs.
- BRG-06 • 3 × .4 × 3 m deck. Single modular candidate. Prove three instances meet, end route is level and fits the 9 m arch.

Private mesh evidence, grade-neutral rig and contact checks, measured movement study, source and versioned package. No shared foundation or bank edits.

## 18:01 UTC • first import and fitted route
From the verified Atlas blueprint and Family-05 single span plus Sheet-07 Rift maintenance motif. Warm hand-dressed limestone (MAT-01), lapis on a radial return and inset brass index marks. R1 is the Broken aqueduct region; R-05 Aqueduct office concerns the missing span plans. This footbridge is a local design study, not the real aqueduct, its repair or a claimed leg of the R1 → R2 route. No brush, terrain or shared infrastructure changes.

- [BRG-02](proof/BRG-02-hero.jpg) 9 × 3 × 3 m. [Reopened](qa/BRG-02-source.json) 516 / 246 / 61 solid components. [Fresh Blender reimport](qa/BRG-02.json): 11,936 / 3,240 / 732 triangles. A true barrel with 19 arch segments carries the receiver. One static non-convex, 100-triangle opening collider. Do not make it convex. 
- [BRG-06](proof/BRG-06-hero.jpg) 3 × .4 × 3 m. [Reopened](qa/BRG-06-source.json) 241 / 115 / 14 members. [Reimport](qa/BRG-06.json) 6,204 / 1,460 / 168 triangles. Raised a recessed centre bedding slab after a first 17 mm visual dip. Final visual relief ≤8 mm in measured samples. One level 12-triangle movement box.
- [Fit](qa/Fit.json) • 1,449 real rib/crown contacts on nine bearing strips, 18 plinth contacts. 5,980 through-opening rays and 540 positive stops through both piers over visual + collider. Three modules at X −3, 0, +3. No path socket offset measured. 12 m neutral approach, 3.6 m/s reference, 3 paths × 401 stations × 9 sole positions, 10,827 contacts including ideal bank sections. 0.34 m minimum edge reserve on the two outer paths. No side guards commissioned: any exposed edges need a CORE safety decision before use.
- Single 2048² trim set at nominal 512 px/m. [Base](proof/Span_base.jpg) · [tangent](proof/Span_normal.jpg) · [packed roughness + metal](proof/Span_orm.jpg). Raw GLBs, no compressed mesh dependency. No UV2 assertion.
- Next: local assembled bank views, private route and load section, immutable ZIP.

## 18:06 UTC • cross-tier and scale screens
[Section and scale](proof/Span-load.jpg) · [Plan and route](proof/Span-walk.jpg) · [Multi-LOD contacts](qa/Tiers.json). Per tier: 301 intrados height comparisons against the rounded collider data, 1,449 contacts, 53 sampled seam pairs. Maximum sampled underside discrepancy <0.005 mm; maximum sampled seam mismatch <0.001 mm. These tolerances describe an isolated, origin-centred dry model only, not world positioning.
- BRG-02 [front](proof/BRG-02-front.jpg) · [rear](proof/BRG-02-rear.jpg) · [side](proof/BRG-02-side.jpg) · [soffit](proof/BRG-02-soffit.jpg) · [wire](proof/BRG-02-wire.jpg) · [return](proof/BRG-02-detail.jpg).
- BRG-06 and assembled footage being reviewed. The opening collision is a static concave mesh; converting to a convex hull would seal the passage. No moving or dynamic-body use proposed.

## 18:07 UTC • restorable handoff
BRG-02 and BRG-06 original candidates → clean import → source reopened → fitted and measured → [private gallery](README.md) → sealed restorable archive. [Alise’s fresh browser download](https://github.com/DPINE8302/Skykeeper/issues/51#issuecomment-7745032656) of the private parent folder contained the byte-identical archive at `01 - Incoming/Batch-05/SK-28/SK-28-v001.zip`. **Verified**: 67643111 bytes, SHA-256 `94248871a9bb6e4a0c29279766c78d5b4c3104d4071f3d431f3eb5a2e159d764`.

```json
{
  "order": "SK-28",
  "revision": "001",
  "bytes": 67643111,
  "sha256": "94248871a9bb6e4a0c29279766c78d5b4c3104d4071f3d431f3eb5a2e159d764",
  "relativePath": "01 - Incoming/Batch-05/SK-28/SK-28-v001.zip"
}
```

[Underside](proof/Span-invert.jpg) · [Visitor](proof/Span-visitor.jpg) · [Diagnostic route](proof/Span-route.gif). Corrected clipping on the landing faces in the offline camera before sealing the 224-frame MP4. No technical endorsement or Unity test; see [receiver caveats](ASSEMBLY.md). No guardrail, foundation, surveyed clearance or real river supplied. The 3.6 m/s reference comes from the R1 → R2 walk, not a commitment to this player's location.