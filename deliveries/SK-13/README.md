# Cutter fittings • B5 / RF-02 • SK-13 v001
Finn / Batch 03 / order #28. Two separate original attachment candidates for CORE. Neither is a new vessel, a game controller or a level. No approval or release is implied.

## Inspect the editable kit
Open **source/SK-13.blend**, packed Blender 4.3.2. It contains two editable families, bearing/loop pivots, the rest-pose LOD alternatives and separately hidden collision pieces. The authoring scene offsets the lamp +.78 m in X for separation only. The GLBs each use identity attachment roots and metres. Select linked components in edit mode to alter hardware. Generator scripts are optional and write outputs; only run them inside a copy.

**Use one visual per ID.** Motion is the full-resolution animated version. LOD0 is the equivalent neutral static alternative; LOD1/2 are reduced meshes preserving the named moving and static branches. Swap their geometry on matching nodes or retain LOD0 during movement. Do not stack the alternatives. Collision uses separate, simplified, non-rendering convex parts referenced to the same attachment frame. No Unity scene objects, prefabs, scripts or automatic switching are supplied.

## Read-only mating trial
Use the original #17 assembly (sha256 482975515f6587c4ae4993c8646e15514a6eab62f6c558333fb1e3c70a5db629). Encoded RH +Y up and +Z bow. The only vessel root is **Cutter_WL**. Keep scale 1. In Blender a glTF position (x,y,z) is (x,−z,y); do not repeat this transform after a handedness-remapping import.

### SHP-09 • Oak wheel
- 0.900 × 0.900 × 0.250 m overall. 11,956 / 5,004 / 1,400 triangles. 100 collision triangles in a low sill, a shaft support and a guarded wheel sweep. The guarded disc is an approximation, not a grip collider.
- Trial: attach to existing SKT_Helm (+.410,+.700,+1.610) with no offset or yaw. The seat projects .048 to .298 along local Z. The actual wheel spans .84 m with the .90 m transverse stabilizer carrying the full width. Its axis is **Helm_Bearing** at local (0,.480,.141). Only the wheel moves. Eight turned grips, brass clamp shoes, an ivory witness band on the neutral upper grip and a split-sun lapis boss. Grain on the oak follows turned members and the rim.
- The clip moves +70° and −70° about local +Z and returns. Watch f1 / 16 / 46 with the cabin behind the viewer. First-pass up-axis motion was corrected after raw quaternion inspection; delivered data uses +Z. The bearing cap allows axial clearance.
- Trial stance X .410, Z 1.324, foot Y .700. At 61 keyed samples the minimum distance to any grip from either assumed shoulder (X .26 or .56, Y 2.11) was .697 to .710 m. This is a **nearest-grip** proxy for changing hands, not a guarantee that one hand can follow the same grip for the entire arc. Use a compact stance or slight lean; verify against the actual avatar before binding IK. There is only 39 mm minimum clearance beyond the .30 m radius, so do not enlarge the collider or move the seat aft without another test. Nine seat area samples landed on the existing doubler or deck planks at Y .699–.700.

### SHP-12 • Stern lamp
- 0.300 × 0.500 × 0.300 m neutral. 10,332 / 5,012 / 1,924 triangles. 88 collision triangles in two stacked hulls. The envelope simplifies the bail void.
- Trial only: attachment (+.160,+1.433,−5.359) under Cutter_WL. This is a tested candidate on the existing upper transom, **not a final socket**. Nine seat probes returned Y 1.433. Check a possible ~9 mm aft hood projection beyond the hull envelope and future rudder clearance. Do not edit the deck or choose a shared anchor before CORE review.
- The **Lamp_Bail** at local (0,.387,0) swings 0→55→0° around +X. The initial collar touched the bearing during movement; outboard spacers, adjusted pin shoulders and a small axial clearance resolve that in the sampled assembly. Aft cameras 6 m from the test lamp, +.25 m over its optic, sampled azimuths −70 through +70° every 10°. The lamp silhouette was hit before the vessel in all 15 directions. This is a geometric sightline, not a light intensity, fog or navigation compliance test.
- Frosted, fluted amber surfaces use emissive glTF materials behind protective brass bars. They are deliberately opaque. There is no active light source, fire, trigger or visibility gameplay. CORE decides runtime emission, brightness and LOD tuning.

## Evidence and limits
Both GLB motion alternatives contain one 61-key **Scene** rotation animation, 30 Hz from 1/30 to 61/30 s, a 2.00 s interval. The clips are independent, not proposals for runtime inputs. Raw tracks are rechecked against the commanded curves. Every 30 Hz pose was sampled via fresh glTF import for moving versus fixed and moving versus ship triangle overlaps; no intersecting pairs detected. This is discrete testing, not continuous dynamics. The same 841 route positions as the earlier hull trial were rechecked with both accessories present against three visual LODs and the collision assembly. A diameter .60 m, height 1.80 m probe uses 61 vertical samples per position. Zero unsupported or blocked points; measured minimum margins .039 visual / .040 collision. Review gauges and backgrounds are not asset geometry.

UV0 uses member-oriented tiling maps at a nominal 512 px/m. UV1 is uniquely packed per editable child mesh, not a combined lightmap. Metallic and roughness are scalar factors with embedded base color texture data or constants. Four source maps are packed; the lamp uses the brass map plus color factors. No external paths, normal or AO maps, or URP material assignments are required to inspect the GLBs. The two LOD0 assets respectively have 12 and 8 primitives. Profile material sharing and batching on target hardware.

- **qa/reimport.json**: neutral per-part extents and dependency checks. Use **qa/fit.json** for explicit 30 fps frames; a generic importer opening an animated clip at its default fps may show an interpolated pose.
- **qa/editable.json**: packed maps, per-island topology and binary digests. **qa/audit.json**: counts, PBR slot counts and maximum key errors. **FILE_HASHES.json**: archive members.
- **previews**: material factors, actual triangulated wireframes, front / side / rear, in-context poses and the 1.80 m reference gauge. Charts use the embedded source maps. These are offline Cycles renders, not native game screenshots.

CORE still owns final sockets, gameplay motion, shoulder reach, stop geometry, moving camera, lighting, colliders, LOD remapping, native Unity URP and Mac performance. No prior asset files have to change to review this kit.

## Optional reproduction in a copy
Use a separate directory. VESSEL means the original SK-01 exports folder. The fit/render scripts only read those assets. The audit script is a standalone Python 3.12 check of delivered binaries against stored data.

    blender -b --factory-startup -t 2 --python-exit-code 1 -P source/build.py
    blender -b --factory-startup -t 1 --python-exit-code 1 -P source/review.py
    blender -b --factory-startup -t 1 --python-exit-code 1 -P source/editable.py
    blender -b --factory-startup -t 1 --python-exit-code 1 -P source/fit.py -- VESSEL
    python3 source/audit.py
    blender -b --factory-startup -P source/studio.py -- wheel
    blender -b --factory-startup -P source/studio.py -- lamp
    blender -b --factory-startup -P source/studio.py -- fit VESSEL states lantern scale
    python3 source/palette.py SHP-09
    python3 source/palette.py SHP-12

