# SK–01 · Cutter / waterline fit candidate · v001

**Skykeeper Refresh 1.2 / Finn / Batch 01 / review, not release.** Three commissioned meshes. The other vessel catalogue IDs are future attachments, not part of this package. Nothing here proves Unity, Mac frame time, flight or a commissioned room. The aft cabin is a shell. The entry is an open passage, not a hinged door.

| Part | X × Y × Z metres | triangles 0 / 1 / 2 | status |
|---|---|---:|---|
| SHP-01 · keel hull | 4 × 2.50 × 11 | 20,960 / 8,080 / 2,216 | fresh GLB import, B5 contact tested |
| SHP-03 · laid deck | 3.70 × 0.25 × 9 | 21,548 / 6,028 / 648 | fresh GLB import, deck support tested |
| SHP-02 · cabin shell | 3 × 2.40 × 4 | 22,124 / 7,584 / 1,800 | fresh GLB import, exterior loop + open entry tested |

## Start here
Open the packed **source/SK-01.blend** in Blender 4.3.2. The source uses individual solids and quad strips in one editable mesh per asset and LOD; select linked geometry to alter a single hardware fitting. Only LOD0 is visible initially. The authoring scripts rebuild the kit in an empty scene. Never execute them against unsaved work or in an approved version directory. Use a new staging folder.

For direct import use **exports/SK-01_LOD0.glb**, not three copies of the root. Each additional assembly LOD retains the root and neutral sockets for comparison. Use their child meshes to configure one LODGroup; keep only one controller and one set of markers. The individual SHP exports are alternatives for modular review, not additional items. Remove rendering for **SK-01_Collision.glb**, bind each UCX part at zero offset as an appropriate convex or primitive collider. Preserve the open rail threshold and cabin entrance. The decoration and service covers are fixed. No controller, fin, wing, mast, helm, rudder, sail, boarding plank or deployed motion is implied. Static outputs have no folded/deployed delta.

## Interface supplied to CORE and Kai
- One metre units, Blender X, -Y, Z maps to glTF X, Z, Y respectively, i.e. source (x, −z, y) → glTF (x, y, z). glTF is RH; Unity is LH. Have the importer convert winding and tangent handedness exactly once. Independently verify the forward bow and the **side of the dock** with the asymmetrical marker coordinates. If your importer flips X, do not assume the +X dock socket stayed positive: reconcile the placement convention before any actual rig bind. Do not ship negative scales.
- Root **Cutter_WL** = (0,0,0), center of design waterline, bow along encoded +Z. Extents: X ±2.00; Z ±5.50; Y −0.78 to +1.72 on the hull. Board_STBD = (+2.00, +0.70, +0.90) in encoded coordinates. Clear sill spans Z +0.20 to +1.60. Use the seven SKT_ empties as provisional attachment transforms, not proof that future rigged parts fit.
- B5 freeboard target +0.70 relative to the water surface; 364.70 m if the Bellwake plane remains at 364.00. Kai's QUA-01 and QUA-03 transform from local (X,Y,Z) to ship (3.75−Z, Y, .90+X). Five tested fender contact rays exactly meet the shoe at X=2.00, Y=0.53. 4,233 downward probes across collider surfaces from X=1.62–3.26, Z=.40–1.40 found no gaps outside ±3 mm. Flat level fixture only. The nominal +1.30 m transition to the B5 approach and lakebed/pile depth remain separate shore questions.
- Cabin roof supplies the full 3 m width above the walk. Lower frame narrows so the player can walk both sides, traverse the stern, turn back, step into the empty shell and return to the pier. A 0.60 × 1.80 m probe used 841 path samples per collision and visual LOD, along 61 vertical axis points. Least collision margin +56 mm, visual minimum +73 mm. This is a sampled static clearance test, not continuous physics, a camera test or the actual player controller. See **qa/clearance.json** for the polyline; check headroom, fall recovery, spring arm and boarding under actual motion.
- LOD0 total 64,632 tris; LOD1 21,692; LOD2 4,664. No screen thresholds or material batching assumed. Verify lighting, UV seams after compression, transparency/opaque emissive state, camera movement and CPU/GPU frame costs on the target Mac.

## Art and provenance
Original hand-parameterised geometry and procedural maps authored for this project. No scanned or third-party mesh pack. Reference studies: Atlas Arrival, Family-13 and Sheet-09; the brief and dimensions govern over the compact toy-like proportions of the family art. The flared keel, polished brass rubbing band, recessed hardware, worn dark oak cap and arcaded amber window lights use that visual language. Motion and hand-contact details are concentrated at the rail and the doorway.

MAT-11 teal lacquer 1 m, MAT-05 oak 2 m, MAT-04 brushed brass 0.4 m and MAT-03 lapis 1.5 m. Glazing is a stylised, **opaque** warm lit-state derivative of MAT-09; MAT-05 keel tar and rubbed rim are tint/roughness derivatives, not new catalog IDs. MAT-08 bronze is scalar PBR. UV0 carries member-axis repeat mapped near 512 px/m; curved and tapered pieces vary and small scalar fittings have no map. UV1 carries independently packed per-face charts for unique masks per part. These are not a full unique painted 512 px/m atlas or engine lightmap bake. Use appropriate chart margins before lightmapping. Pigment is procedural; no external maps are needed by the GLBs.

## Proof and reproduction
- **qa/reimport.json**: factory-clean imports, individual bounds, triangles, sockets, UV layers, normals, materials and dependencies. **qa/editable.json**: packed source reopened, connected components and Euler-edge checks, SHA-256 geometry inventory. Attached solids may overlap at intentional joints; the ship is not a single watertight print mesh.
- **qa/B5-contact.json**: independent ray probes on Kai's actual GLBs. The peer files are not redistributed. **qa/clearance.json**: geometric walk proxy and temporary axis marker readback. **previews/Section** slices the measured LOD0 vertex geometry. **previews/Materials** samples embedded texture data. Wireframe uses the actual triangulated export. The studio, water plane, lighting, test probes and illustrations are for review only.
- Studio perspective, orthographic bow/aft and lake treatments began before the final hidden deadwood sealing strip. See final profile, section and tests for the amended under-keel; contact footprint, primary surfaces and all dimensions are unchanged. Early WIP is not the shipping asset.

In a fresh staging copy with Blender 4.3.2, Python 3, NumPy, and optionally Inkscape for the SVG plates:

```sh
blender -b -t 2 --factory-startup --python-exit-code 1 -P source/build.py -- all
blender -b -t 2 --factory-startup --python-exit-code 1 -P source/review.py
blender -b -t 2 --factory-startup --python-exit-code 1 -P source/editable.py
blender -b -t 2 --factory-startup --python-exit-code 1 -P source/fit.py
blender -b -t 2 --factory-startup --python-exit-code 1 -P source/section.py
python3 source/palette.py
SAMPLES=48 PCT=100 blender -b -t 2 --factory-startup --python-exit-code 1 -P source/studio.py -- show aft side bow rear top
blender -b -t 2 --factory-startup --python-exit-code 1 -P source/studio.py -- wire
SAMPLES=48 blender -b -t 2 --factory-startup --python-exit-code 1 -P source/studio.py -- water
# Optional, with the matching SK-04 QUA GLB directory provided separately:
blender -b -t 2 --factory-startup --python-exit-code 1 -P source/contact.py -- /path/to/QUA-models
```

Use the delivery receipt beside this package in the private repo. Verify a fresh download with **tools/manifest.py --check** before promotion. CORE alone accepts or returns each ID after independent Unity URP review.
