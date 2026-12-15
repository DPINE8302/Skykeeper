# Grafted eaves  |  Theo · SK-26 v001 · Batch 05

**Two new catalogue candidates.** This is one isolated 3 × 6 m section and a mathematical registration check for two buildings, not two houses, a construction system release, structural certification or a world edit. No peer geometry is stored here. The previous L-02 study is preserved; its corner conflicts are still open. CORE reviews the proposed shared heights and all native engine behavior.

## Five-minute inspection

1. Open `Source/SK-26-Bench.blend` in Blender 4.3.2. The left cornice has open rafter pockets and a central seat. Its two test rafters show the heel fit; the opposite ends are intentionally free in this bench. The adjacent return has its removable stones fitted. The binders and plugs are subparts, not additional assets.
2. Open `Source/TRM-02.blend` or `Source/TRS-02.blend` for editable grouped solids, packed maps and triangulation at export. All three .blends reopened. The six distinct GLBs in `Models` clean-imported at origin, unit scale. See `Tests/reimport.json` and `Tests/state.json`.
3. See `Evidence/Measured.png` for four true cuts through the **imported LOD0 triangles**. These are line intersections, not inferred silhouettes. `Tests/cut.json` records the segments for the three cut planes. Perspective, wire, front, rear and side files are separate for each part. TRS-02 presents the grained broad face as front, with a separate axial end view.
4. `Evidence/Eaves.png` and `Human.png` place these parts on a single SK-02/08/14/20 section. `Cut.png` and `Crest.png` hide the roof clay and gables to inspect the timber. The 1.83 m mannequin is a scale aid. No new floor route is claimed: the earlier independent 80.26 m L-02 circulation proof is held unchanged.

| ID | Width × height × depth (m) | LOD0 / 1 / 2 triangles | Status |
| --- | --- | ---: | --- |
| TRM-02 shadow cornice | 3.00 × .30 × .45 | 2388 / 1064 / 632 | Full return, removable closure stones included |
| TRM-02 with blind child disabled | same envelope | 2096 / 852 / 452 | Framing configuration, same catalogue ID |
| TRS-02 rafter | .20 × .28 × 3.60 | 6396 / 804 / 356 | Plumb cut and horizontal seat verified |

Limit 12000 / 5000 / 1000 per ID. Original profiles and surface work based on Family-01's alternating dentils and restrained lapis accents and Family-02's pegged, grain-led framing. Sheet 08 informs the common timber-to-masonry scale. No art is embedded or extracted from the references.

## Assembly contract

Use glTF right-handed metres, Y up. Blender (X,−Z,Y). No mirroring or negative scale. Activate one render LOD and one matching collision set.

**TRM-02.** Join from the left at (0,0,0) to +X=3. Local Y [−.065,.235] and Z [−.300,.150]. Anchor the **root** at Y=3.600 on the existing cap. The lower lip projects outside the wall with 5 mm clearance; it does not require cutting the wall. Top lands reach 3.835 m. The projecting edge casts a shadow over recessed blue dentils.

- **Framed eave:** disable the entire `OPT_BlindSlots` child including its three collision nodes on every LOD. The two resulting 206 mm channels centre on X=.75 and 2.25. Their bearing beds sit 12 mm above the wall. The central 258 mm recess centres on X=1.50 with surface at 3.823 m. Its raised face seats the existing 12 mm steel plate, flush at 3.835 m. Six static box nodes remain. If the keyed frame is absent, do not leave the pockets open.
- **Gable return:** retain the three removable blind stones and all nine static box nodes. Their tops restore a continuous supporting level. At an end seam use the join socket, not the render bounds of an individual tooth. Slots are cut into the geometry, not painted cavities. The pads are registration features, not an engineering assertion.
- In the trial, front root (0,3.6,0); rear (3,3.6,6), yaw 180°; end pair at (−.15,3.6,3) and (−.15,3.6,6), yaw +90°. The side-wall offset belongs to the isolated cut, not a proposed change to any Atlas footprint.

**TRS-02.** Family text asks for grain on local +X while catalogue dimensions place length on Z. The root preserves .20 × .28 × 3.60. Its child `Grain_X` rotates local +X to root +Z. Mesh UVs, end cuts and sockets use that child frame. **Do not flatten and rotate twice.** The root lies at the upper shoulder tangent above the start of the roof pitch. Root Z extends approximately −.412599 to +3.187401 m. `SOCKET_Seat` marks the horizontal pad, `SOCKET_Heel` the rear notch and `SOCKET_Crown` the plumb end. Two convex metadata hulls keep the seat cut open. Fastener heads set the .20 m width.

- The measured ROF-01 bearing surface begins .112 m behind the eave. Over the remaining 2.888 m it rises 1.350 m. Use pitch atan(1.35/2.888) = 25.053809° for the rafter, not the decorative verge angle. At X=.75 and 2.25, set A=(X,3.835,.112), B=(X,3.835,5.888). Apply **negative** pitch about local X then yaw B 180° about world Y. This points both plumb faces toward Z=3. Use the exact transforms in `Tests/fit.json`.
- Raise the earlier upper group as one test to E=3.835, preserving field, crest, verge, gable and truss relationships. Only the test changes. SK-20's already packaged E=3.612 study does not contain this cornice. Never mix these heights piecemeal. The current chain is wall 3.600 → rafter pads 3.612 / shoe rebate 3.823 → common upper datum 3.835 → crest 5.400.
- MAT-02 limestone and MAT-05 oak reuse the original 2 m / 1024 px surface library. MAT-05_End uses a separate .5 m end cut. MAT-08 bronze, MAT-03 lapis and MAT-04 brass are accents. Preserve linear normal textures, sRGB base colour, repeating UV0 and multiplicative COLOR_0 tint. Tangents, UV area, finite attributes, winding, image embedding and raw stock bounds are tested separately from the imported hierarchy. Generate native UV2 if baking and validate URP response before acceptance.

## Measurements and decision points

- `Tests/fit.json`: **9,854 vertical comparisons in nine interface sets at each of three LODs**. This covers rafter, field, cornice, slot, shoe, truss, blind return, wall, plinth and floor interfaces. The largest wall-bed recess is about 0.101 mm at decorative mortar. All other tested absolute surface departures were below .01 mm. Positive numbers indicate overlap, negative indicate clearance. This tests contact only, not strength.
- Matching end profiles had zero measured bound mismatch at 1 μm reporting precision. Nine joint rays across ±.1 mm of the transverse join stayed within .001 mm of the top. Opposed rafter cuts measured .998 mm apart (1 mm target). Side clearance at pegs was 3.000 mm per edge within .001 mm.
- `Tests/clearance.json`: clipped imported triangles give 5 mm apron setback, 7 mm rear notch clearance from the 150 mm wall face and a lowest new surface at 3.535 m. There is 1.135 m between the new geometry and the 2.4 m clear door head. The earlier truss pendant, now at 3.185 m in this cut, is lower. This does not test Unity colliders, controller or navigation.
- Both consumer registrations used the actual threshold socket, preserving the 18 × 15 m L-02 and 24 × 18 m L-03 definitions. L-02 front bay offset +3 m, yaw 105°, threshold within .072 mm of (−2680.82,321,−670.21). L-03 offset +12 m, yaw 90°, threshold at (−2528,319,−480). Four portal-coordinate checks round-tripped below .12 mm. The second consumer was **not** built or furnished. Seven matching prior model digests per LOD and the frozen SK-20 plan SHA guard the existing fit. No room was moved.

**CORE open list:** select the authoritative height recipe; inspect erosion/contact at close range; check that disabling the blind parent suppresses its colliders across all LODs. Confirm load-bearing return support, mechanical fixings, drainage, end caps and wall/trim continuity. Resolve the SK-20 four corner and two interior T contacts. Full spans, intermediate supports, ceiling, canopy, terrain transitions, Unity import, native shading, collider setup, navigation and frame cost remain open. The six-metre cut does not solve either full footprint.

## Replay on a copy

Run `sha256sum -c SHA256SUMS.txt` first. Use Blender 4.3.2 and a system Python with numpy, scipy, Pillow and DejaVu. Define B=`blender -b -t 2 -noaudio --factory-startup --python-exit-code 1 --python` as a shell string. Variables SK02, SK08, SK14 and SK20 point to their own extracted Models directories; SK20 also requires its sibling Tests directory. No repository access or prior files are needed just to inspect the bench and two packed sources.

```sh
python3 Source/maps.py
$B Source/build.py
python3 Source/verify.py Models/*.glb
$B Source/clean.py
$B Source/clearance.py
$B Source/render.py -- TRM-02 TRS-02
$B Source/fit.py -- "$SK02" "$SK08" "$SK14" "$SK20"
$B Source/trace.py -- "$SK02" "$SK08" "$SK14" "$SK20"
python3 Source/plate.py
$B Source/context.py -- bench draw "$SK02" "$SK08" "$SK14" "$SK20"
$B Source/bench.py
```

Rebuilding can change file digests. Keep the verified ZIP intact. The status manifest freezes the pre-transfer state; upload and review receipts remain external.
