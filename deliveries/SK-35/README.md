# Two layers of Cloudwood
**SK-35 · Batch 06 · Fern · v001**. Two independent C5 source assets for CORE. The alternating trees are an isolated comparison of height, roots and circulation, not a Heart Tree replacement or a proposed world layout. Instancing, cones, nuts, scale mannequins and LODs add no asset count.

| ID | GLB XYZ, m | Triangles near / middle / far | Standing capsule, GLB frame |
| --- | --- | --- | --- |
| TRE-04 • Silver fir | 5 × 14 × 5 | 4,990 / 996 / 160 | r .35, h 3.96, centre (0,1.98,0) |
| TRE-08 • Hazel | 4 × 5 × 4 | 4,738 / 984 / 160 | r .35, h 2.29, centre (0,1.145,0) |

[Pair](Preview/SK-35_Showcase.jpg) · [Four directions](Preview/FourViews.jpg) · [LODs](Preview/LODs.jpg) · [Materials](Preview/Pigments.jpg) · [Fir wire](Preview/TRE-04_wire.jpg) · [Hazel wire](Preview/TRE-08_wire.jpg) · [Scale](Preview/C5_Eye.jpg) · [Overview](Preview/C5_Transect.jpg) · [Lower branches](Preview/C5_Root.jpg) · [Hazel detail](Preview/C5_Margin.jpg) · [Cones](Preview/C5_Cones.jpg) · [Roots](Preview/C5_Feet.jpg) · [Approach](Preview/Walk.jpg) · [Wind and clearance](Preview/GroundWind.jpg).

### Distinct silhouettes
- **Silver fir.** Sheet-11's pointed crown and hanging ochre cones guided the silhouette. Seven spreading roots under a slightly bent shaft. The near level has 60 woody arms in ten irregular tiers, with swept upper sprays, folded side fans and twelve individually modeled cones. The first draft left repetitive gaps between levels. I varied the whorl heights and planted 27 sheltered inner shoots on the trunk. The distant level retains individual tilted boughs rather than a single cone.
- **Hazel.** Family-12, the umbrella form on Sheet-11 and the broad, warmly lit foliage in the two Cloudwood paintings inform a short multi-leader tree with a high gap between the left and right crowns. Eight stems branch into 24 rosettes. Curled fans of serrated, veined leaves open over seven pairs of nuts at LOD0. The first pass was too sparse. I enlarged the rosettes and curled the leaders, then used a separate, denser leaf atlas at distance. The far level still has eight real arms but drops thin twigs and fruit.
- **Material.** All geometry and textures original; no painted reference pixels sampled. sRGB base colour × linear COLOR_0. MAT-17 #497740 smoothness .19 for leaves; MAT-20 #67513a smoothness .18 for woody forms and warm shell accents. Metal 0. Keep herring, fan and farleaf two-sided, alpha clipped at .43. Other materials opaque. Median UV0 density per material is ≥300 px/m (256 target); cap faces deliberately oversample. Atlas area above cutoff changes by at most .81 percentage points from 1× to 8× box reductions. Preserve alpha coverage in the native mip chain and check backface shading.

### Import and placement
1. Open Source/*.blend, with LOD0 visible and the other two editable meshes hidden, or import each corresponding Models/*.glb. Units metres; GLB baked +Y up from Blender (X,Z,−Y). Preserve identity transformations, tangent signs, winding, normals and ground-centred origin; convert handedness only once. Embedded PNGs match the seven mirrored maps. No Draco dependency.
2. UV0 intentionally repeats. TEXCOORD_1.x is wind weight, .y phase. Preserve or move this channel before lightmap generation; allow for a V flip in the DCC. Dry probe: horizontal offset = .085 × weight × sin(2π × (phase + cycle)) m. Trunk and ground rigid. No animation, lightmap unwrap or live wind shader supplied.
3. The flat root plane remains in production GLBs. In the demonstration only, feet follow the bank tangent up to .30 m, fading smoothly to upright by 1.25 m. See Source/bank.py. Do not lean the whole tree into the slope. Re-evaluate normals and foot fit at actual placements. No edits to shared terrain.
4. Use one vertical trunk-only capsule across levels; recipes in node extras and Tests/capsules.json. This is not a Unity component or an aircraft barrier. Root flares, lateral wood, needles and fruit intentionally extend beyond the trunk. Keep the play route outside these forms rather than blocking the full canopy. For a 1.8 m tall, .32 m radius player on flat ground, allow more than **3.015 m** centre-to-fir and **2.520 m** centre-to-hazel to avoid any visual intersection under the tested wind amplitude. These are conservative outer bounds, not the trunk collider radii. Tests/approach.json clips full triangles to body and eye heights and includes directional bounds.
5. CORE owns final fit, trunk response, Unity URP import and shader, crossfades, camera and airship clearance, shadows, terrain and Mac performance. No native or site acceptance claimed.

### Measured evidence
- Six clean Blender 4.3.2 imports and two packed master reopens. Matches for 36,084 corner signatures (position, UV0 and UV1, quantum .00001); Blender's 8-bit colour import differs from linear GLB by at most .00446. A separate procedural run reproduced all six GLBs, seven maps and two test files byte-for-byte.
- No zero-area faces, backward mean normals or unpaired opaque edges after .000001 m positional welding. Branch segments intersect intentionally; these are not watertight boolean unions. Contact-graph checks in 12 sampled wind phases: all 288/152/61 fir parts and 242/231/41 hazel parts remain connected. Cutouts count as whole triangles, not visible alpha. Root displacement stayed zero through 24 dry wind phases. Each level also passed 36 trunk section checks and 64 radial approach checks at the proposed contact boundary.
- Signed slopes at −18°, −9°, 0°, +9° and +18° retain contact with no flipped triangles. The 37.6 m stand has 12 placements at 18°. All 472 downward contact and origin rays agreed with the ground within .00000027 m. Accounting for maximum sway, nearest gaps are 2.80492 m to the route, 2.88387 m to the door reserve, 2.05957 m to the ladder reserve and 1.23721 m between crowns. These are space reservations only.
- A 2 m path and additional 2 m buffer either side stay clear. Continuous bounding boxes enclosing body and .075 m eye sphere (height 1.62 m) swept 36.4 m at three offsets; all six clear. Three stills document the same stand, not an engine walk. 1,752 static directional rays; all 438 vertical probes clear. The warm key reaches 155/219 ground samples and 168/219 eye samples with every triangle treated as opaque. This does not measure illumination or native shadows.
- Four directional projected area ratios far/near: .946–.959 fir and .885–1.001 hazel. The first enlarged hazel lost 26% of its side silhouette. The current far atlas and tuned arm-plane angles reduce the loss to 11.47%. Its weakest intersection-over-union remains .660 as angular twigs replace curved ones. Fade before distant levels and check the player view in motion.

### Rebuild
Check the extracted ZIP first with `sha256sum -c SHA256SUMS.txt`. Use a fresh working copy, Python 3.12, NumPy, SciPy, Pillow and Blender 4.3.2. PNG intermediates become JPEGs at packaging.

```bash
python3 Source/paint.py
python3 Source/build.py TRE-04 TRE-08
python3 Source/test_geometry.py
python3 Source/capsule.py
python3 Source/approach.py
python3 Source/bank.py
python3 Source/silhouette.py TRE-04 TRE-08
python3 Source/repeat.py
b() { blender -b --factory-startup -t 2 --python-exit-code 1 -P "Source/${1}.py" -- "${@:2}"; }
b orientation
b contact
b wind
SAMPLES=23 RES=1290 b inspect_blender TRE-04
SAMPLES=13 RES=846 b inspect_blender TRE-08
b check_sources TRE-04 TRE-08
b inspect_uv
SAMPLES=15 RES=990 b rear TRE-04
SAMPLES=10 RES=670 b rear TRE-08
b surface_check
SAMPLES=10 RES=1000 b field cross root margin
SAMPLES=17 RES=1010 b field trail
SAMPLES=14 RES=840 b field cones feet
SAMPLES=6 b field walk
python3 Source/plates.py
python3 Source/boards.py angles hero lod mat wind walk
```
