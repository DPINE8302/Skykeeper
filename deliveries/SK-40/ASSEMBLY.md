# A controlled edge • R1 waterworks
Kai  /  SK-40  /  Batch 07  /  v001  /  Dry maintenance study for CORE

A continuous dark bronze strip makes the crown of the weir visible against pale, receding stone. The surface rises gently from the approach and rolls over to a thin, undercut drip. Only the two ends bear on the dry inspection seat. Each lining panel has a different read from either side: on the inside, offset ashlar and a damp plinth; on the dry side, a wave of dressed flutes and a pinned repair stay. No civic medallions or luminous trim.

## Two new candidates
- BRG-11 weir lip • 3 × 0.4 × 0.6 m. LOD0, 1 and 2: 2,620 / 440 / 200 triangles; 47 / 18 / 7 closed editable members. A separate 112-triangle static collider combines the centre flow section and raised wings. Its solid underside is deliberately simpler than the display mesh. Do not substitute a convex hull: that would bridge the lower centre. This is not walkable floor.
- BRG-12 canal lining • 3 × 1.5 × 0.3 m. 4,092 / 560 / 72 triangles; 102 / 40 / 3 closed members. Separate 12-triangle box collision. Two continuous 75 mm ribbons bear the plinth, either side of a shallow underside locating channel with three indexed keys. The 301 centreline probes check the recess independently of 1,530 bearing samples. No access or climbing on the coping is assumed.
- Bare ID.glb is the near mesh with sockets. Add _LOD1 and _LOD2 to one visual group. _Collision.glb is never a visible duplicate. Packed, editable source files in source/ have separated tier parents; lower tiers are hidden by default. The source contact tree reaches every component from a bearing. Decorative members can intersect deliberately. They are not watertight pressure vessels.

## Reading the dry fixture
All positions are glTF right-handed XYZ metres; +Y is up. Blender maps to this as X, Z, −Y. Both assets have foot-centred, unit-scale origins. Verify actual importer handedness through the sockets.

| Item | Translation | Heading |
|---|---|---|
| BRG-11 | (0, .12, 0) | 0, +Z downstream |
| BRG-07, existing SK-34 v001 reference only | (0, 0, −.55) | 0 |
| BRG-12 west pair | (−1.65, 0, ±1.5) | +90° about Y |
| BRG-12 east pair | (+1.65, 0, ±1.5) | −90° about Y |

Two independent 120 mm laboratory seats put the weir entrance at Y .400; this is an isolated test transform, not a new game level or approved foundation. SOCKET_INVERT_UP joins the previous SOCKET_INVERT_DOWN. The crest at Y .480 is 80 mm higher, not a blockage at the joint. The weighted nose terminates at Y .310. The two end wings project above the centre. Set the lining wet face (+Z local) toward the channel, never toward the inspection strip. Local X ends repeat every 3 m; match COPING, SEAT and WET socket pairs. A neutral approach, service strip and seats are render/test aids only. BRG-07 belongs to SK-34 and is not counted again or redistributed here.

## What was measured
- Clean Blender 4.3.2 reimports and source reopening: per-ID reports and contact audits in qa/. The uncompressed GLBs use one material and three 2048² embedded maps each. No dependency on optional Draco. UV0 is intentional shared trim at roughly 512 px/m, not unique bake space. Preserve COLOR_0 × sRGB base, glTF tangent normal, non-colour G roughness and B metallic. Deduplicate MAT-01.Span with SK-28 and SK-34 at import if appropriate. Confirm smoothness remap, tint and separate lightmap UVs in URP.
- qa/Fit.json uses the exact previous sill, identified separately at every detail tier by SHA-256. For each tier plus collision: 178 inlet comparisons, 1,558 paired wall contacts, 251 lining end-profile comparisons, 728 clear rays above the crest, 1,001 contacts below and 819 clear drop rays beyond it. Max sampled LOD0 inlet step 0.95 mm. No sampled lining-end mismatch. These are clearance checks only, not hydraulic, leakage or capacity tests.
- 14,017 dressed-face rays per panel type and level include the upper corner that missed on the first pass. Squaring the ends of the coping preserved its long-edge roll and fixed that seam. The imported preview initially ignored the panel rotation because of quaternion mode; the context rebuild now sets the rotation mode explicitly and checks world bounds and inward-facing orientation for every copy before rendering.
- Grey strip spans X [1.83, 4.03]. Service lines X 2.335 and X 3.36 run from Z −3.25 to +3.25, 651 positions each. For 0.60 m diameter bodies at 1.80 m height, lateral edge reserve is at least .205 m and clearance to the assembly at least .235 m. Passing a stationary inspector leaves .425 m. The ray at eye Y 1.60 reaches the bronze stay at Y .84. Assume the strip continues at both ends. This does not verify reach or runtime controller behaviour.
- The 10-second camera study uses real exported triangles, base map and tint in an offline diagnostic viewport. EEVEE product views separately show the PBR setup. Technical SVG/PNG sections describe measured geometry and visitor envelopes, not character art.

## CORE review
Choose the operating station and foundation independently. Check actual bank geometry, movement, drops, containment, access restrictions, lighting, imported normals, LOD thresholds and native collision before site adoption. No part of this fixture changes terrain, water, world state, placement or approval. Use SHA256SUMS.txt to check the extracted files and REBUILD.md for regeneration.
