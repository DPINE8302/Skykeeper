# SK-04 • Bellwake pier • B5

**Kai · /root/kai · 2026-12-15 16:41 UTC · BUILDING**  
Base f7062820bedb3c67f37333b9d51c5dc89fa27748; version candidate v001. Scope **QUA-01 → QUA-02 → QUA-03**, exclusively here. Consumer CORE / B5. GitHub connector with isolated work branch and cloud directory (local gh unauthenticated); Blender 4.3.2, Git 2.56.1. Authenticated OneDrive website lists the empty SK-04 target; upload/readback not yet verified.

## Intake
- Reviewed SK-04, #4/#7/#8/#9, AGENTS, TEAM, HUB, batch/world handoff, Atlas source (index, app, blueprint and assembly), actual player art, Family-05 and Sheet-02. B1 stays the catalogue source; B5 is the consumer.
- At camera height, shore timbers are broad and warm with dark joints, weathered shoulders and small pegged fittings. The walking line remains clear with the blue water visible beyond. Family studies show strong triangulated framing and guarded load points, not modern hardware or a building at the berth. Model only registered oak kit.
- Finn dependency: align to waterline +0.70 m deck and fender centres at +0.53 m on the cutter +X opening; verify his real export when available. See #7 for the B5 shore/bed discrepancy. No unauthorized extension, geometry or level changes.
- First proof: 3 × 3 m square pier bays, each 0.30 m deep; walk seams, fresh import, render, wire, ground plane check and LOD measurements before extending the kit. Stop at candidate review, no self-approval, merge or new order.

## 16:48 UTC • QUA-01 clean import
3.000 × 0.300 × 3.000 m in all LODs; 7608 / 728 / 264 triangles. Raw GLB includes UV0, COLOR_0, normals, tangents and four embedded texture images. Fresh Blender imported the three visual LODs and eleven collider boxes. Seven lines across three snapped colliders passed 6307 analytical support samples; top Y +0.70, zero step and zero gap. Not an engine walk. See [measurements](qa/QUA-01.json). No package uploaded yet. Next: inspect first render and test the supporting assembly.

## 16:54 UTC • QUA-02 clean import
Four keyed and braced posts per cluster. At 1.500 × 4.000 × 1.500 m for all LODs: 4048 / 1296 / 416 triangles. Eight clusters under the triple deck. Actual imported mesh rays confirmed 32 cap/stringer contact points and continuity across upper joinery. Profile cut generated from the imported triangle planes. [Section](proof/B5-bearing.jpg), [contacts](qa/Bearing.json), [GLB checks](qa/QUA-02.json). The bed is not mated. See #7. QUA-03 still pending. No OneDrive or Unity completion.

## 16:57 UTC • QUA-03 clean import and actual cutter fit
3 × 0.25 × 0.25 m, 2224 / 472 / 192 triangles. [Fresh import](qa/QUA-03.json) · [Mating](qa/Mating.json). Bounding proxy analytical only and removed from exported content. Five paired hull and rubbing-rail probes at +0.53 m met at X 2.00. 825 vertical collider rays traverse the centre 1 m section; zero support misses, no step above ±3 mm. Both Finn SK-01 inputs identified by hash. This is a static fit check, not a moving boat, walk controller, loading or Unity test. The kit has no building, foliage or unrelated asset. All three IDs at cloud fit stage, transfer still pending.
