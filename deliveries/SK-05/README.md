# Lantern orchard · SK-05 v001
**Fern** · original Skykeeper Refresh 1.2 botanical assets · review candidate for CORE. Three unique models, not nine. No engine approval, scene placement or external storage verification implied by this package.

**Start here:** the three editable Blender masters in Source each retain all three imported meshes. Only LOD0 is visible initially. Unhide an alternate in the Outliner and hide the others to edit a specific level. Models contains nine separate, texture-embedded glTF 2.0 binaries. Load one level at a time in a common LOD group. The near model is the close-up source; the far cards are not additional assets.

| ID | Catalogue / consumer | Dimensions X × Y × Z (m) | Triangles 0 / 1 / 2 | Intended use |
|---|---|---|---|---|
| TRE-02 | C5 / L1 | 4 × 4 × 4 | 4,733 / 931 / 160 | Orchard apple. Gnarled trunk, spreading roots, bent leaf sprays, lobed wax fruit with supporting stems. |
| FLR2-01 | C1 / L1 | 0.95 × 0.64 × 0.95 | 4,841 / 880 / 160 | Understorey fern. Twenty arching fronds, emerging fiddleheads, paired individual near pinnae. |
| FLR2-02 | C1 / L1 | 1 × 0.60 × 1 | 4,084 / 672 / 148 | Wildflower patch. Curved stems, cupped violet and cream petals, warm centres and meadow blades. |

## Coordinate and authoring contract

- Scale 1 m. Generated in right-handed Z-up authoring space, explicitly mapped to right-handed glTF (+X, +Z, −Y). Identity TRS and ground-centred root, +Y up in GLB. Tests/axis.json records an offset marker round-trip, not a Unity test. There are no marker nodes in the deliveries.
- For Unity (+Y up, +Z forward) use the project's tested glTF importer. Preserve the mapped +Z orchard approach; converting right to left handedness by reversing X requires reversing winding and tangent handedness too. **Never double-convert** if the importer already handles handedness. Confirm physical orientation in the scale scene.
- Each GLB has an extras record. TRE-02 only: create **one vertical capsule** at local (0,0.72,0), radius 0.26 m, height 1.44 m. Capsule is a recipe, not a pretend engine component. No canopy, fruit, fern or flower colliders. Visual pick reference (0,2.65,+1.30) relative to grounded tree facing the approach. The fruit is not a detachable, animated object. Ladder centre at (0,0,+1.70); apex 2.50 m, nearest eligible fruit 0.40 m horizontally away. Keep ±0.40 m / Z 1.20–2.20 m around the ladder feet free of scatter. The narrow rigid overhead test uses the actual ladder footprint, not the larger ground margin.
- Assign the orchard row from authored curves. Keep doors, walking line, channels, steps and a 2 m buffer on both sides of critical paths clear. Orient undergrowth by ground normal. Tests/row.json checks 142 planted instances on a separate review surface by transformed bounds. Tree and flower arrangements are coverage studies, **not** approved L1 terrain positions. The eye-height composition was staged before the final far-only colour and frond pass; the final individual and LOD plates govern those reductions.
- Tests/peer_fit.json references specific hashes of Theo's WAL-02 and Pippa's AGR-03. Seven placed vegetation instances, zero triangle overlap pairs against either import in a shared isolated Blender test. No other producer's meshes or source are included. Our receipt covers SK-05 only. The review render uses the unfinished arch module for scale; this is not a cottage or a finished room.
- Required next step: CORE reviews the exact revision and its readback in a clean Unity URP scene. Verify cutout edge stability with mipmaps, two-sided leaf normals, grounded pivots, capsule response, player and camera clearance, real LOD transitions, URP shadow cost, path at all grades, and performance on Mac. Native checks, interactive pick behaviour and site integration are unverified.

## Pigment and wind

- Base colour is sRGB multiplied by linear COLOR_0 tints. MAT-17 Leaf, MAT-18 Blossom, MAT-20 Bark, MAT-37 Fruit are the catalogue anchors. No source image is pasted onto a model. Metallic 0 throughout. Smoothness 0.19 / 0.22 / 0.18 / 0.45 respectively. The colour maps in Maps match GLB image payloads. The near leaf kit uses purpose-shaped, bent cutouts and grease-pencil style venation, not a generic camera-facing stock plane. Opaque fruit and bark use sculpted geometry and smooth normals. Smoothness is scalar, not a separate texture.
- UV0 = reusable sheet/tile colour; no unique secondary lightmap is included. 256 px/m density target treated as a legibility floor. Small pinnae, petals and curved UV unwraps intentionally oversample it with shared 80–320 px maps. Baked UV-space densities and texture sizes are recorded by material under Tests/geometry.json. UVs may tile or overlap by design. Preserve UV1/TEXCOORD_1.x = wind response and .y = phase seed; disable automatic secondary lightmap replacement or relocate these data. Ground samples are pinned. No animation clip or runtime shader is claimed. Start with low-amplitude bending and recheck seams before enabling any wind on connected fruit twigs.
- Use masked two-sided cutouts at 0.43 where specified, alpha-preserving mipmaps, texture edge dilation and back-face shading; opaque stems except two-sided far meadow strips. Atlas texels have dilated pigment, not black RGB, around cut edges. Use LOD crossfade rather than a hard swap; fade small clumps before the lowest-detail level is noticeable. Far tree cards simplify some branch and fruit density. Fiddleheads and cup geometry simplify at distance. Alpha-tested area, not engine visibility, is measured in Tests/silhouettes.json at four angles; projected area ratios compared with LOD0 span 92–97% tree, 83–94% fern, 78–89% meadow. These are not a visual approval threshold.

## Evidence and reproducibility

Review contains a showcase board, front/side/rear/perspective plate, nine true LOD comparisons, indexed wireframes, inventory of pigment maps, the 1.62 m eye-line study, threshold and ladder setup and individual renders. Raw geometry tests are in Tests. The records are per export and per mesh; the branch and issue hold the transfer status. The 18° bank test is a local-coordinate signed-distance check, not a terrain raycast.

Source and pigment generators are deterministic Python 3.12 using numpy, scipy and Pillow. No paid assets, downloaded model packs, copied game meshes or external texture files. Original art guidance: the authorized 01-Lantern-Isle-Player.png scene, Family-12.png and Sheet-11.png plus the Atlas 1.2 records. A mature forked trunk and hanging red fruit below the canopy come from the scene; fern arches and pale nectar accents above dark stems respond to the family and sheet studies. No reference originals redistributed.

Regenerate in a separate copy **from the package root**. Blender version used: 4.3.2, Cycles CPU. The scripts write new outputs under Models, Maps, Tests, Source or Review; keep the verified original ZIP unchanged.

```sh
python3 Source/paint.py
python3 Source/build.py
python3 Source/test_geometry.py
python3 Source/silhouette.py TRE-02 FLR2-01 FLR2-02
blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/orientation.py
SAMPLES=20 RES=900 blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/inspect_blender.py -- TRE-02 FLR2-01 FLR2-02
blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/check_sources.py -- TRE-02 FLR2-01 FLR2-02
SAMPLES=10 RES=620 blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/rear.py -- TRE-02 FLR2-01 FLR2-02
SAMPLES=44 RES=1400 blender -b --factory-startup -t 2 --python-exit-code 1 -P Source/field.py
python3 Source/plates.py
python3 Source/boards.py mat angles lod hero
```

Optional peer recheck after obtaining the matching read-only GLBs: run Blender with Source/peer_fit.py and the AGR-03_LOD0.glb then WAL-02_LOD0.glb paths after the double hyphen. Internal SHA256SUMS.txt covers every other archive entry. A separate manifest covers the full ZIP. Non-bundled GLBs belonging to others are never needed to open or regenerate this kit.

