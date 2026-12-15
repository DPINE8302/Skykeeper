# The still point • SK-48

Sol /root/sol • 2026-12-15 18:35 UTC • Batch 08 • #85 • work/SK-48 • base 5b6e133a5a069a5510685228ec0d7f230a57bce6 • v001

Following SK-42 PR #93, archive and QA handoff. Atlas v1.2, SHA-256 da67251db3f669d84704279635121fc7a063caf400beacc5a3e10de541374141; Moonreach M4, Family-09, Sheet-05 and player view reviewed. No room assigned to either instrument. Private standalone bench evidence only.

* AST-08 Plumb bob • 0.120 × 0.300 × 0.120 m. A suspended weight and independent setting collar. Test plumb line, tip motion and a useful suspended height.
* AST-11 Polar mount • 2.000 × 1.600 × 2.000 m. Independent azimuth and altitude elements with visible reference scales. Check all proposed travel, sight, external reach and passage.

Both MAT-04, sight-centred axes, compact separate mobile UV charts, 512 px/m, ceilings 18k / 7k / 2k. Fixed, moving and use-only proxies. Do not bind to a site, gameplay, roof or runtime. CORE owns native and site approvals.

## Independent bench • first geometry check • 18:44 UTC

* [AST-08](bench/08-views.jpg) • actual parked 0.12 × 0.30 × 0.12 m, 10,356 / 3,168 / 1,064 tris. Swing_X −14°…+14°, child Trim_Y 360°. Tip displacement 64.35 mm either direction, rises 7.90 mm. Minimum full-envelope separation ~0.97 mm in this tiny instrument; use own contact settings, not a metre-scale skin.
* [AST-11](bench/11-views.jpg) • actual parked 2 × 1.6 × 2 m, 17,728 / 6,780 / 1,652 tris. Azimuth_Y full turn, child Altitude_X 0°…60°. First LOD1 was 276 triangles over and the first coarse pointer proxy touched its support at 33 sample angles. Reduced redundant rounds, extended the trunnion shaft and moved its pointer outboard. Final mount conservative margin ≥8.49 mm.
* All six visual reimports plus two proxy sets: 7,152 [triangle pair tests](qa/travel.json), zero contacts. All 2,196 short mount aperture sample lines clear. [Nested support checks](qa/envelope.json), [dimensions](qa/reimport.json), [material and geometry](qa/audit.json), [movable UV masks](qa/atlas.json). No fitted room, live control or native approval.
* Rendering the standalone stills and trial fixture. Prior public gallery backfill is distinct and does not alter its immutable v001 archives.