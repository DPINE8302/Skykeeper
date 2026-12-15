# R1 • The reader’s ledge
SK-34  /  Batch 06  /  Kai  /  v001  /  Dry asset study for CORE, not an installed channel

A flume attendant checks eight cuts in brass set into a dark blue rule. Even the lowest cut has a purpose: it marks the level of the bed on the other side. The inside is quiet where the channel needs to stay clear. On the dry side, shallow relief bays follow the spacing of the paving and the keeper plates. From below, paired bearing rails, recessed stone, feathered edges and narrow drip returns make the load path readable from across a fracture. The short sill interrupts this rhythm once, with a sacrificial bronze nose and tapered joints.

## Two original modules
- BRG-04, 3 × 1 × 2 m. LOD0 / LOD1 / LOD2 = 5,364 / 1,412 / 160 triangles. The packed editable source keeps 179 / 107 / 10 members. The separate 36-triangle **static non-convex** collider models the U and its sloping haunches. Never convexify it: that would seal the opening. A static compound substitute needs a fresh channel test.
- BRG-07, 3 × 0.40 × 0.50 m. 1,220 / 388 / 72 triangles; 49 / 31 / 6 members. Independent short sill with one separate 12-triangle box collider. It is not a gate, valve, pump or barrier and needs no animation.
- Files in models/: bare ID.glb is the highest visual with sockets, then _LOD1.glb and _LOD2.glb. Place _Collision.glb only as a collision reference, never a visible duplicate. Keep one identity root per module when assembling a prefab. Reopened source files in source/ retain editable component meshes, packed textures and separated tier parents. Lower tiers are hidden by default. No fixture, camera or motion file is part of the shipping models.

## Mate on the flat inspection bench
Coordinates in metres; right-handed glTF +Y up, +Z downstream, X across. Blender local X, −Y, Z correspond to glTF X, Z, Y respectively. Foot-centred origin, unit scale, no compensating rotations. Confirm handedness once with the importer; use socket positions rather than sign assumptions in Unity.

| Piece | Centre XYZ | Z extent |
|---|---|---|
| BRG-04 | 0, 0, 0 | −1 to 1 |
| BRG-04 instance | 0, 0, 2 | 1 to 3 |
| BRG-07 | 0, 0, 3.25 | 3 to 3.5 |

Pair SOCKET_INVERT_DOWN with SOCKET_INVERT_UP on the next unit and both SOCKET_RAIL_W/E_DOWN with the corresponding UP sockets. Nominal invert Y 0.400, foot rails X ±1.222 at Y 0. Six pairs coincide. At the first flume, SOCKET_READING_E is X 1.494, Y 0.600, Z 0. LOD0 has 50 mm graduation spacing; LOD1 keeps 100 mm ticks; the distant tier omits them. Transition distances and the interaction distance need CORE review. The sill is open at the sides: this bench proves an end joint, not a free-standing water enclosure.

## What was checked
See qa/Fit.json and both per-ID reports. Fresh Blender imports, no native runtime claim.
- In each tier plus collision: 179 bed-height comparisons at each joint, 2,178 bed samples, 1,975 clear longitudinal lines through a 1.768 × 0.448 m gauge and 122 side-wall hits on a trough. Worst sampled LOD0 joint height delta: 1.1 mm at the sill. The nominal flat section is 1.8 m across; the side return widens to 2.152 m at Y 0.53. Recesses bottom out at Y 0.398 on the visual tier. The collider is flat at 0.400. This is not a watertightness or engineering load test.
- Source members are individually closed and connected by triangle contact to a bearing. The dressed elements can deliberately overlap. This is not a boolean-unioned hydraulic shell. Keep as a static visual, with the separate collision proxy.
- Assumed independent service strip: X 1.53 to 3.73, flat at Y 0; two lines of 551 positions each from Z −1.4 to +4.10, Ø 0.60 m, 1.80 m high. Minimum side reserve 205 mm; minimum lateral envelope-to-structure clearance 235 mm; passing a reader at X 2.035, Z 0 on the X 3.06 line leaves 425 mm. Lateral checks assume a continuing walkway beyond both ends of the camera strip. The eye at 1.60 m sees the rule; reach and operation are not tested.
- The 9 s camera study is an offline geometry diagnostic using projected glTF geometry, base texture and vertex colour. It is not gameplay. The main renders use EEVEE with the reimported materials. Bench-section and Bench-plan are annotated diagrams, not geometry.
  
## Surface and integration
One MAT-01.Span trim atlas per visual shared with SK-28, identical source map bytes. UV0 uses reusable islands at 512 px/m, not an exclusive lightmap. Embedded 2048² Span_base is sRGB, multiplied by COLOR_0; preserve the tint in URP. Non-colour normal is tangent-space glTF; Span_orm uses G roughness, B metallic. Inspect response and convert to Unity smoothness as needed; do not assume occlusion is wired. Deduplicate identical maps after import. Generate lightmap UVs separately if baking.

CORE owns actual station, grade, foundation, adjacent containment, survey, wet/dry clearance, stops, path continuations, actual water level, LOD switching, URP lighting, native collision and character verification. This package neither reads nor modifies live terrain or flow. Use REBUILD.md to recreate the isolated studies. Check SHA256SUMS.txt on extraction.
