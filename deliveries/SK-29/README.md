# At the water’s edge
**SK-29 · v001 · Fern · Batch 05**. Two original assets for CORE. The bank is an isolated measuring stand with repeated instances. It does not prescribe a connection between C5 and C1, a water system or a world placement. No repeats, reductions, scale guides or flower details count separately.

| ID | Atlas XYZ, metres | Triangles near / mid / far | Interaction |
| --- | --- | --- | --- |
| TRE-06 • Willow • C5 | 8 × 9 × 8 | 4,968 / 984 / 160 | One upright trunk capsule: R .56, H 3.62, centre (0,1.81,0) |
| FLR2-05 • Reed cluster • C1 | 1 × 1.6 × 1 | 4,864 / 998 / 160 | None; pinned stem bases |

[Showcase](Preview/SK-29_Showcase.jpg) · [Four directions](Preview/FourViews.jpg) · [Six LODs](Preview/LODs.jpg) · [Willow wire](Preview/TRE-06_wire.jpg) · [Reed wire](Preview/FLR2-05_wire.jpg) · [Pigments](Preview/Pigments.jpg) · [Transect](Preview/Bank_Transect.jpg) · [Scale](Preview/Bank_Eye.jpg) · [Roots](Preview/Bank_Root.jpg) · [Iris](Preview/Bank_Margin.jpg) · [Movement and aperture](Preview/GroundWind.jpg) · [Eye-level walk](Preview/Walk.jpg).

## A high arch and a low ribbon
Family-12's rust seed heads and yellow flowers, Sheet-11's drooping foliage, and the Cloudwood player and overview paintings informed the silhouettes. The willow opens under an arch of crooked leaders. Nine branches spread into eighteen masses, with 198 hanging locks and 72 little sprays at the shoulders in the near geometry. Eight sculpted buttresses keep the base broad. The reeds have ten individual cattails and 97 arching blades around a yellow iris. All mesh paths, applied pigments and masks are original. No sampled concept art or stock models.

Distant geometry uses projections of these same near meshes. In the willow, four shaped hanging projections join a 64-triangle modeled lower trunk. The reeds use ten offset pairs of anchored cutouts. No camera-facing code. Across four horizontal views the projected occupied areas far/near range from 1.014–1.041 for the willow and .999–1.090 for reeds. The medium willow loses fine drapes and becomes angular. The thinnest leaves in the medium reed yield a minimum silhouette overlap of .628; keep transitions small on screen, crossfade from near and inspect mip coverage in movement. These figures are static measurements, not runtime transition results.

## Integration notes
Open the two packed Source/*.blend masters for editable mesh levels. Each starts at LOD0 with the other levels hidden. Models/*.glb are six independent glTF 2.0 imports with embedded maps and no Draco compression. Preserve the ground-level root pivot, identity TRS, normals, tangent signs and winding. Units are metres. The Blender frame is Z up; GLB uses Y up by (X,Z,−Y). Apply the importer's handedness conversion only once.

- **Surface.** sRGB base map multiplied by linear COLOR_0. MAT-17 leaf anchor #497740 roughness .81, MAT-20 bark #67513a roughness .82, all metallic 0. Keep flag, iris, bundle, drape and far two-sided with cutout .43; stem, seed, frill and trunk opaque. UV0 repeats intentionally. Nine maps mirrored in Maps/. Measured material medians ≥315 px/m except distant willow projection at 254 px/m after gutters (256 target); small stems intentionally oversample. The 4096² far atlas is 64 MiB at uncompressed RGBA8 before mips. CORE should trial downsampling and compressed, coverage-preserving streaming before dense use.
- **Wind.** TEXCOORD_1.x weight, .y phase. Preserve or relocate before lightmap generation. Compensate for the V flip in Blender. Dry probe: horizontal offset = amplitude × weight × sin(2π × (phase + cycle)), amplitude .085 m willow and .065 m reeds. Trunk and ground rigid. Near/mid catkins, iris and their stem terminals share motion. No authored animation, wind shader or lightmap unwrap.
- **Ground.** Production feet are flat. The study alone fits willow feet to the local tangent plane to .39 m, with a cubic fade back to vertical by 1.66 m. Reeds align their base planes to the slope by rotation. Re-evaluate terrain heights and normals at placement, especially below long roots; do not rotate the whole tree onto the slope. Source/bank.py and Source/field.py describe this transient fit.
- **Interaction.** Node extras and Tests/capsules.json supply a trunk-only standing capsule recipe shared by the tree's three levels. Not an instantiated component or flight barrier. Keep players away from roots, lateral branches and overhead canopies with placement, not foliage collision. No rigid body required.

## Checks, corrections and remaining work
1. Fixed 19 backward mean normals in near reed bends and eight in medium with transported frames and an extra bend. Reattached a loose shoulder spray on the willow. No remaining zero-area triangles, backward mean normals, or unpaired/reversed opaque edges after positional welding. Separate pieces intentionally intersect; no boolean union. 324/104/5 tree parts and 122/60/20 reed parts connect to a planted surface in each of 12 sampled Blender deformation phases, counting whole cutout triangles. Twenty-four CPU phases show zero ground movement and no stem-terminal mismatch.
2. Six clean Blender 4.3.2 imports and two packed master reopens. 36,402 corner signatures of positions and two UV sets match to .00001 quantization after conversion. A rebuild in a new folder reproduced all six GLBs, nine maps and two audit files byte-for-byte.
3. Per tree level, 36 trunk slices intersect the proposed capsule and 64 radial checks test a .32 m-radius player. No native physics. Five signed slopes −18° through +18° preserved base contact without face reversals. On the 36 m stand with 18° banks, 2,923 downward contact/guide rays hit within .00000038 m over three tree and twelve reed placements. Every reed straddles the illustrative water plane: origins 7.84–49.56 mm below, with 2,496 crossing triangles. No wave motion, transparency, buoyancy or live shoreline tested.
4. The path is 2 m wide with a reserved 2 m vegetation strip on both sides. After full wind padding the minimum edge gaps are 2.91963 m to the path, 3.04734 m to the door reserve, 2.56493 m to the ladder reserve and 2.86116 m between crowns. The reserves are dimensions, not live fixtures. Separate continuous 34.4 m swept boxes enclosing player (.32 m radius, 1.8 m tall) and eye (1.62 m, .075 m radius) at three lateral offsets stayed clear.
5. Three lines × 69 stations. 207/207 forward eye rays and 170/207 lines to a water target at x=8.28 m clear of plants. The other 37 are screened by reeds. All 414 vertical rays among 1,656 directional probes stayed clear. These tests include whole cutout triangles, not the visual alpha mask; they exclude terrain and scale guides. Walk images are three stills taken on the same rig, not engine footage.
6. CORE owns actual placement and collision, URP import, texture residency, LOD and shadow transitions, wind, local water/terrain integration and Mac testing. No world edit, engine approval or performance claim.

## Rebuilding
After extraction, verify `sha256sum -c SHA256SUMS.txt` before edits. Run in a working copy from the package root. Python 3.12, NumPy, SciPy, Pillow and Blender 4.3.2. Review images are stored as JPEGs; the scripts render PNG intermediates.

```bash
python3 Source/paint.py
python3 Source/build.py TRE-06 FLR2-05
python3 Source/test_geometry.py
python3 Source/bank.py
python3 Source/spikes.py
python3 Source/capsule.py
python3 Source/silhouette.py TRE-06 FLR2-05
python3 Source/repeat.py
b() { blender -b --factory-startup -t 2 --python-exit-code 1 -P "Source/${1}.py" -- "${@:2}"; }
b orientation
b contact
b wind
SAMPLES=12 RES=846 b inspect_blender TRE-06 FLR2-05
b check_sources TRE-06 FLR2-05
b inspect_uv
SAMPLES=9 RES=645 b rear TRE-06 FLR2-05
b surface_check
SAMPLES=9 RES=1030 b field trail cross margin root
SAMPLES=6 b field walk
python3 Source/plates.py
python3 Source/boards.py angles hero mat wind walk lod
```
