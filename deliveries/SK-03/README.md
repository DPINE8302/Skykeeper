# Orchard workshop · Pippa · SK-03 v001
Skykeeper Refresh 1.2 · Candidate for CORE. Three catalogue IDs, not nine/18 assets. Nothing in this package constitutes approval, scene placement or Unity testing.

![Assembled studio study](review/Workshop.jpg)

[Perspective • atlas](review/Perspective.jpg) · [1.75 m comparison](review/Scale.jpg) · [Material atlas / ORM](review/Materials.jpg) · [LOD comparison](review/LOD.jpg)

| Part | metres X/Y/Z | Tris • near / medium / far | Geometry proof |
|:---|:---|:---|:---|
| AGR-01 · Screw press | 2 / 2.4 / 2 | 2954 / 818 / 248 | [Views + wire](review/AGR-01.jpg) · [four turns](review/Press-motion.jpg) · [JSON](review/AGR-01-readback.json) |
| AGR-02 · Loaded harvest basket | 0.50 / 0.40 / 0.40 | 2988 / 768 / 236 | [Views + wire](review/AGR-02.jpg) · [threshold](review/Door.jpg) · [tip](review/Transfer.jpg) · [JSON](review/AGR-02-readback.json) |
| AGR-03 · Pruning ladder | 0.60 / 2.50 / 0.70 | 2792 / 668 / 192 | [Views + wire](review/AGR-03.jpg) · [tree](review/Harvest.jpg) · [JSON](review/AGR-03-readback.json) |

The view sheets show the material study and triangle wireframe above front, side and rear. All images are Blender Cycles review renders, not in-engine screenshots. Wireframes use a render shader over the imported triangles. The untextured blue mannequin and studio surfaces are review aids, never deliverable models.

## What is in each export
Use **one** set. The material-separated masters in `out/` preserve the MAT-07 variations and named materials for editing. The alternate game-facing GLBs in `out/atlas/` remap those same triangles onto a shared 2048 × 1024 base-colour and ORM atlas with border padding. Either is self-contained. Instantiate the near LOD first. The other files represent alternate distances at the same pivot. Keep the master ZIP outside Assets. Resolve identical material references to a single copy in Unity; do not ship repeated embedded textures. A named node remains separate if it can move or be picked.

| LOD0 | GLB primitives · material masters → atlas | Role |
|:---|:---|:---|
| AGR-01 | 23 → 5 | Frame, Cradle and Vat are static; Screw and Platen are driven separately |
| AGR-02 | 28 → 9 | Basket, articulated Bail, seven individual fruit |
| AGR-03 | 9 → 3 | Two trestles, treads and pinwork, held at working angle |

[Atlas layout, checksums and UV precision](review/atlas.json) · [Blender reimport of the nine atlas variants](review/atlas-import.json). Counts are file primitives, not measured draws. Atlas alternative trades larger standalone file size for material consolidation. UV0 targets 256 px/m, primary pine repeat 1.5 m, directional grain on planks and a muted cut-end tile. Shell weave, grasp accents, step strips, split-pine texture and lapis inlays are procedural. The atlas uses sRGB albedo and linear ORM (R=1, G=roughness, B=metallic). Derive Unity smoothness from 1−G and metal from B; do not assign ORM as a Unity MaskMap without repacking. Use the project's glTF import conversion. UV0 tiles and shares material space, not lightmap space. Generate a separate UV2 set when baking. Inspect mip bleed, aliasing and seam continuity at actual gameplay scale.

## Interfaces
Authoring: Blender Z up, −Y front → glTF Y up, +Z front. Metres, ground roots, unit scales. Verify handedness in the local importer rather than mirroring twice. AGR-01's asymmetric service spout points +Z (Runoff at [0, 0.43, 1]); no test-arrow mesh in exports. COL_Box empties store dimensions in size_xyz_gltf extras, not Unity components. Install one static box per blocker and keep moving clearance separate, no solid collision on loose basket dressing.

**Press.** Consumer L-03, Press bed in L3 (catalogue origin L1). Deliver as an in-place machine: a 2 m assembly cannot travel through the 1.5 m door. Keep the 1.5 m receiving route free. One obstruction box centre [0, 0.918, −0.17], size [2, 1.836, 1.65]; keep players off the 0.17 m spout nose and sample any widened collision in context. The shaft passes through a solid visual nut; the bore is represented by a socket, not cut threads in the support. For t from 0 to 1 use −4t revolutions on Screw about its vertical axis, both Screw and Platen down by 0.356t m from their own rest poses. Do not rotate Platen. Shaft pitch 89 mm. Keep the full swept radius clear. A 289-pose BVH test of the near geometry found no handle/frame and platen/vat overlap; minimum conservative handle-frame vertical separation 15 mm. This is geometry evidence, not liquid or pressure simulation. ServiceStep suggests an elevated operating station for the 2.3 m grip. CORE needs to choose a platform, alternate interaction or accessibility aid before placement. No change to the interface is assumed.

**Basket.** [Peer doorway proof](review/door-proof.json) sampled 201 positions of the actual basket mesh with Theo's WAL-02 and DOR-01 after opening to 100°. At 1.1 m carry centre, x = 1.5 m within the 3 m bay, side clearance 0.50 m at both jambs, no intersections. Only after latch release and full opening; no character capsule test. In `out/Proof-Transfer.blend`, scrub frames 1–111. Bail folds 76°, basket tips 60°, one lead apple departs and drops into the vat, checked against the imported press meshes. The sprig at the crown was shortened after an initial fold collision. The other six fruit are held for this demonstration. [Kinematic path](review/feed-proof.json), not a physics bake. Use LOD0 while active; LOD2 culls two less visible apples and omits fine weaving.

**Ladder.** [Shared orchard proof](review/orchard-proof.json) uses Fern's pin at TRE-02 local [0, 2.65, 1.30]. Ladder centre [0, 0, 1.70], +Z facing player, no rotation. Ground shoes touch a level plane at four corners. Rungs every 0.30 m up to 2.1 m. Shoulder model on rung 4 (1.2 m) gives 0.524 m straight reach. No static mesh strike with the reference tree. Preserve a level pad and commission a proper climb/IK test; do not align to a steep terrain normal. The single box of [0.60, 2.50, 0.70] at [0, 1.25, 0] represents the non-interacting obstruction. Do not climb a solid box; switch interaction state before climbing. No native animation, wind, fall recovery or hardware performance claim.

## Source, provenance and reproducibility
Procedural originals by Pippa, SK-03. Geometry and maps generated from scratch, directed by Skykeeper Atlas 1.2's 01-Lantern-Isle-Overview, Family-08, Sheet-01, measured records and L-03 plan. No reference art embedded, no purchased content. Peer GLBs are named by hash in test records, not redistributed. Python, NumPy, Pillow, Blender 4.3.2 and ImageMagick for the contact layouts. Local ZIP includes editable Blender sources and direct runtime meshes. The branch contains generators and compact evidence only.

```sh
# Run from a fresh copy of this delivery folder; do not overwrite the archive.
mkdir -p out review
python3 maps.py
for item in press basket ladder; do blender -b --factory-startup -t 2 --python-exit-code 1 -P "$item.py"; done
blender -b --factory-startup -t 2 --python-exit-code 1 -P validate.py -- 1 2 3
python3 atlas.py
blender -b --factory-startup -t 2 --python-exit-code 1 -P atlascheck.py
blender -b --factory-startup -t 2 --python-exit-code 1 -P motion.py -- --render
blender -b --factory-startup -t 2 --python-exit-code 1 -P gallery.py -- kit 2 3 1 group
# Optional: inject read-only review references, not part of this ZIP.
blender -b --factory-startup -t 2 --python-exit-code 1 -P doorfit.py -- /path/to/SK-02/Models
blender -b --factory-startup -t 2 --python-exit-code 1 -P orchardfit.py -- /path/to/TRE-02_LOD0.glb
```

Independent review: compare hashes first, then clean URP import. Check material remap, seams, lower LOD handoff, service station, capsule and camera clearances, placement and ladder interactions. A closed order would not establish an approved room or building.
