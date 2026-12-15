# Orchard cottage • sleeping and pantry furnishings

**SK-15 / Batch 03 / Pippa** • Four independent art candidates for L-02. The cottage belongs to a family that saves a living shoot from a dying tree. A split sunrise and its bent stem appear as carved relief, woven thread and blue underglaze. The turned blanket, mismatched jars and spare linens show how the home is used.

![Sleeping area and blanket trunk in the measured proxy](review/Sleeping.jpg)

[Pantry](review/Pantry.jpg) • [Open chest](review/Open.jpg) • [Pitcher close-up](review/Glaze.jpg) • [1.75 m scale](review/Scale.jpg) • [Clearance plan](review/Route.svg)

All scope follows **#29**, Atlas Refresh 1.2, Family-06 and Sheet-10 at 2f31fcb594b84e46dde4944a71524c92b0061c56. Original geometry and deterministic surface details. The architectural backdrop, rug and scale mannequin serve only as presentation aids, never delivered as additional catalogue assets. This is **not** a furnished-room acceptance, a scene edit or a Unity test.

## Import record

| Asset | Reopened X × Y × Z, metres | Triangles LOD0 / 1 / 2 | Atlas primitives 0 / 1 / 2 |
| --- | --- | --- | --- |
| [FUR-04 • carved bed](review/FUR-04-readback.json) | 1.40 × 0.85 × 2.10 | 2,928 / 720 / 204 | 4 / 4 / 4 |
| [FUR-06 • blanket trunk](review/FUR-06-readback.json) | 1 × 0.55 × 0.50 | 2,984 / 796 / 168 | 4 / 4 / 3 |
| [HOM-03 • pantry rack](review/HOM-03-readback.json) | 1.50 × 2 × 0.55 | 2,772 / 880 / 228 | 6 / 6 / 4 |
| [KIT-05 • milk pitcher](review/KIT-05-readback.json) | 0.24 × 0.32 × 0.19 | 2,236 / 864 / 218 | 3 / 3 / 3 |

The top row of each asset board compares shaded mesh and actual export wireframe. Front, side and rear follow beneath. Blender Z up and −Y front; exports glTF Y up and +Z front. All roots touch the support plane. Three furniture assets carry one `COL_Box` empty each with `size_xyz_gltf` extras; **CORE** creates actual collision components. No collision mesh on loose ceramic dressing.

### FUR-04 • carved bed

![Carved bed studies](review/FUR-04.jpg)

Four bedposts, curved oak profiles with exposed end grain, two brass half-discs around a lapis seam, two sets of pillows, and a separate patterned runner with one end hanging lower. Shortened its tassels to keep the whole shape inside 1.40 m. The centred ground pivot is at the midpoint of the four posts. Blocker 1.40 × 0.52 × 2.10. `SOCKET_Sit` marks the right-hand seat edge at 0.503 m. Approach from the side: the gap behind the open trunk **is not a route**.

### FUR-06 • blanket trunk

![Chest studies](review/FUR-06.jpg)

[Half and fully open](review/Open.jpg) • [0.5° sweep results](review/sweep.json). Centre the 1 × 0.55 × 0.50 blocker at half-height. Pull at `SOCKET_Lift`. Rotate `HingedLid` from 0 to −104° on local X in authored coordinates, at glTF (0, 0.421, −0.237). `SOCKET_Linen` marks the exposed folded stack. The lid cleared case, linens and ring in 209 imported poses per LOD, 627 total. Reserve 0.470 m behind the root and 0.907 m above the floor across the full sweep. The 0.55 m static blocker cannot represent moving parts. Drive the hand target from the moving lid after taking the initial grip. Check the importer’s handedness before binding animations.

The first proof was 4–5 mm short at the hinges. The open exercise now uses full-depth hinges; a later tie revision removed blue textile poking through the strap and changed LOD0 by 12 triangles. The table and JSON above reflect the final geometry.

### HOM-03 • pantry rack

![Pantry rack studies](review/HOM-03.jpg)

The pivot is the **back edge**, not the footprint centre. Place 0.02 m off the proxy wall. Blocker 1.50 × 2 × 0.55, centred at (0, 1, 0.275) glTF. `SOCKET_Pitcher` = (0.323, 1.004, 0.344). Jar and linen meshes are integrated dressing, not extra catalogue IDs. Remove the pitcher and `TopJars` before moving `LiftShelf` straight up 0.044 m, then 0.590 m toward the front. Both bearings meet the underside at 1.369 m. Corrected a far backboard overlap, a mid-level depth discrepancy and a 0.5 mm support gap. [360 positive shelf-motion samples clear](review/pantry.json), plus two signed seating rays per level.

### KIT-05 • milk pitcher

![Milk pitcher studies](review/KIT-05.jpg)

[Separate cap and interior](review/Mouth.jpg). Ceramic lining and exterior meet through a drawn lip. The brass ring at the foot gives way to fired clay underneath. Grip `SOCKET_Grip`; the pour marker is at the long tip. Start with cap on: lift 9 mm, pull 0.50 m toward the front, then lift a further 0.132 m. Only then lift the stopper 90 mm. Reimported [seat, withdrawal and cap checks](review/pantry.json): all 144 base vertex rays hit the shelf (includes UV-split vertices); 339 withdrawal samples against actual shelving, 183 stopper samples against vessel and handle, all clear. Stopper test after extraction is object-local. There is no fluid simulation.

## Walk and reach

![Isolated L-02 plan](review/Route.svg)

Plan coordinates use X and increasing room depth. The Blender fixture maps depth to +Y. **Do not copy its yaw into an engine without conversion.** A layout with depth mapped to Blender −Y requires reversing depth and rotating bed and trunk by 180°. Keep the rack facing the room and snap the pitcher to the actual rack socket. [Every placement, door assumption and reach](review/room.json) • [input segments](L-02.json).

- The amber squares are reserved door swing envelopes, not actual hinges. The measured furniture stays 0.85 m or more outside those squares. The trunk sweep stays at least 0.300 m ahead of the bed. Gray reserves the SK-09 workbench, including its open drawer; that kit is not shipped here.
- The first direct crossing would clip the pantry leaf. Moving the turn to plan X=14.20 routed around the tip. Entry → pantry → trunk → bed → exit now clears all **open** proxy leaves, walls and projected footprints by 0.14 m beyond a 0.30 m body radius at 3,149 sampled positions per LOD. No character walk, camera or navigation bake.
- Straight-line shoulder distances are 0.636 m to the lid, 0.649 m to linens while bending, 0.602 m to the pitcher handle and 0.450 m to the shelf pull. These are not IK solutions.

## Archive and CORE handoff

The private archive includes 12 pre-triangulation Blender sources with packed maps and `out/Proof-Cottage.blend`, a 180-frame motion study at 24 fps. Camera one opens and shuts the trunk; camera two withdraws the capped vessel, lifts the stopper, replaces it and returns the pitcher. [All thirteen files reopened; all 180 frames sampled](review/proof.json). No camera or animation is embedded into the individual GLBs.

Pick one GLB set. `out/*.glb` uses individual MAT-05 oak, MAT-31 ceramic, linen, metal and accent tiles. `out/atlas/*.glb` groups opaque slots by node onto **one shared material**, retaining the same vertex positions at all twelve comparisons. Reuse the same material reference across all imports rather than keeping multiple copies. The images are embedded for standalone recovery.

[Material chart](review/Materials.jpg) • [Atlas packing / drift](review/atlas.json) • [Fresh atlas comparison](review/atlas-import.json) • [Binary attribute tests](review/vectors.json). Surface UVs tile intentionally; nominal 256 pixels per metre with custom decoration mapping. No unique unwrap for lightmaps. 2048² sRGB base and linear ORM (R=1, G=roughness, B=metal) with 10-pixel guard bands. Repack metal to R and inverted G to alpha for URP Lit. All 24 GLBs include UV, normals, tangents and imagery. No collapsed UV triangles. No runtime frame-rate or batching claim. Check side culling, mip bleed, collision response, real doorway and camera, pickup height, cloth clipping, thresholds and native import before deciding acceptance in #8.

### Rebuild offline

Use a clean directory with Blender 4.3.2, NumPy and Pillow in both Python environments, and ImageMagick. Source scripts and QA accompany the archive. The production ZIP is immutable and includes per-file SHA256SUMS. Rebuilds may vary at the byte level.

```bash
set -eu
mkdir -p out review
b() { blender -b --factory-startup -t 2 --python-exit-code 1 -P "$@"; }
python3 maps.py
for asset in bed trunk rack jug; do b "$asset.py"; done
b validate.py -- FUR-04 FUR-06 HOM-03 KIT-05
b sweep.py
b pantry.py
python3 atlas.py
b atlascheck.py
python3 vectors.py
b room.py -- render
b proof.py
python3 route.py
b gallery.py -- FUR-04 FUR-06 HOM-03 KIT-05
b details.py -- chest pitcher
bash boards.sh FUR-04 FUR-06 HOM-03 KIT-05
python3 pack.py
```

