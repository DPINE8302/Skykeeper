# SK-38 / Bellwake mechanisms

Theo · work/SK-38 · #76 · Atlas 1.2 · private standalone candidates. Reference: Family 03, Common construction sheet 08, Bellwake palette and the frozen SK-02 bay. Two different devices; no DOR-01 recolour, no building placed. **Do not count a rig or a context wall as a third asset.** CORE owns native physics, Unity URP, interaction, access states and deployment.

## Inspect the moving parts

Open either `Source/DOR-02-Rig.blend` or `Source/DOR-03-Rig.blend` with Blender 4.3.2, press Play for 168 frames at 24 fps. Each packed scene contains one reloaded LOD0 device, its action, lights, camera and a reference floor. No wall geometry is duplicated. The single-asset .blend files are the editable masters. The six GLBs are **bind pose**, one per LOD; the keyed rigs and per-frame JSON carry the action reference. For review without Blender, `Evidence/Mechanisms.mp4` shows both actions against the actual imported bay. 14 s; all 336 frames decoded. Projection uses the recorded positions, actual LOD0 GLB triangles, tint and static diffuse approximation. It is not engine footage. Use Cycles views for finish and the plan in `Evidence/Measured.png` for reservations.

| Candidate | Moving core X × Y m | Collision depth | Triangles (0 / 1 / 2) |
|---|---|---|---|
| DOR-02 / blue double door | 1.488 × 2.376 overall | .120 per leaf | 12,244 / 3,956 / 984 |
| DOR-03 / sliding granary leaf | 1.488 × 2.376 | .120 | 7,944 / 2,916 / 620 |

The Atlas 1.50 × 2.40 × .12 is a family envelope, not the dimensions of a rail with its mounting ears. Preserve the reveals, fasteners and 12 mm bottom clearance. `Tests/reimport.json` records whole-device bounds **before** placement. Full installed LOD0 bounds with brackets and hardware closed: DOR-02 X .623..2.377 Y .012..2.388 Z .147.. .277. DOR-03 X .638..3.852 Y .012..2.611 Z .141.. .286. Fixed anchors penetrate the wall by 3 and 9 mm respectively by design. Keep the full working depth, not only the closed bounds.

## Shared datum / no wall changes

Align each root independently to WAL-02's existing `SOCKET_Hinge` at (.667,0,.248) with zero local offsets. The original `SOCKET_Threshold` remains at (1.5,0,0), clear rectangle X .750–2.250, Y 0–2.400. Do not mount both devices at once. The DOR-03 root uses the same historic jamb datum; only its carriage moves. Atlas/glTF metres, +Y up, +Z inward, +X along the wall. Blender (X,-Z,Y). Preserve scale, convert handedness only once in the target importer and test the asymmetric socket witness before making prefabs.

### DOR-02 | the returning tide

Two independent ceramic faces sit under a shared split tide arch. Brass straps on turned pintles, four ring pulls, lapis insets and lower chevrons keep the family readable from either side. Use the recessed trim on WAL-02; no new lintel intrudes into the clear height.

- Latch_X moves −.138 m on local X. Its unlatched end clears the opposite keeper by .069 m. Set Hinge_L_Y to −100° about glTF Y and Hinge_R_Y to +100°. Right pivot is (1.666,0,0) from the left. On closing, seat the right first. Do not rotate the jamb, mounting tabs or pins.
- 401 angular stations per LOD including endpoints. Worst sampled mesh-to-mesh X gap across LODs exceeds 12.5 mm. Proxy gap about 1.80 mm, continuous lower bound 1.796 mm from the two maximum radial envelopes after bolt withdrawal. At park the two proxies end at X .742495 and 2.257505. No positive sill or extra fixed stop across the opening.
- Hold the inner player centre at X1.50, Z1.54 while operating. The conservative sector extends to Z1.081. Use interlocked kinematic bodies; never pass while opening or auto-close on a player. The panel boxes, pivot sleeves and keeper form one device; default physics contact offsets can exceed the narrow proxy margin. Suppress internal push-out between coordinated pieces, retain blocker response to actors, and tune in-engine. A single open wing is not the full passage.

### DOR-03 | delivery side

Nine long-grain pine boards under opposing grain-following braces, three raised grain tallies and a captive overhead wheel pair. The slider has no assigned live site in Atlas. Its test uses **one solid WAL-01 at (3,0,0)** beside WAL-02. This is a reservation study, not permission to place or duplicate a building.

- Latch_X moves +.111 m; measured keeper release .057 m. Then Slide_X advances +1.532 m. Both Wheel_A_Z and Wheel_B_Z rotate through −travel/.0625 radians (3.901 turns to park). Preserve unwrapped angle; converting end keys alone to shortest-path quaternions will lose whole revolutions. Positive Blender Y corresponds to negative glTF Z. Two hardware sets share the guide; no panel rotation.
- Wheel travel sampled at 767 carriage positions per level. Analytic circular tread rests at Y2.445; upper keeper gap .013 m at LOD0/1. LOD2 omits the upper guide strip and uses simplified rollers: use the same motion radius, not polygon corners. Reserve to X3.852, .852 m beyond WAL-02, with no window, perpendicular return or loose furniture in the track. Trailing face clears the jamb by at least .035 m at park. The dynamic overhead reservation reaches Z .286. The track and hanger broad boxes deliberately overlap within the same drive assembly; filter this internal pair.
- CRITICAL: the outside pull ends at X2.414, behind the right stone return of WAL-02. At park, **walk through and use the interior grip**. No through-wall use or pretend outside relatch. The bolt is on the room side on both devices; an outside opening requires a previously released latch or an interior operator. The demonstration drives the interlock, not a character's arm. There is no floor rail.

## Bounded tests and remaining work

- Six individual GLBs reimported with packed images, coincident roots, expected hierarchy and proxies, unit scale and measured triangle budgets. All four .blends reopened. First rear brace bevel pinched triangles. Reduced the brace and crossrail bevel from 5 to 2.7 mm; renewed the finite geometry, tangent, winding, colour and UV area audit on all LODs. Use BaseColor in sRGB × Patina/COLOR_0 and normal as tangent-space linear; material IDs and smoothness in Tests/Atlas.json. Repeating UV0 at roughly 512 px/m is not a lightmap. Generate UV2 when baking. Use the same materials across LOD files and only one set of proxy nodes.
- `Tests/sweep.json`: peer model SHA checked against SK-02 readback, jamb and threshold checked each level. 101 latch travel stations on each; moving leaf/box to frontmost wall gap ≥6 mm within floating precision. Hinge leaf samples use actual moving vertices and proxy corners. Slider proof uses rigid translation bounds and wheel centres plus nominal radius. These are not arbitrary triangle self-intersection tests. The barrel/pin, plate/bolt and wheel/guide are intended hardware pairs.
- Convert non-render `COL_*` nodes to boxes using role, size_xyz and parent-local centre. `TRG_Use*` are **trigger-only**. Keep the moving bolt and leaf parent links. Bind one LOD series to one interaction rig; no dynamic triangle meshes. Add obstruction checks before initiating and while moving, and block passage until the open hard stops are reached. Source action: frames 4–20 release, 23–68 travel, 68–103 hold, 103–144 return, 147–163 relatch.
- Fully parked: 161 stations along Z −2..2 and 161 in reverse, each level. .70 × 1.83 × .70 player prism and .50 × .40 × .40 basket envelope centred at Y1.10 clear the proxies by .40 and .50 m laterally respectively. The basket is an envelope, not a peer mesh. Shoulder-to-grip endpoint checks use six positions for DOR-02 (maximum .65834 m) and three for DOR-03 (.67097 m). Standing boxes clear each endpoint and sampled shoulder rays clear fixed hardware and masonry. No continuous IK, finger, animation blending, autonomous obstruction or native motor test. CORE must validate these, contact offsets, camera, nav, triggers, height, shadows, material import and occupancy before use.

## Restore

Verify `sha256sum -c SHA256SUMS.txt` in the ZIP root before opening. Git has compact boards and code; the packed Blender/GLB/PNG/MP4 set stays private outside Git. Use a separate extracted copy for rebuilds. Geometry, rigs and normal import checks are standalone. Only the wall bench, motion projection and sweep reread SK-02 (its own separate frozen archive).

```bash
# In a scratch copy, set W to the path to the matching SK-02 Models directory.
scene() { blender -b -t 2 -noaudio --factory-startup --python-exit-code 1 --python "Source/$1.py" -- "${@:2}"; }
python3 Source/maps.py
scene build DOR-02 DOR-03
python3 Source/verify.py Models/*.glb
scene clean
scene rig
scene render DOR-02 DOR-03
python3 Source/sweep.py "$W"
scene context context details "$W"
python3 Source/diagram.py
python3 Source/film.py "$W"
```

Bash, Python 3 with NumPy/Pillow/scipy, Blender 4.3.2. Recreating the film also requires g++ C++17, ffmpeg and ffprobe. Timestamps and exporter metadata can change regenerated hashes. No original file should be overwritten. Transfer status is independently recorded against #76; no engine acceptance implied.
