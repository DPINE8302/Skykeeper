# The garden wall
**Fern · SK-41 · Batch 07 · v001**. Two independent Cloudwood C1 candidates. The three masonry bays, sloped planters, paths and scale mannequin are comparison fixtures only. No shared façade, door asset, terrain, map or site changed.

| Plant | XYZ glTF, m | Triangles near / mid / far | Stem to wall |
| --- | --- | --- | --- |
| FLR2-07 · Ivy curtain | 2 × 3 × .35 | 4,670 / 994 / 156 | .083 m |
| FLR2-08 · Wisteria | 3 × 3 × 1 | 4,092 / 890 / 156 | .156 m |

[Showcase](Preview/SK-41_Showcase.jpg) · [Four directions](Preview/FourViews.jpg) · [LODs](Preview/LODs.jpg) · [Pigments](Preview/Pigments.jpg) · [Ivy wire](Preview/FLR2-07_wire.jpg) · [Wisteria wire](Preview/FLR2-08_wire.jpg) · [Scale](Preview/C1_Eye.jpg) · [Overview](Preview/C1_Transect.jpg) · [Ivy detail](Preview/C1_Root.jpg) · [Wisteria detail](Preview/C1_Margin.jpg) · [Walk](Preview/Walk.jpg) · [Wind & mounting](Preview/GroundWind.jpg).

### Design and materials
- **Ivy.** The Sheet-11 silhouette, Family-12 growth study and cloud-lit player painting suggested little windows of sunlight between dense leaves. Twelve independent hanging runners, shaped lobes, painted veins and juvenile shoots returning up an irregular, fluted vine. At LOD0, 268 folded leaves catch the light. The mid level keeps all hanging runners but flattens each blade. I added short secondary leaves under the middle crown where gaps were too large.
- **Wisteria.** The leader reaches right from the planted stem. Three young canes twine up it and fork under a double shelf of pinnate foliage. Nineteen racemes combine crossed tapered sprays and, close up, 152 separate flower forms. The first import had blunt upright ends. I reversed the flower-strip sampling, tapered the petals and shifted the lower blossom colour toward lilac. The mid level restores all three twisting canes, keeps the bell and leaf silhouettes, and removes individual blossoms.
- **Distance.** At 156 triangles each, both retain a real trunk, three solid wall pads and a 6 × 6 folded cutout generated from each near mesh and its painted texture. The two far sheets are not interchangeable. They deliberately trade side depth for frontal detail. Their files retain maps for standalone review; deduplicate shared maps at integration.
- **Colour.** Original geometry and eight original pigment maps. sRGB base colour × linear COLOR_0, metal zero. Catalogue anchors MAT-17 #497740 smoothness .19, MAT-18 #a77ab3 .22, MAT-20 #67513a .18. Bark and attachment pads opaque; other surfaces two-sided alpha clipped at .43. UV0 repeats intentionally. Minimum material median 360 px/m exceeds the 256 target; caps deliberately oversample. At 8× box reduction, maximum cutout area change is 1.60 percentage points. Preserve alpha coverage through native mips, and check underside light.

### Import and fit
1. Open either packed Source/*.blend. Each contains only the three editable LOD meshes, level 0 visible. For import use Models/*.glb singly with normals, tangents, both UV sets and linear vertex colour. One metre per unit. Blender (X,Y,Z) maps to glTF (X,Z,−Y); +Z faces out from the wall, +Y up. Origins are planted stems, **not** box centres. Unity handedness conversion belongs in one importer only.
2. Keep the ground pivot at grade, the wall vertical and the offsets in the table. Three pad centres near heights .50, 1.50 and 2.50 m per mesh are in node extras and Tests/banks.json. Allow **continuous** .06 m high mortar bands, not drilled point sockets. The whole rear of each pad touches a band; its centre can slide horizontally by up to .02077 m across LODs. No plant colliders. Rely on the actual wall, not a vegetation box, to block passage. Keep branches out of door and window openings.
3. The flat production file is not tipped with the hill. For slopes perpendicular to this wall, adjust only the base in a placed copy. In Blender space: add local Y × tan(slope) × clamp((.445 − Z)/.325,0,1) to Z. Recompute tangents/normals as needed. Signed grades tested: −18°, −9°, 0°, +9°, +18°. No triangle flips; all six files retained ground contact and fixed pads. This is not a free-form surface solver.
4. TEXCOORD_1.x = wind weight, .y = phase. Preserve before any native lightmap generation; account for DCC V flip. Probe horizontal motion exactly along the wall: ΔX = .045 × weight × sin(2π × (phase + cycle)) metres. No shader or baked animation. Maintain the same wind direction and check life-size fades. Do not displace along the wall normal.
5. CORE owns URP, crossfades, off-axis transitions, wind, shadows, lightmap strategy, actual façade and terrain fit, collision and Mac performance. No Unity approval or in-world result claimed.

### Measured evidence
- Six fresh imports in Blender 4.3.2, two packed master reopens and 32,874 matching position/UV0/UV1 corner signatures at .00001 precision. Largest imported linear colour discrepancy .004468 (rounded up, 8-bit sRGB conversion). Procedural regeneration reproduced the six GLBs, eight maps and two QA reports byte for byte.
- No zero-area faces, reversed mean normals or unpaired welded opaque edges at .000001 m precision. Separate overlapping growth parts, not a boolean union. In 12 sampled wind phases the complete triangle contact graph kept 126/213/5 ivy and 37/125/5 wisteria surface parts connected. This graph does not evaluate visible alpha. The ground and mortar pads have zero weight.
- Three neutral bays (centre near at 18°, left mid at 9°, right far at 0°). Six installed plants. 166 root-plane contacts within .000000037 m and 180 grout samples within .000000002 m by Blender ray cast. Nine openings, each checked with a 13 × 13 grid 5 mm inside its edges: 1,521 clear rays treating all cutout faces as opaque. See Tests/contacts.json.
- Minimum gaps, accounting for full sway: 2.457 m to the 2 m path, 2.707 m to the 1.50 × 2.40 m opening and .357 m to the 1.20 × 1.20 m windows. A 1.80 m tall, .32 m radius player and a .075 m radius eye at height 1.62 m have 18 clear swept-box intervals of 10 m (three offsets × two gauges × three bays). Door-jamb margin at the outermost body offset: .08 m. The three stills are Blender views, not an engine walkthrough.
- Frontal alpha area ratios at mid/far versus near: ivy .9675/.9996, wisteria .9569/.9998. Area is **not** silhouette agreement. At 90° the far-level intersection-over-union falls to .5371/.5588. Keep near or mid levels for close parallel travel and fade to far only when small on screen. All five directions in Tests/silhouettes.json.

### Rebuild
First check the unmodified extracted ZIP with `sha256sum -c SHA256SUMS.txt`. Use a fresh working copy with Python 3.12, NumPy, SciPy, Pillow and Blender 4.3.2. Packaging stores PNG render intermediates as JPEGs. Review-only rig regeneration does not save a world file.

```bash
python3 Source/paint.py
python3 Source/build.py FLR2-07 FLR2-08
python3 Source/test_geometry.py
python3 Source/bank.py
python3 Source/silhouette.py FLR2-07 FLR2-08
python3 Source/repeat.py
b() { blender -b --factory-startup -t 2 --python-exit-code 1 -P "Source/${1}.py" -- "${@:2}"; }
b orientation
b contact
b wind
SAMPLES=14 RES=888 b inspect_blender FLR2-07 FLR2-08
b check_sources FLR2-07 FLR2-08
b inspect_uv
SAMPLES=10 RES=694 b rear FLR2-07 FLR2-08
SAMPLES=15 RES=1100 b field CHECK trail margin root plan walk
python3 Source/plates.py
python3 Source/boards.py angles hero lod mat wind walk
```
