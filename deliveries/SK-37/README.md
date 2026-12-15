# B5 cabin finish study · SK-37

Private, reversible proposal for the **existing** SHP-02 cabin in SK-01 v001. Commission #66 follows art QA #7. The comparison uses the real SK-01 assembly, SK-13 helm and SK-19 mast and sail at frame 1. It contains no production mesh, replacement GLB, new catalogue asset, OneDrive archive, reusable world scene or Unity claim.

## How the material works

Only the cabin's three object-linked material slots are overridden in a disposable Blender scene: 3 (lapis surface), 0 (bronze) and 2 (brushed brass). The script copies each local material before connecting any nodes. Underlying mesh slots retain their original materials and face assignments. All eight primitives have the same index, position, normal, tangent and UV0/1 buffers in the loose and assembled cabin; seven named socket translations agree. See [raw stream check](qa/bind.json).

A rounded, long roof-light echoes the arched windows below. The complete cobalt field breaks into a matte, aged metal shoulder, a thin warm double rebate and a less reflective dark stop around the glazing. A broad, slow wash crosses the pane rather than a second pattern of small blue rectangles. Existing raised straps carry a muted mottled finish. The ventilator remains the brightest roof accent. No physical hole, transparency, rim displacement or light transmission is added.

- **A • Cobalt:** original SHP-02 surface. No overrides.
- **B • Smoked slate:** 1.093 m horizontal half-span, 0.77 m end rise. Pane base sRGB #4c595e. A wider, quieter neutral option.
- **C • Muted sea-glass:** 0.942 m half-span, 0.89 m end rise. Pane base sRGB #376861. The narrower arc exposes broader brown shoulders and picks up the hull's hue.

Edit `PALETTE` and `fields` in [crown.py](source/crown.py). The script computes three original 1536 × 2048 linear float fields per variant at 512 px/m: Pane base color; Patina base color; Relief packed as height / roughness / metallic. These working fields are held in memory, **not** proposed runtime memory budgets. They use a local projection. Given raw glTF metres (X, Y, Z), set t = Z + 0.78, U = X/3 + 0.5 and V = t/4 + 0.5. Blender's equivalent axes are (X, −Z, Y).

The override is restricted above Y = 2.756 m. The pane mask covers |t| < 1.987 m. The frame mask uses |t| < 1.919, |X| < 1.421 and excludes the 0.244 m radius about the vent center (X = 0, t = −1.075). The original lower enamel, amber windows and wall timbers are not recolored. Hardware near a mask edge may blend imperfectly at very close range. The probe table counts centroids, **not** whole faces selected. The proposed canopy finishes are opaque with alpha 1 and transmission 0; no new sorting is needed.

## Revert and fallback

`apply(cabin, variant)` returns the previous links and material references plus the generated field hashes. Call `restore(cabin, prior)` immediately after the review. The render runner does so and rechecks links, geometry and source file hashes; the imported scene is then discarded, never saved. For the current delivery, no action is required: v001 is untouched.

If a simplified visual fallback is needed, keep the original opaque surface and use the Smoke palette only through this review script. If the effect still reads as rectangular cells during motion, changing the seven evenly spaced bows or three runners, cutting a real inner edge, or setting glazing below the rib seats is **not** a material change. CORE must commission that separately and recheck camber, silhouette, shading, fastener placement, lower LOD continuity, overhead clearance, collision and lighting. Do not move any hardware or replace the shell on this order.

## Reproduce the comparison

Work in a scratch export of this directory. Set BOAT, HELM and RIG to the complete private `exports` directories from SK-01, SK-13 and SK-19. Do not attach the script to a production scene: the runner starts a blank Blender scene. Blender 4.3.2 with Cycles and glTF I/O, Python with NumPy and Pillow, ImageMagick and Inkscape were used.

```bash
python3 source/bind.py "$BOAT"
for v in Cobalt Smoke Glass; do
  PCT=96 SAMPLES=18 blender -b --factory-startup -t 1 --python-exit-code 1 \
    -P source/studio.py -- "$v" "$BOAT" "$HELM" "$RIG" Whole Crown Deck
done
blender -b --factory-startup -t 1 --python-exit-code 1 -P source/probe.py -- "$BOAT" "$HELM" "$RIG"
python3 source/report.py
python3 source/board.py
```

For an additional pixel comparison pass the original lossless SK-19 Bellwake1 PNG as the optional argument to report.py. The encoded WebP from that archive is not the lossless PNG and should not be used for byte or RGB identity. The same lighting code runs for each view. Camera, sampling and exposure are checked against the baseline. The full-ship camera is at (17.55, 8.03, 9.60), aims at (0, 4.88, 0.07), 48 mm lens. The crown close-up is 42 mm. The deck eye is 1.64 m above the +0.70 deck, 22 mm lens. The deck shot checks the shaded route and eave, **not** the top surface.

The raw lossless image checks rely on the Blender version, color transforms, renderer and original mesh inputs; do not assume another CPU will produce byte-identical lighting. The shade study can include differences from indirect light/noise even when the shader mask is unchanged. The screen-space sample test measures color on rays that hit the exposed source canopy and lower walls. It cannot certify that viewers will perceive glass, that a game camera clears the shell or that Unity matches Cycles.

