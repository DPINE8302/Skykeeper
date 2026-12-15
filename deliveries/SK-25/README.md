# SK-25 • Rudder and travel pack
Finn • Batch 05 • RF-02 / standalone S5 • v001. Two distinct original review candidates. **No controller, scene, flight or navigation changes.** Open the packed source/SK-25.blend in Blender 4.3.2, scrub frames 1–61. The authoring board places the harness beside the rudder only for inspection. Their separately exported roots each begin at zero. Never attach the pack to the rudder or bring the authoring board into the game as an assembly.

| ID | Neutral metres X / Y / Z | LOD0 / 1 / 2 triangles | LOD0 material count / primitives |
|---|---|---|---|
| SHP-08 • oak rudder | .20 / 2 / 1 | 8,976 / 4,276 / 1,052 | 5 / 7 |
| GLD-10 • folded travel pack | .40 / .85 / .30 | 10,768 / 6,208 / 1,432 | 7 / 18 |

The actual clean imports, editable reopening, hashes and key values are under qa/. Use FILE_HASHES.json inside the archive and the private v001 receipt outside it to verify the bytes. No source model from another order is included. The large binary deliverables are not intended for Git.

## SHP-08 • brass carrier and oak blade

- Parent SHP-08_Heel at identity under the existing SKT_Rudder (0, +.44, −5.45) of the unchanged SK-01 Cutter_WL. +Z is the bow and +Y is up. The original station falls inside the brass stern profile: the upper shoe projects aft to meet its true cap at −5.500. The carrier remains still. The shaft turns around **Rudder_Bearing**, local (0, 0, −.232), corresponding to (0, .44, −5.682) on the vessel. Do not rotate the carrier. The long spine carries the lower bearing and deliberately stands clear of the transom below its top anchor.
- First pass: the forward brace overlapped the rotating collars. Moved its foot closer to the transom and reduced the section. Reimported and repeated motion against hull, stationary support and the trial SHP-12 lamp. Lamp position (+.160, +1.433, −5.359) is the #42 review fixture, not an accepted socket. Twelve opposing rays hit the upper shoe and transom at the same location on each visual tier. Additional ±0.1 mm carrier perturbation in a fresh import distinguishes touching from penetration.
- SHP-08_Motion.glb moves through ±37° and returns. Across 61 sampled frames per tier, no moving triangle contacts with hull, carrier or lamp. Motion swept X ±.547 m and Z to −6.503 m. Keep the channel behind the transom open. Lowest visual Y −.560 relative to water. The closer of the sampled moving vertices was .120 m from the high-detail vessel at five control poses; that is not a continuous clearance bound.
- SHP-08_Collision.glb supplies two simplified guard solids under the same bearing. Hide their geometry and use the moving bearing transform once. The fixed bracket is not a walking surface. The prior SK-01 collision has no named stern socket; its QA fixture explicitly uses the same recorded boat-local position as the real art. No water simulation or steering behavior is asserted.
- **previews/Stern1, Stern16 and Stern46** use the dried-out geometry without a water plane so the full blade and shoe can be inspected. **Carrier** shows the upper contact; **Afterdeck** includes a 1.80 m gauge. Individual front/rear plates are the broad inboard and outboard faces, with the thin edge orthogonal; see the actual assembly for orientation.

## GLD-10 • portable folded sample

- **GLD-10_Harness** is the contact datum, not a hip or head bone. Local +Z points toward the wearer; all the folded geometry sits at Z ≤ 0. In the test the contact plane was 145 mm behind the wearer center at +1.202 m above the soles. The 1.80 m proportion proxy is not a player character. The illustrated soft pads/straps, clasp and gauge are review fixtures, not shipped geometry or part of the triangle contact test.
- An oak spar and rolled linen sit in each burnished leather cradle. The two lapis flaps meet in a single registration mark. The cut-away fold uses **Fan_L** (−.098, −.366, −.175) and **Fan_R** (+.098, −.366, −.175) around local Z. Positive 24° on the left and negative 24° on the right expose the service faces. The partially opened pack remains a packed kit: this is not a deployed glider.
- GLD-10_Motion.glb goes closed → 24° per side → closed. The smallest measured gap between the two moving halves across all tested tiers was 5 mm. No sampled intersection with the backing, the opposite half or the gauge surfaces. The lateral sweep reaches about 1.019 m across. The separate single GLD-10_Collision guard is for folded travel or inventory inspection only. Disable or replace it if opening the pack in the world. CORE owns the attachment socket, garment thickness, movement envelope, real body fit, state transition and future glider continuity.
- **Harness1, Harness16, Harness31 and HarnessSide** show scale and the test harness. The original rear pad faces were coplanar in a close-up: the refined contact pads have offset edges, raised tabs and separate stitch lines. Fresh checks followed the correction. **Sweep** is a projection of the moving LOD0 vertices, with convex trace outlines rather than physics hulls.

## Import & surface conventions

Right-handed glTF metres, +Y up. Blender (x, −z, y) maps to glTF (x, y, z). Convert handedness, winding and tangent sign exactly once. Confirm bow and handed turns after the chosen importer. Use the two _Motion files as alternatives to LOD0 for checking movement. Each motion clip has 61 samples from 1/30 to 61/30 seconds, span 2 seconds. Reuse the same controls on the static LOD renderer sets; no doubled meshes or second controller. Keep rig pivots with their matching parent transforms. Do not infer gameplay timing or approved rotation limits from this proof.

Original project art references: Family-13, Sheet-09 and Atlas. Separate solids are editable with linked selection. UV0 tiling: MAT-05 oak 1024 px / 2 m; MAT-04 brass 205 px / .4 m; MAT-23 leather and MAT-26 folded fabric 256 px / .5 m. Lapis, bronze, rubbed and burnished contrasts use scalar PBR. UV1 per mesh consists of unique nonoverlapping projected face charts. qa/uv.json contains triangle-area densities and UV1 overlap testing. These are not final engine lightmaps. Fittings overlap intentionally at static joints; neither object is a fused print mesh.

Performance review is still needed: 18 high-tier pack primitives before batching, plus texture and material reuse across levels. CORE must verify blend/LOD continuity, draw calls, animated proxy ownership, safe open space, clipping, lighting, player motion and URP export in Unity on target hardware. No runtime behavior or Mac result claimed.

## Rebuild in an empty copy

Python 3, Blender 4.3.2, Inkscape, ImageMagick. Do not overwrite the received original. The optional tests below take the unchanged v001 export folders from SK-01 and SK-13; they are not needed to open the models.

~~~sh
boat=/path/to/SK-01/exports
lamp=/path/to/SK-13/exports
run() { tool=$1; shift; blender -b --factory-startup -t 1 --python-exit-code 1 -P "source/$tool.py" -- "$@"; }
run transom "$boat"
run build
run review
run editable
python3 source/uv.py
run fit "$boat" "$lamp"
run seat "$boat" "$lamp"
python3 source/audit.py > qa/audit.json
run sweep
python3 source/palette.py SHP-08
python3 source/palette.py GLD-10
for plate in Sweep RudderMaterials PackMaterials; do inkscape "previews/$plate.svg" -o "previews/$plate.png"; done
SAMPLES=15 run studio blade
SAMPLES=14 run studio pack
SAMPLES=16 run studio pair
SAMPLES=16 run studio wear
SAMPLES=15 run studio fit "$boat" "$lamp" carrier scale
~~~

The source/audit.py verifier reads only the supplied files and the standard library. The packager needs the regenerated PNG review renders, writes only a new ZIP and then rechecks every file digest and CRC.

