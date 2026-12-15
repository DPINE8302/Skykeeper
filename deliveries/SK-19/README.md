# SK-19 · The split sun / B5, RF-02
Finn · Batch 04 · v001 · two removable attachments for CORE review. No hull, helm, world, persistent rig or engine changes. Open **source/SK-19.blend** in Blender 4.3.2. Scrub 1–61. The visible authoring kit combines the two LOD0 attachments, with the mast foot at file origin. Select a linked solid to edit a fitting. Select the sail’s pressure faces in Basis or one of four matching reef keys. Non-primary variants are hidden from the default view, not deleted.

## What the assets do

| ID | Neutral design metres X / Y / Z | LOD0 / 1 / 2 triangles | LOD0 materials / primitives |
|---|---|---|---|
| SHP-04 • pine mast | .28 / 10 / .28 | 6,796 / 3,220 / 340 | 6 / 8 |
| SHP-05 • cream sail | 6 / 8 / .20 in its own frame | 16,868 / 6,088 / 1,700 | 6 / 12 |

A heavy brass foot spreads load onto the existing deck plate. Twin cleats and the lapis register face the wheel. A sliding collar carries an inclined head yard. Two stays terminate together at the masthead. The lower boom remains fixed above the cabin while the head yard drops and tilts; the cream pressure faces gather into four shallow folds. Motion is a keyed reef study, not cloth dynamics or a separate mast-lowering mechanism. The split solar disc is printed through both faces, not two rigid meshes. Family-13 and Sheet-09 informed the silhouette and craft; measured Atlas dimensions controlled the fit.

## Rig contract

- One metre units, right-handed glTF: Y up, +Z bow. Blender (x, −z, y) → glTF (x, y, z). Convert axes, handedness, winding and tangents once. Check the asymmetrical +X boarding side after import. Do not introduce negative scales.
- Keep the existing Cutter_WL from SK-01, not a root per asset. Parent SHP-04_MastFoot to its **SKT_MastFoot** at (0, .70, 2.61) with identity local transform. **SKT_Sail** belongs to the mast at local (+.214, +2.32371, 0), already yawed +90° about Y. Parent SHP-05_SailPivot to that socket with zero offset and no extra turn. Local sail X points aft, local Z toward the boarding side. In the boat frame the set sail therefore measures 0.20 × 8 × 6 m. The 0.214 m spacer is intentional.
- Either use both **_Motion.glb** files at LOD0 for review or use the static **_LOD0/1/2.glb** files as renderer tiers driven by one clock. Never superpose Motion and LOD0. In a production LODGroup, keep one instance of the marker hierarchy, swap or rebind renderer children, and drive the same four morph weights per tier. All three tiers carry the same controls and neutral pose. The Motion study uses 61 keys at 30 fps from 1/30 to 61/30 seconds, span 2 s. Drive exact glTF channel targets SKT_TravellingRing translation, SHP-05_Yard translation and rotation, and SHP-05_Silk_L0 weights. Reverse time for deployment. Keep both source clips synchronized; two independently advancing clocks can detach the collar.
- For the collision-only alternative, import UCX_SHP-04_MastFoot under the same mast socket and UCX_SHP-05_SailPivot at the same SKT_Sail. Use only one copy of the SKT_Sail marker. The mast and fixed lower spar proxies are convex guard volumes; hide their renderers. The elevated flexible canvas, head yard, stays and hardware must not be walkable. No wind controller, joint simulation, lens avoidance or physics layers are included.

## Measured checks and limits

- **qa/fit.json** identifies the exact dependencies by SHA. Unchanged SK-01 hull/deck/cabin and the SHP-09 wheel from SK-13 were independently reimported. The 16 foot samples hit the +.70 m walk surface. No mast/helm or sail/ship triangle overlap in those tests. At LOD0 the closest sampled lower-mast vertex to the helm was .590 m. This is a vertex sample, not an exact continuous gap.
- The 0.60 × 1.80 m crew proxy traversed 841 original loop and cabin-entry positions plus 307 new foredeck loop positions per set, with 61 axis samples each. Four sets: three visual levels and collision. Zero missing supports or sampled penetrations; least allowance 39 mm visual and 40 mm collision, both at the wheel station. **previews/Route** shows the two paths on simplified projected outlines. CORE must test the real moving capsule, stance, reach and recovery.
- **qa/retarget.json**: 61 sampled frames × three static GLB tiers after copying the actual Motion channels, no blocked frames in the checked moving-vs-boat, slider-vs-mast or head-vs-foot pairs. Canvas XY projected triangle winding remained consistent in the sail plane. At LOD0 the printed cloth’s top fell from 10.586 to 4.583 m above water, while the mast remains 10.70 m high and the halyard stays attached above the reef. The sleeve and yard joint follow within 1 µm at the sample points. The sail’s top eye is not a bridge-clearance mechanism. Hardware knowingly overlaps at intentional attachment seats. Compression of the painted graphic during reefing is stylized, not conservation of textile area. No continuous self-contact solver or turbulence test.
- **previews/Eye** is the unobscured review camera at (.41, 2.34, 1.324). The forward ray to (.41, 2.23, 5.50) and a shoulder ray from (2.365, 2.43, .53) to the eye stayed clear through all 61 poses. A horizontal fan sampled at 1° found the pole at −22° to −14°. This is real occlusion left of center; do not use that sector as the only cue for a navigation prompt. The body gauge is a separate illustration, hidden from the eye camera. No production camera position chosen.
- **Free sailing trial only:** 61 poses × 31 roll angles, −15°…+15° at 1° increments around vessel +Z at the waterline. Rig swept X −2.839…+3.039 m; lowest Y +.642 m, highest +10.703 m. Allow for roll beyond the static 4 m beam. Moor level at B5; no rolling at the pier. No harbor overhang, superstructure, fin, platform movement, wave or final physics clearance claimed. CORE owns approved operating limits.

## Surface, geometry and disclosure

Three packed JPEG maps are embedded where used. MAT-07 pine: 768 px per 1.5 m repeat. MAT-04 brass: 205 px per .4 m. MAT-26 sailprint: 3072 × 4096 over the 6 × 8 m neutral pressure field, approximately 512 px/m; aligned mirrored pigment, seam and dart print, procedural weave. UV0 repeats on spars. Bronze, lapis, bindings and tar are scalar PBR. UV1 is an independent per-mesh nonoverlap face-chart set; it is not a completed game lightmap bake. **qa/uv.json** measures density and positive-area overlap per mesh. **qa/editable.json** records source reopening, connectivity, orientation and hashes. Mesh groups may contain touching or seated solids. **qa/audit.json** checks raw binary lengths, images, control samples and triangle counts. No third-party geometry, character, controller or unrelated dependency is redistributed.

The initial pass auto-suffixed LOD sockets, allowing a trial fallback to mount the sail across the beam. Corrected the GLB exporter naming, added the exact socket to collision, removed that fallback and verified all actual orientations. The first eye still was obstructed by the temporary scale gauge. The corrected camera stage hides that illustration, never the kit or hull. Viewport, gauge, pool, lighting and QA paths are review evidence only. CORE must verify true lens FOV, import/rebinding, culling bounds, rolled motion, draw count, texture memory/compression and live URP on Mac. No scene approval.

## Reproduction

Use an empty staging copy; the authoring commands overwrite generated outputs. Python 3 with NumPy and Pillow, Blender 4.3.2, Inkscape, ImageMagick. The two paths below are the unmodified v001 export folders, not additional shipments. No prior kit is needed to open the blend or the two motion GLBs.

~~~sh
boat=/path/to/SK-01/exports
helm=/path/to/SK-13/exports
run() { tool=$1; shift; blender -b --factory-startup -t 1 --python-exit-code 1 -P "source/$tool.py" -- "$@"; }
python3 source/paint.py
run build
run review
run editable
python3 source/uv.py
run fit "$boat" "$helm"
run retarget "$boat" "$helm"
python3 source/audit.py > qa/audit.json
python3 source/plan.py "$boat"
python3 source/palette.py SHP-04
python3 source/palette.py SHP-05
for plate in Route MastMaterials SailMaterials; do inkscape "previews/$plate.svg" -o "previews/$plate.png"; done
for stage in mast sail pair; do SAMPLES=16 run studio "$stage"; done
SAMPLES=14 run studio fit "$boat" "$helm" cam
SAMPLES=12 run studio fit "$boat" "$helm" scale
SAMPLES=18 run studio fit "$boat" "$helm" water
~~~

Run the portable source/audit.py against the delivered files to recheck the package without needing Blender or the previous kits. Check FILE_HASHES.json and the external v001 receipt. The optional packager expects regenerated PNG proofs and refuses to overwrite an archive.

