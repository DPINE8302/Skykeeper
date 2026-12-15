# Cloudwood · Moss trail, C1
**SK-11 v001 · Fern · Batch 02.** Two original models for CORE to evaluate. Never count reductions, posed copies, rulers or proof geometry as additional assets. No Unity play test, Mac performance, runtime implementation, terrain edits or approval implied.

| Catalogue ID | Dimensions X × Y × Z (metres) | Triangles LOD0 / LOD1 / LOD2 | Material |
| --- | --- | --- | --- |
| FLR2-03 · Bramble | 2.00 × 1.00 × 1.00 | 4,922 / 980 / 160 | MAT-17 Leaf |
| FLR2-04 · Moss cushion | 0.60 × 0.15 × 0.50 | 4,132 / 726 / 160 | MAT-19 Moss |

## Use
Open either editable .blend in Source. LOD0 is visible. Its two alternate meshes are hidden, not deleted. The six texture-embedded .glb files in Models are separate glTF 2.0 levels with identity transforms. Group the three levels of each commissioned ID at the **same ground origin**. Models are static render meshes, not prefabs. No fruit interaction, animation clips, standalone collider or automatic scatter is supplied. The Atlas foliage contract reserves physical trunk colliders for trees only. No new dependencies or changes to other branches.

- **Coordinates:** 1 unit = 1 m. Authoring uses Z up; GLB mapping is (X, Z, −Y), right-handed, +Y up. Test a single handedness conversion through the actual Unity importer; avoid a manual second mirror. Preserve normals, tangent sign and winding. Orient each asset to the local surface normal and face local GLB +Z downhill. A checked test marker never appears in any model.
- **Bramble:** ten long canes arch outwards, with short recurved spines, serrated compound leaves, a fringe of runners, cream flowers and dark hanging fruit. Near foliage is folded; mid foliage substitutes bent multi-leaf sprays. Distant foliage uses a 1,024² alpha atlas projected directly from each original LOD0 cane at two angles with vertex tint baked. The 20 cards are shaped, not camera-facing. This choice raised the lowest four-view silhouette overlap from approximately 0.55 to 0.68 and reduced the far model to one material. Card transparency and shadow cost still need camera review. Use mipmaps preserving alpha coverage; crossfade before card changes are apparent.
- **Moss:** an asymmetric continuous bed, dim damp gaps, downhill feather sprays and clusters of amber sporophytes. No motion on the bed itself. Four tall far stems preserve the apparent mound height rather than letting the bed swell on reduction. Allow a slight artist-adjusted embed only after checking local ground undulation.
- **Surface:** metal 0, smoothness .19 leaf / .14 moss. Use sRGB base-colour maps times linear COLOR_0; UV0 repeats or shares cutouts. MAT-17 #497740 and MAT-19 #607338 are palette anchors, not single flat swatches. Pigment is extended under the transparent rim; use two-sided alpha test .43 for cutouts. Honour double-sided far strips. Median density by material in Tests/geometry.json; small shapes deliberately oversample the catalogue 256 px/m legibility goal. The plant kit uses ten hand-directed procedural PNGs, not licensed stock.
- **Wind:** TEXCOORD_1.x = bend weight, .y = phase. Preserve them, or move before generating lightmap UVs. No lightmap unwrap. Texture V may be flipped by the receiving DCC. Tests/corners.json checks both UV sets with that conversion. For the offline dry run only: lateral displacement = amplitude × weight × sin(2π × (phase + time / period)). Amplitudes .035 m bramble and .012 m moss. Ground contacts pinned. No animation or shader is claimed. Validate tiny flower attachments and bending seams in motion before enabling.

## Evidence and defects resolved
- [Showcase](Review/SK-11_Showcase.jpg), [angles](Review/FourViews.jpg), [reductions](Review/LODs.jpg), [materials](Review/Pigments.jpg), [root/wind](Review/GroundWind.jpg), [bramble wire](Review/FLR2-03_wire.jpg), [moss wire](Review/FLR2-04_wire.jpg), [eye](Review/C1_Eye.jpg), [scale](Review/C1_Transect.jpg) and [margin](Review/C1_Margin.jpg).
- Route study: 60 instances at an 18° bank. White lines bound the 2 m walking lane, dashed amber lines mark its additional 2 m side setbacks. The mannequin is a 1.80 m scale aid; amber ruler stripe and camera height are 1.62 m. Door and ladder are **reserved envelopes**, not other workers' assets. Conservative wind-padded minima: route and door 2.0893 m, ladder 1.11802 m. Local guide layout only, not an approved scene. CPU checks cover 0°, 9°, 18° and 27° normals, and 24 phases. Foliage approximates a local tangent plane, not a ray-deformed bed on rough terrain.
- An extra Blender contact test exposed an unused Euler setting in the first stand render. Explicit rotation mode and a longer bank fixed the test fixture. **Only the revised proof images are bundled**. The final surface pass cast 4,124 downward rays at source origins and ground vertices on the exact two slope meshes; maximum absolute height error < 0.000001 m. Recorded in Tests/raycasts.json.
- Six independent mesh imports in Blender 4.3.2, both editable files reopened, every packed PNG matched its source bytes. 33,240 loop signatures matched positions and UV0 / UV1 at 0.00001 quantization. Geometry tests check positive areas, UV area, winding relative to mean normals, tangent orthogonality and the 5k / 1k / 160 limits. Projected areas account for alpha clipping from four directions: far/near 87–91% bramble and 98–102% moss. They do not predict runtime aliasing. A clean procedural rebuild reproduced the six GLBs, ten maps and two test reports byte-for-byte after fixing an unfrozen berry pigment sequence.
- CORE reviews URP mips, translucency, two-sided shading, crossfades, overdraw, ground contact on actual terrain, player/camera clearance and Mac performance. No final placements. Treat high-density bramble LOD0 draw calls and layered moss overdraw as performance risks.

## Reproduce in a copy
Source Python 3.12 uses NumPy, SciPy and Pillow; Blender CLI uses its own runtime. Run these **from the package root** in a separate directory. Rendering writes PNGs; the archive stores review JPEGs. The seed and the berry shade order are in Source/paint.py. The LOD2 cane atlas is generated by Source/cane_atlas.py during the bramble build. Use this exact model first, not the alternate reduction function retained for study.

```sh
python3 Source/paint.py
python3 Source/build.py FLR2-03 FLR2-04
python3 Source/test_geometry.py
python3 Source/bank.py
python3 Source/repeat.py
python3 Source/silhouette.py FLR2-03 FLR2-04
blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/orientation.py
SAMPLES=20 RES=920 blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/inspect_blender.py -- FLR2-03 FLR2-04
blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/check_sources.py -- FLR2-03 FLR2-04
blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/inspect_uv.py
SAMPLES=12 RES=680 blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/rear.py -- FLR2-03 FLR2-04
blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/surface_check.py --
SAMPLES=16 RES=1140 blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/field.py -- cross trail margin
python3 Source/plates.py
python3 Source/boards.py hero mat angles lod
python3 Source/diagnostic.py
```

References studied: authorized Atlas at 2f31fcb594b84e46dde4944a71524c92b0061c56, stone and vegetation Sheet-11, Family-12, 03-Cloudwood-Player and 03-Cloudwood-Overview. The pale flowers, layered path-edge leaves and downhill moss read from those originals. No supplied image is redistributed or pasted on a model. Shared original SK-05 export and QA routines adapted, no SK-05 production models included. SHA256SUMS.txt covers every other member; external receipt covers the whole archive.
