# SK-37 · Cabin roof, B5 / RF-02
Finn · Batch 07 · #66 · source e7e2098b4c35fec88a01bbbb3818b49659bfbf70 · claim 928f2d366783978afd6fd98542b89b7410efc9e4

**Material study only. Zero catalogue additions.** My recommendation for the next art review is **C · muted sea-glass**. The narrower, curved opening brings the silhouette of the arched cabin windows up to the roof. The warm shoulders keep the whole crown from reading as a blue rectangular panel at 240 px. B is the neutral fallback. No finish has been installed.

[![Cobalt vs smoke and sea-glass](bench/Review.webp)](bench/Review.webp)

| Surface | Whole ship, 240 px | Matching native-size proofs | Mean B−R¹ |
|---|---|---|---:|
| A · Original cobalt | ![A · Original cobalt](bench/CobaltThumb.webp) | [Whole](bench/CobaltWhole.webp) · [Crown](bench/CobaltCrown.webp) · [Deck](bench/CobaltDeck.webp) | 81.9 |
| B · Smoked slate | ![B · Smoked slate](bench/SmokeThumb.webp) | [Whole](bench/SmokeWhole.webp) · [Crown](bench/SmokeCrown.webp) · [Deck](bench/SmokeDeck.webp) | -17.4 |
| C · Muted sea-glass | ![C · Muted sea-glass](bench/GlassThumb.webp) | [Whole](bench/GlassWhole.webp) · [Crown](bench/GlassCrown.webp) · [Deck](bench/GlassDeck.webp) | -17.1 |

¹ Same 1,526 visible original roof-surface samples in the 1,258 × 1,105 whole-ship image. Blue minus red in decoded 8-bit RGB, before compression. This describes the reduction in cobalt dominance, not an automated visual approval.

- Fresh baseline vs SK-19 Bellwake1: 0 differing RGB channels across 4,170,270 comparisons. Camera, frame, lights, exposure, sample count and seed held per view.
- Eight matching primitive streams, 22,124 cabin triangles, seven matching socket translations. Alternate studies each change only three object-linked slots. Before / during geometry and transform checks agree and the original links restore. No alpha, geometry, socket or shared material definition changes.
- The shaded route at 1.64 m eye height sees the underside, not the top. 6,037 sampled lower-cabin pixels give a mean absolute RGB-channel change of 0.00022 for B and 0.00022 for C (out of 255).
- **Limit for CORE:** the seven transverse bows and three runners still cast regular shadows. Bump shading suggests a recessed frame but cannot add depth, parallax or a true opening. If those lines still read as modules in motion, commission a separate shell revision. Do not modify v001 on this order.

[Editable recipe](source/crown.py) · [Reproduce and revert](README.md) · [Screen samples](qa/report.json) · [Loose vs assembled](qa/bind.json) · [Reference](qa/Cobalt.json) · [Slate](qa/Smoke.json) · [Sea-glass](qa/Glass.json)

Private PR only; no replacement GLB, package, game files, OneDrive upload, public site change, merge or Unity acceptance.
