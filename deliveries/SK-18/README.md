# The pool reader and the surveyor · SK-18 / v001

Two original Moonreach instrument candidates by Sol. Open **render/night.png** for the common lighting study, **qa/scale.png** for true relative size and readout close-ups, and **qa/readings.mp4** for independent movement. The motion clip is an eight-second GLB raster study, not gameplay. No character, stage, collider, alternate format or LOD counts as an additional asset.

## The instruments

| Catalogue ID | XYZ, measured all levels | LOD0 / LOD1 / LOD2 triangles | Design |
|---|---|---|---|
| AST-05 Moon dial | 700 × 700 × 100 mm | 15,648 / 6,844 / 1,872 | Eight phase silhouettes on lapis, cut brass register, separate reading hand |
| AST-10 Brass sextant | 320 × 300 × 80 mm | 9,988 / 4,200 / 744 | Open index window, enamel arc, adjusting wheel and bronze rear grip |

These are civic astronomy and water-level props. Nothing is coupled to S2, a real astronomical solution, an input map or a solved puzzle state. The dial is designated M4 in the family list and referenced by M-06, the reflection bath under M1. AST-10 has no assigned room. Keep the separate authority of the two Atlas records. Do not revise the map or commit to a final mount from this composition.

The visual vocabulary comes from Family-09, Sheet-05 and both Moonreach direction plates: enamel inside the warm border, restrained star indices, alternating thickness, negative space through the metal frame. Each silhouette, surface recipe and studio scene is procedural original work, not a lifted asset. The orthographic comparisons in **qa/AST-05-views.png** and **qa/AST-10-views.png** fit their subject independently. For consistent measured scale use **qa/scale.png**.

## Install and inspect

Use **source/AST-05.blend** and **source/AST-10.blend** for editing. Both masters hold three visible mesh groups, named anchors and twelve packed bitmaps. **source/Still-Pool-Review.blend** is a separate review scene from the imported GLBs with a narrative lighting set; its additional geometry is not a game module. All three reopened with scripts disabled. Import one GLB per visible level from glb/; copy the local pose through LOD switches and keep one collider set. The named root of each level is at the centre of its authored envelope. Coordinates below and in qa/reimport.json are **right-handed glTF metres**, +Y up and +Z toward the reader. A +Z-forward Unity conversion may mirror X and reverse winding and tangent sign. Respect the importer: do not mirror or invert angles twice. qa/axis.json verifies only the Blender/glTF round trip.

**Dial controls (proposed).** Sight_Centre, Moon_Z and Reader_Z share (0,0,0). Socket_Wall = (0,0,−0.05); Socket_Use = (0,−0.224,0.046). Rotate the phase plate and hand independently around local Z. Both admit a full turn. Phase_Full starts below centre and reaches Index_North's meridian at 180°. The eight phase centres advance clockwise from the north marker in 45° intervals. Reading in face divisions = (−angle × 56 / 360) modulo 56, north at zero. The display starts between ticks at 52.5. The chapter ring has 56 physical slots, 2.40 mm deep, on LOD0/1. The numeral furniture is raised; the marks are recessed.

**Sextant controls (proposed).** Sight_Centre and Index_Z share (0,0.086,0). The reference line is local down. Rotate the index −40° through +40° around Z. The visible arc register runs from 0 to 80, labels every 10 divisions. At rest +10° frames the numeral 50. Needle_Tip sits at (0,−0.226,0.014) under the index. Adjust_Z at (0,−0.169,0.026) is a separate full-turn wheel under Index_Z. The 41 physical slots are 1.45 mm deep on LOD0/1. Socket_Grip = (−0.059,−0.010,−0.040); Socket_Use = (0.012,−0.107,0.039). Horizon_Point is a visual registration cue only. No optical pass or wheel-to-index transfer is encoded.

**Interaction level.** Force LOD0 while reading either instrument; LOD1 retains the cut slots without numeral strokes. LOD2 retains the silhouette and pivot hierarchy without an active scale. The blue-and-ivory readout opening was widened after the first trial covered part of the numeral. A coplanar star cap was recessed; the left and right casting braces no longer share coincident edges. The first 2,320-triangle far dial exceeded budget, now 1,872. The animation study uses only the visible exported geometry, not the proxy volumes.

**Player reach, not a native fit.** The common-scale camera is 1.62 m above nominal floor. In the separate fixture, the dial is centred 1.521 m above floor and the sextant 1.406 m. A 1.80 m, 0.32 m radius visitor stopping at z=0.610 m leaves 41 mm to the foremost counter edge. At the two socket heights the horizontal reaches are 564 and 449 mm. See qa/stage.json. Reserve a 1.20 m aisle in front of the fixture. Actual shoulder motion, wall hardware, sight lines, placement, camera clearance, accessibility and route tests belong to CORE. No level geometry or live player traversal is supplied.

## Collision and transfer notes

Import collision/ separately, disable rendering and map the sensor volumes to nonblocking interaction triggers. Dial: 17 fixed shapes, 3 movable and USE_Dial. Sextant: 14 fixed, 3 movable and USE_Survey. Rims are segmented into individual convex boxes, not one filled hull. Map each group to the visual pivot with the same name. Preserve the moving transforms once, not twice. Intentional intersections within one rigid assembly are not contacts between independently moving parts. Small grip ridges and engraving do not require independent collision. Where native performance demands it, replace multiple stationary sectors with a single broad fixed proxy away from the detail camera. Validate every replacement in-engine.

Use the common MAT-04 family (brushed, burnished and pale brass), MAT-08 bronze, MAT-03 lapis and MAT-01 ivory. This close-use variant darkens the enamel and reduces oxidation relative to the outdoor armillary; it does not replace any global material. UV0 repeats at a nominal 512 texels/m; qa/audit.json measures area-weighted densities between 511.98 and 513.21. BaseColor is sRGB. In linear ORM, R is white, G roughness and B metallic. For URP Lit, map B to metallic R and 1−G to smoothness A. Share confirmed identical maps by hash, not by name alone.

The two moving components per item also carry independently packed UV1 authoring pages. Node extras point to the 12 optional indexed PNG masks under maps/paint/; index.json maps palette values to surfaces. Each chart has four texels of margin. These are small-file paint templates, not required runtime maps. Separate pages deliberately favor independent editing over dense use of the texture square. Strip the extra channel and weld equivalent vertices if no paint is required in-game. Avoid treating UV1 as a shared static lightmap. Fixed surfaces have UV0 only.

## Evidence

- **qa/reimport.json**, **qa/audit.json**: factory-reset Blender imports then binary inspection of all six GLBs. Within 18k / 7k / 2k, packed maps, no external URIs, zero degenerate faces or UV0 triangles, no anomalous normal/tangent lengths or reversed normals; no boundary or greater-than-two-use edges after a 1 μm positional weld within each mesh. Manufactured assemblies are not claimed as a single fused solid.
- **qa/atlas.json** records UV1 overlap checks. **qa/register.json** measures both edges and depths of the actual cut floors and verifies all eight lunar bezels in the near levels. Worst slot centre error under 0.000002°. The label fonts are geometry, not an optical text-recognition result.
- **qa/travel.json**: 360 poses per GLB, static vs primary, static vs secondary and primary vs secondary, 6,480 sampled pair tests with no surface crossings. The separate **qa/proxies.json** run checks 2,160 more group pairs on the two collision exports. Trigger volumes excluded. These tests are not dynamic physics.
- **qa/support.json** gives a separate geometric lower bound across the specified ideal turn ranges. For each stationary triangle, find a direction separating it from the moving triangle set. Over a full revolution the directional support is bounded by each vertex's transverse radius and axial position. For the limited arm, use the sinusoid maximum inside −40°…+40° or the larger endpoint. The wheel remains inside its own cylinder and below or in front of each fixed triangle. The minimum conservative visual bound across all three levels is approximately 3 mm on the dial and 1 mm on the sextant. Assumes centred rigid rotations and unit scale. No continuous collider guarantee or engine approval.
- Outstanding: CORE owns final M-06 siting, clipping, grip, interaction travel, native Unity/URP conversion, LOD switches and performance. Browser readback is recorded separately by Alise; this ZIP is immutable evidence of the local candidate only.

## Reproduce in an empty working copy

Tools used: Blender 4.3.2 with glTF I/O and CPU Cycles, Python 3.12 with NumPy, SciPy and Pillow. Diagnostic illustrations use g++, DejaVu Sans and ffmpeg (H.264). Inspect supplied source before running. Copy only source/ beside empty output directories; the motion encoder does not overwrite an existing video.

    mkdir -p glb maps qa render collision
    python3 source/maps.py
    blender -b --factory-startup --python-exit-code 1 -P source/make.py -- all
    for s in reopen orientation travel proxies; do
        blender -b --factory-startup --python-exit-code 1 -P source/$s.py
    done
    for s in audit paint register support plate motion; do
        python3 source/$s.py
    done
    blender -b --factory-startup --python-exit-code 1 -P source/render.py -- night 1360 80
    for s in stage source_check; do
        blender -b --factory-startup --python-exit-code 1 -P source/$s.py
    done
    python3 source/scale.py

For the studio shots replace “night 1360 80” with “05-front 1000 24”, “10-front 1000 24”, “05-wire 850 14” or “10-wire 850 14”. Rebuild metadata and render sampling can vary. To verify the original extracted package, run sha256sum -c CHECKSUMS.sha256 in that directory.
