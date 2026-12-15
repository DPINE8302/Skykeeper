# Standing timber • Cloudwood C5
**SK-23 v001 · Batch 04 · Fern.** Two original tree models for CORE, not a Heart Tree replacement, site layout, camera edit or approved prefab. The reference stand contains repeats of the same two IDs. No repeats, reductions, mushrooms or scale guides count as extra assets.

| Atlas ID | Dimensions GLB XYZ, metres | Triangles LOD0 / LOD1 / LOD2 | Root capsule recipe |
| --- | --- | --- | --- |
| TRE-03 · Cypress | 2 × 11 × 2 | 4,944 / 992 / 160 | Radius .24, height 4.35, centre (0,2.175,0) |
| TRE-12 · Dead snag | 2 × 8 × 2 | 4,984 / 946 / 152 | Radius .36, height 4.85, centre (0,2.425,0) |

## The two silhouettes
- **Cypress.** Family-12's upright grouping and Sheet-11's single narrow tree informed a stepped green crown. Warm fluted roots split into rising limbs. The near mesh has 53 folded plumes with sculpted scale texture, uneven sunlit tips and 159 curved, alpha-clipped sprays. The medium mesh retains separate leaders rather than a solid cone. The distant mesh uses a single tapered crown with eleven silhouette sprays. Switch by apparent screen height after testing, not by object count.
- **Dead snag.** Cloudwood's player and overview paintings informed the old, twisting wood and warm raking light. The snag has its own bent spine and branch paths, not a bare cypress. Look for the worn longitudinal hollow, bracket fungi on the downhill face, five irregular woodpecker scars, old shock splits and the torn annular rim turning inward into a dark cavity. The ochre cut surfaces use a separate growth-ring texture. The far model deliberately omits thin splits. Keep this loss out of foreground shots.
- **Surfaces.** Original UVs, geometry, synthetic pigments and material tints, no sampled concept art or stock models. Use sRGB base colour times linear COLOR_0. MAT-17 Leaf #497740, roughness .81, metal 0. MAT-20 Bark #67513a, roughness .82, metal 0. Palette anchors, not flat colours. Keep only MAT-17_spray two-sided and alpha clipped at .43; preserve coverage on mip reduction. Wood, heartwood and leaf volumes are opaque. Five embedded PNGs, mirrored as source maps. Measured median density per material and LOD in Tests/geometry.json, 279 px/m or more; small cut faces deliberately oversample. Review atlas consolidation before high-density use.

## Integration
Each Source/*.blend opens with LOD0 visible and its two alternatives hidden. Models/*.glb are independent, embedded-resource glTF 2.0 levels. Preserve identity TRS, original normals, tangent handedness and triangle orientation. Units: 1 m. Root pivots at local zero; GLB is +Y up, supplied from (X,Z,−Y) in Blender Z-up coordinates. Use one importer handedness conversion. Never centre on the mass bounds. Stand the trees upright; do not rotate their full height along an 18° ground normal.

The JSON node extras and Tests/capsules.json supply **one vertical grounded capsule per tree**, shared by all its LODs. This is a trunk-only standing traversal recipe, not a full-height aircraft barrier, canopy collision, or live physics component. CORE must instantiate it, test approach from all sides and keep the low side branches, splinters, feet and roots clear of play space. No rigidbody is required by this authoring study.

UV0 is a pigment layout with intentional reuse and repeats; UV1.x is wind weight, UV1.y is phase. Preserve or move this channel before creating lightmap UVs. No lightmap unwrap, animation, wind shader or automatic terrain authoring. The offline wind probe applies 0.085 m × weight × sin(2π × (phase + cycle)) horizontally. Account for any DCC V flip. Deadwood, trunk and base are rigid. In the proof only, the lower 30 cm follows the local tangent plane; a smooth falloff to 1.25 m keeps the crown upright. See Source/bank.py and Source/field.py. The delivered GLBs retain a flat footprint; this lower-vertex adaptation is not baked into them. Do not apply automated deformation to a shared world before CORE review.

## Evidence and caveats
[Showcase](Preview/SK-23_Showcase.jpg) · [Four views](Preview/FourViews.jpg) · [LODs](Preview/LODs.jpg) · [Materials](Preview/Pigments.jpg) · [Cypress wire](Preview/TRE-03_wire.jpg) · [Snag wire](Preview/TRE-12_wire.jpg) · [Stand](Preview/C5_Transect.jpg) · [Eye](Preview/C5_Eye.jpg) · [Root](Preview/C5_Root.jpg) · [Bracket fungi](Preview/C5_Margin.jpg) · [Aperture and clearance](Preview/GroundWind.jpg) · [Walk stations](Preview/Walk.jpg).

1. Six clean Blender 4.3.2 imports, two packed masters reopened. 36,534 corner signatures of positions and UV0/UV1 matched at .00001 quantization after coordinate conversion. The PNGs in the masters match the source bytes. A clean procedural rebuild reproduced six GLBs, five maps and two reports exactly. No Draco dependency.
2. The initial cypress had folded root sections and 176 triangles at distance. Rebuilt the root frames and switched the far crown to 160 triangles. A first snag test had seven mean-normal conflicts at the broken rim; split those facets and simplified the fungi to stay under budget. No remaining backward mean normals, zero-area triangles or unmatched opaque edges after 1 μm position welding. The parts overlap intentionally and are not boolean unions. All 245 / 48 / 13 cypress and 79 / 25 / 7 snag parts form a connected contact graph in each level. The cypress remained connected for 12 sampled wind phases, counting the full geometry of the cutouts, not the visible alpha mask.
3. Trunk tests per level: 36 horizontal slices between .38 and 1.78 m intersect the proposed envelope. Sixty-four analytical player contact checks at the sum of capsule radii ±1 cm. CPU-only clearance, not live physics. Slope checks at −18°, −9°, 0°, +9°, +18° preserve the ground runs without flipped faces. On the actual 18° twin-bank Blender stand, 630 downward guide/contact rays agree with the ground within .000001 m across 12 placements and all three LODs.
4. Two metres clear route width, plus a reserved 2 m strip on each side. With the full wind allowance, minimum gap to route and doorway 2.48021 m, ladder pad 1.59737 m, other crown 2.03541 m. The fixtures reserve space only. A continuous 26.4 m swept-box test encloses a 1.80 m / .32 m-radius player and a .075 m eye sphere at 1.62 m for three lateral positions. The stills are a neutral, mixed-LOD demonstration, not an engine walkthrough or suggested transition distances. The first overview reused the eye camera; an explicit orthographic reset fixed the supplied overview.
5. Conservative sky test: 53 × 3 path points at two heights and four directions, 1,272 rays. All 318 vertical rays clear. Of 159 samples towards the warm key, 106 remain open at ground level and 124 at eye height. Every triangle counts as opaque including spray cutouts. This measures static geometry, not indirect light, ambient occlusion, time-of-day coverage or native shadow quality.
6. Four-direction projected area ratios far/near: 95–106% cypress and 84–95% snag. The snag's lowest overlap is .608 because sparse twigs vanish and distant forks straighten. The medium cypress has more angular clumps. Use crossfades, test alpha aliasing and silhouette at distance. CORE reviews native Unity/URP materials and import, trunk-only response, foliage wind and shadows, camera clearance, local surface fit, LOD transitions and Mac performance. No native approval claimed.

## Rebuild in a working copy
After extracting the ZIP, use `sha256sum -c SHA256SUMS.txt` before editing. Run from the package root in a fresh copy. Python 3.12, NumPy, SciPy, Pillow and Blender 4.3.2. The package stores renders as JPEGs, while the scripts render PNG intermediates.

```bash
python3 Source/paint.py
python3 Source/build.py TRE-03 TRE-12
python3 Source/test_geometry.py
python3 Source/capsule.py
python3 Source/bank.py
python3 Source/silhouette.py TRE-03 TRE-12
python3 Source/repeat.py
b() { blender -b --factory-startup -t 2 --python-exit-code 1 -P "Source/${1}.py" -- "${@:2}"; }
b orientation
b contact
b wind
SAMPLES=18 RES=1160 b inspect_blender TRE-03 TRE-12
b check_sources TRE-03 TRE-12
b inspect_uv
SAMPLES=14 RES=960 b rear TRE-03 TRE-12
b surface_check
SAMPLES=12 RES=1100 b field cross trail margin root
SAMPLES=9 RES=744 b field walk
python3 Source/plates.py
python3 Source/boards.py angles hero lod mat wind walk
```
