# Cloudwood • slope-side grain and exposed roots
**SK-17 v001 · Batch 03 · Fern · C1 Moss trail.** Two independent render assets for CORE. The proof stand is not a proposed world layout. Nothing is placed, merged or approved in Unity. No engine code, prefabs, motion clips, physical colliders or terrain edits.

| Atlas ID | Size X × Y × Z (m) | Triangles near / mid / far | Pigment |
| --- | --- | --- | --- |
| FLR2-09 • Golden grass | 1 × 0.85 × 1 | 5,000 / 940 / 160 | MAT-16 Turf |
| FLR2-12 • Root mat | 3 × 0.40 × 2 | 4,964 / 988 / 160 | MAT-20 Bark |

## Model notes
The grain sprigs at lower right on Sheet-11 informed the light, curved heads. The spreading fork in Family-12 row three, the Cloudwood player approach and the overhead forest study informed the heavy, interrupted root shapes. All pigments and geometry were authored for this brief. No image crops, external textures, borrowed meshes or bramble/moss re-skins.

- **Golden grass:** bent seed heads on 60 different stem paths and a skirt of 290 blades. Near heads use two crossing segmented planes. Mid retains 40 stems and one plane per head. At long range a single 1,024² atlas is projected from ten groups in the actual near model. Its twenty cards are fixed in model space. The 0.43 mask threshold, two-sided shading, mip alpha coverage and transition distances matter: an early switch can turn the wheat into visible overlapping planes.
- **Root mat:** five broad gestures lead into narrower forks and tapering return tips, with raised bridges between contact runs and five small calluses. Long pigment fissures follow the growth; the caps use transverse grain. These surfaces intentionally interpenetrate rather than forming a single watertight union. At near distance 25 roots touch down, with five attached scars. Preserve the level runs when adapting to local terrain. Do not stretch the model into a terrain tile.
- **Delivery:** each Source/*.blend opens with LOD0 visible and the two alternatives hidden. All PNGs packed. Models/*.glb are glTF 2.0 with embedded maps, one mesh per file. Restore all three levels of the same ID at the same origin, 1 unit = 1 metre, identity TRS. Authoring is Z up. GLB uses (X,Z,−Y), +Y up. Use the importer's own handedness conversion once. Preserve normals, winding and tangent sign. Root pivot is at the local ground plane, not the mass centre. Align +Y to the slope and +Z downslope. Do not place either within a playable path: the 40 cm mat has **no collision by design** under the foliage contract. Reserve walk, landing and interaction zones before dressing.
- **Surfaces:** multiply the sRGB texture by linear COLOR_0. MAT-16 #7c934b (roughness .87), MAT-20 #67513a (.82); metal 0. Anchors are not flat paint. Two-sided cutouts only on grass. Use supplied smooth normals on opaque bark. UV0 for overlapping/repeating pigment, not lightmaps. UV1.x is wind response; UV1.y is phase. No lightmap unwrap. Preserve or relocate wind data before generating secondary UVs. Account for DCC V inversion. The reference check uses 0.057 m × weight × sin(2π × (phase + time / period)) lateral travel on grass. Keep the root mat static. No runtime wind implementation supplied.

## Review
[Showcase](Preview/SK-17_Showcase.jpg) · [Four views](Preview/FourViews.jpg) · [Levels](Preview/LODs.jpg) · [Materials](Preview/Pigments.jpg) · [Grass wire](Preview/FLR2-09_wire.jpg) · [Root wire](Preview/FLR2-12_wire.jpg) · [Stand](Preview/C1_Transect.jpg) · [Player eye](Preview/C1_Eye.jpg) · [Margin](Preview/C1_Margin.jpg) · [Wind and ground](Preview/GroundWind.jpg).

- Six fresh Blender 4.3.2 imports and two reopened sources. Packed images matched source PNG bytes. All 36,636 corner signatures matched GLB position, UV0 and UV1 after axis and V conversion at 0.00001 quantization. Tests/geometry.json records positive areas, normal checks, tangent and UV results. Independent procedural regeneration reproduced 6 GLBs, 6 PNGs and 2 JSON reports byte-for-byte.
- Revised head bends after six mean-normal failures; no remaining reversals. Measured maximum ear/culm centre drift under 0.000001 m for 60 near and 40 mid sockets at 24 reference wind phases. Ground motion zero. The far model is a projection, not an attachment rig. The initial mat had a disconnected feeder and a low scar that held other roots above ground. Refit the feeder and scar, corrected the caps. After 1 μm position welding, zero unpaired or reversed edges and all 30 / 12 / 5 intersecting parts in a single connected network per level. Directly grounded 25 / 11 / 5. See Tests/profile.json.
- Neutral two-bank study, 24 instances over three levels. 6,120 actual Blender downward raycasts at model origins and ground contacts on the 18° meshes; maximum absolute height error under 0.000001 m. Additional plane-alignment math at 0°, 9°, 18° and 27°. White edges show a 2 m walking lane with an extra 2 m vegetation exclusion on each side. Reserved rectangles stand in for a doorway approach and ladder pad, not delivered models. Minimum measured wind-padded horizontal gap 2.13527 m from route/door and 1.22269 m from ladder envelope.
- A separate conservative sweep encloses a 1.80 m tall, radius .32 m capsule and a .075 m eye sphere at 1.62 m, each along the full 15.2 m run at x = −.64, 0 and +.64. Against transformed model bounds expanded by peak theoretical wind travel, lower bounds are 2.17527 m body and 2.42354 m eye clearance. This tests route exclusion, not native navigation.
- Alpha-aware projections in four directions give far/near area ratios of 1.05–1.09 grass and .83–.87 roots. Far roots lose thin feeder tips and grass consolidates; use crossfades. CORE still needs native Unity URP import, per-pixel normal and mip checks, overdraw and Mac budget, live motion and level transition review, actual terrain fit, player and camera testing. No site has been edited.

## Reproduce on a separate copy
Run from package root with Python 3.12, NumPy, SciPy, Pillow and Blender CLI. The scripts write PNG evidence; versioned archives store JPEG boards and renders. Blender commands use its bundled Python. To verify the delivered members first, use `sha256sum -c SHA256SUMS.txt`.

```sh
python3 Source/paint.py
python3 Source/build.py FLR2-09 FLR2-12
python3 Source/test_geometry.py
python3 Source/attachments.py
python3 Source/bank.py
python3 Source/traversal.py
python3 Source/repeat.py
python3 Source/silhouette.py FLR2-09 FLR2-12
blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/orientation.py
blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/root_contact.py
SAMPLES=15 RES=832 blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/inspect_blender.py -- FLR2-09 FLR2-12
blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/check_sources.py -- FLR2-09 FLR2-12
blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/inspect_uv.py
SAMPLES=12 RES=680 blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/rear.py -- FLR2-09 FLR2-12
blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/surface_check.py --
SAMPLES=12 RES=1050 blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/field.py -- cross trail margin
python3 Source/diagnostic.py
python3 Source/plates.py
python3 Source/boards.py angles hero lod mat
```
