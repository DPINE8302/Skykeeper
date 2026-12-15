# SK-16 • Kai • Orchard irrigation gate
/root/kai · Batch 03 · 2026-12-15 17:25 UTC · **in production, isolated channel**  
Base 2f31fcb594b84e46dde4944a71524c92b0061c56, private work/SK-16. No previous branch, PR or issue claim. Following [SK-10 #34](https://github.com/DPINE8302/Skykeeper/pull/34) package/QA handoff, separate transfer verification pending. SK-04 and SK-10 remain untouched. Only AGR-12 is commissioned here.

**Design:** [AGR-12](https://dpine8302.github.io/Skykeeper/#item-AGR-12) 2 × 1.6 × .45 m, foot datum orchard row, 3,000 / 1,000 / 250 triangles, MAT-07 pine primary, 256 px/m. Family-08 waterworks, Sheet-01 and Lantern player view: warm pine lift shutter, brushed spindle ring, low-water cue in lapis against bright local timber. Movement should read from the adjacent path. Original gate only; no lodge, winch room, terrain, water-level changes, new materials or world placement.

**Consumer:** catalogue L1 Apple lane; L-06 Sluice keeper lodge references this feature in its Gate winch room. L-06 belongs to L2 in the Atlas; no assumption that L1 and L2 anchors are the same. Test the closed seal, complete guided travel, separate actuator, shoulder clearance and nominal player route on a local jig before CORE approves any scene use.

Cloud Blender 4.3.2, Python and GitHub branch connector. OneDrive website only; Alise tracking a temporary cloud-browser issue. No integration, approval, public deployment or Mac changes.

## 17:31 UTC • clean animated reimport
- AGR-12 modelled, exported, fresh reimport. [Perspective](proof/AGR-12-hero.jpg) and [measurement log](qa/AGR-12.json). Blender 4.3.2: 2 × 1.6 × .45 m. LOD0 / LOD1 / LOD2 at 2,632 / 748 / 248 triangles. All use one prop atlas with original MAT-07 pine and small MAT-04/03 fittings, four working node groups including the parent. One static movement blocker in a separate GLB.
- Full 241-frame closed → open → closed stroke imported on all three tiers. 500 mm of rise, ten handwheel turns. Discrete moving triangles against fixed, traveller against rotating parts: 723 pose checks including expected closed seat contact, no other interference found. 21 × 40 actual ray probes per 19 gate positions × 3 tiers = 47,880; all matched the aperture expected. Nominal .60 × 1.80 m operator on the jig's dry bank leaves 75 mm to the blocker; 401 sampled parallel walk positions retain 420 mm from the blocker and from the operator. No gameplay, fluid or native controller result.
- Rejected the first UV export after the measured density exposed invalid atlas data; rebound corner layers after allocation and re-ran. Latest renders use corrected atlas. Moved operator marker to the dry test bank. No site editing. Next: isolated channel views, measured section, source reopen and immutable package.

## 17:34 UTC • motion and seal
- [Packed .blend reopen](qa/Source.json): 75 / 44 / 17 original closed components. Zero vertical gap at closed sill, 97 mm side lap, 2 mm clearance at each guide face. At full lift the shutter clears the lintel by 15 mm and the threaded drive ends 8 mm above the open edge. The seat is geometric, not a claim of fluid tightness.
- [Live animation evidence](proof/AGR-12-cycle.gif), simplified viewport drawn directly from the imported GLB vertices, base map and sampled motion matrices at 24 fps (private GIF reduced to 10 fps; MP4 in archive). [Aperture diagram](proof/AGR-12-flow.jpg) • [Operator aisle](proof/AGR-12-route.jpg). Channel study, guide and transfer still pending.

## 17:39 UTC • restorable package
AGR-12 (one unique model) → modelled, exported, clean reimport, original source reopened, isolated channel/rig checks, [showcase](README.md), archive sealed. [Alise's fresh viewer download](https://github.com/DPINE8302/Skykeeper/issues/26#issuecomment-7744397480) from private OneDrive `01 - Incoming/Batch-03/SK-16/SK-16-v001.zip` matched the immutable original byte-for-byte. **Verified**: 21433630 bytes, SHA-256 55fa7456112c8b4ced0b92b5cf55aedd194eb9442b50c655fe842b4cd8dce56d. Local CRC and every payload hash checked, [SHA manifest](SHA256SUMS.txt) · [receipt](v001.json). Production files do not belong on GitHub.

```json
{
  "order": "SK-16",
  "revision": "001",
  "bytes": 21433630,
  "sha256": "55fa7456112c8b4ced0b92b5cf55aedd194eb9442b50c655fe842b4cd8dce56d",
  "relativePath": "01 - Incoming/Batch-03/SK-16/SK-16-v001.zip"
}
```

Helix clearance to the moving bushing is at least 1.238 mm, measured on LOD0. Render jig is disposable. Unity controller reach, actual water response, input state, LOD phase sync and any L1/L2 deployment require CORE. No site change or approval implied. Alise has separately confirmed the prior SK-10 OneDrive readback [here](https://github.com/DPINE8302/Skykeeper/issues/15#issuecomment-7744041257).