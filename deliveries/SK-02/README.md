# Lantern thresholds | Theo | SK-02 v001

**Scope.** L-02 Orchard cottage, L1 Apple lane. Three original parts for technical review, not an assembled building or accepted Unity prefabs. The study uses two solid neighbours for seam verification, not the scheduled WAL-03 windows. No room, landscape, execution code, sound or approved gameplay is included.

## Open the work

Open `Source/SK-02-Fit.blend` in Blender 4.3.2. From the indoor side, play frames 1–144 at 24 fps for unlatch → open → return → relatch. To inspect proxies, enable the **QA • collider boxes** collection in the viewport. The test plane, lights, camera, and proxy visualizers belong only to this proof scene. Each individual .blend under Source/ contains the editable LOD0 solids, organized by material, assembly and moving hierarchy; textures are packed. For parametric edits change Source/build.py in a new working copy. Nine individual self-contained GLBs are in Models/. Bind one level at a time to the same pivot. Never layer all three levels visibly or install three sets of colliders.

## Measured geometry

|ID|LOD0 / LOD1 / LOD2 triangles|Exported GLB size (m, XYZ)|Status|
|---|---|---|---|
|WAL-02|6292 / 2324 / 624|3 × 3.6 × .30|Reopened, clear aperture checked, box sockets|
|DOR-01|7352 / 3484 / 1048|1.4866 × 2.376 staves; .118 moving proxy depth|Independent latch and hinge hierarchy; swept on all three levels|
|WAL-01|4324 / 1188 / 156|3 × 3.6 × .30|Both return seams checked|

The nominal door envelope (1.50 × 2.40 × .12) describes the moving section. The stationary jamb hardware and stops intentionally overlap the surrounding wall and extend beyond it. Complete mounted hardware bounds at LOD0: X=-.057..1.685 / Y=.003..2.456 / Z=-.137...025 relative to the hinge. This is a surface-mounted, inward-opening leaf; preserve the wall anchor. The oak wears a local scion badge, leaving the civic split sun to its designated sites. The lunette sits above, not across, the rectangular aperture. Decorative plates and sprigs are not collision hulls.

## Conversion, sockets and interaction

- Metres; glTF +Y up and +Z toward the room, +X along the frontage. Authoring map to Blender (x, -z, y). Keep all root scales 1. In Blender set Hinge_Y.rotation_mode to XYZ before changing Euler Z. The temporary witness at glTF (.271,1.129,.653) survived the export/import conversion and was excluded from the delivered scenes.
- Unity: use CORE’s tested glTF importer and let it do handedness conversion once. If implementing your own conversion and retaining +Z as the target forward, reflect X, reverse triangle order and tangent handedness, transform normals and conjugate node rotations. Do not mirror twice. Align the transformed sill and threshold sockets with the plan, verify the asymmetric marker and motion before snapping; choose the positive x frontage direction in the final building transform. A converted or mirrored coordinate must carry the same transformation on every collider, axis and socket. No Unity import or orientation sign was assumed tested.
- The two wall roots snap at the left sill, X 0..3. The opening runs x=.750..2.250, y=0..2.400 at all levels. Parent DOR-01 to the wall SOCKET_Hinge at (.667,0,.248) with zero offsets. Hinge_Y points vertically; Latch_X, Pull_Ring are independent. In the source frame retract Latch_X by .133 m on its local X, then swing Hinge_Y about +Y from 0 to -100°. Keep ring at rest in travel. Wait for the player clear of the moving sector; do not relatch before shut. Keep 1.90 m of depth available indoors. Do not animate the fixed pintles or keeper.
- Convert non-rendered COL_ and TRG_ nodes to BoxCollider instances using their role and size_xyz, or read the same data from Tests/*_colliders.json. Centres are parent local, not additive offsets on top of imported node locations. Keep TRG_Use trigger-only. Retain only one collider set and drive COL_Leaf from the hinge, never from the wall. No silhouette mesh collider, threshold step or large box across the aperture.
- A snapshot at 100° or a re-import is not a recommendation to skip native validation. ENGINE REQUIRED: one metre scale witness, +Z sign, backface culling, URP vertex-colour tint/normal import, LOD switching, daylight/night checks, actual capsule/controller and camera, latched interaction/obstruction safety, unload–return, performance and stable Unity .meta IDs.

## Materials and evidence

MAT-01 ivory ashlar (1.5 m), MAT-03 lapis (.5 m), MAT-04 brass (.4 m), MAT-05 oak (2 m base; the moving-leaf atlas is 4 m square), MAT-08 bronze (.5 m). Original albedo/normal pairs target 512 texels/m and repeat across shared trims. BaseColor sRGB; tangent normals and COLOR_0 read linearly. Multiply sampled base by vertex colour. Metallic / smoothness: 0/.31, 0/.68, 1/.66, 0/.28, 1/.44 respectively. glTF encodes roughness = 1 - smoothness. Preserve grain orientation on staves, diagonal brace and rails. Shared tiled UV0 intentionally reuses space; generate non-overlapping lightmap UVs in the target static importer. The original 1k oak pair is an atlas source, not an extra runtime dependency. Details in Tests/reimport.json and per-file hashes.

In Evidence/, isolated front, side and rear are orthographic; perspective, reimported triangle wires, scale, joints and material details are Blender Cycles renders. The 1.83 m jointed figure is a measurement fixture, not an asset or gameplay capture. Historical WIP views and preliminary joints show work before the hairline bedding correction and far-LOD fan detail; the numerical audit is from the revised exports. Context uses the real SK-05 orchard and SK-03 AGR-02 collection solely for staging (hashes in Tests/context-only.json). Peer source data is not included. Style was studied from the supplied Lantern player painting, Family-01, Family-03 and Sheet-08. No meshes, textures or images extracted from them. All original kit geometry and maps are generated by Theo for this project.

## Commands, in a fresh copy

```
python3 Source/maps.py
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/build.py
python3 Source/verify.py Models/*.glb
python3 Source/sweep.py
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/reimport.py
blender -b -t 2 --factory-startup --python-exit-code 1 --python Source/fit.py
blender -b -t 2 --factory-startup --python Source/render.py
blender -b -t 2 --factory-startup --python Source/context.py -- scale material
blender -b -t 2 --factory-startup --python Source/basket.py -- PATH_TO_AGR-02_LOD0.glb
blender -b -t 2 --factory-startup --python Source/context.py -- context PATH_TO_SK05_MODELS PATH_TO_AGR-02_LOD0.glb
```

The last two commands require separately obtained peer files. Python 3.12 with NumPy, Pillow and SciPy; Blender 4.3.2 with bundled glTF support, no Draco required. Results recorded: 401 angular samples per LOD and two directions across 402 player-proxy positions, 202 actual loaded-basket positions against reimported geometry. 11,488 ray probes per LOD cover both sides of the wall joints from .01 to 3.59 m. The sweep checks the moving proxy against fixed proxy boxes and the leaf against the wall plane; it is not a full rigid-body simulation. See Tests/ for readbacks. Generated binary checksums may differ on rebuild; use the receipt to verify the supplied archive, not newly generated files.
