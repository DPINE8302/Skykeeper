# Inventory for the missing village
**SK-39 · Batch 07 · Pippa · [#74](https://github.com/DPINE8302/Skykeeper/issues/74) · private v001 candidate**

![Two independently operated pine tools in the isolated L-10 fit](review/Orchard.jpg)

The Cloudwood tree on the upper register stays behind when its matching drawer is removed. The seed keeper can still identify the missing lot, as the Seed cooperative story suggests. The adjacent orchard screen is an unassigned size-and-use trial, not a new installation. Its paired apple rings and juice-stained rails should read clearly against the darker oiled seed cabinet.

## Two authored catalogue IDs

Asset | Width × height × depth | Triangles at LOD0 / 1 / 2 | Check
---|---|---|---
AGR-06 drying screen | 1.50 × 1.10 × 0.60 m | 2854 / 870 / 228 | [fresh GLB imports](review/AGR-06-readback.json)
AGR-08 seed drawers | 1.10 × 1.20 × 0.60 m | 2928 / 856 / 228 | [fresh GLB imports](review/AGR-08-readback.json)

**AGR-06 · Apple lane.** Four feet with separate dark splash bands, grey end grain, two captured sliding trays, open slats, real cored apple rings, a brass lot marker and a bleached lapis frieze. Family-08 and Sheet-01 inform the details; the screen has no registered building consumer in Atlas 1.2. [Fruit detail](review/Rings.jpg).

![Screen perspective, mesh, front, side and rear](review/AGR-06.jpg)

**AGR-08 · L-10 Seed cooperative and K-06 Imperial granary.** Six open-topped bins travel independently. Three separate grain loads leave the other three slots genuinely empty. Polished pull centres, brushed side rails, low-density knots and grey cuts contrast with the wet soil-darkened feet. Preserve the carcase tag **TAG_Cloudwood** if removing **Slide_East3**. The names East and West distinguish the columns within this rig, not map headings. [Stock detail](review/Archive.jpg).

![Cabinet perspective, mesh, front, side and rear](review/AGR-08.jpg)

## Mechanical checks from imported geometry

![Fruit and seed transfer review, three separate operations](review/Operation.webp)

* Screen beds sit at **438 / 882 mm** with **444 mm pitch**. Pull either tray **290 mm** toward the user. At full stroke 224 mm remains above the lower runners. Actual ring geometry lifted 50 mm and moved forward to clear the upper rail before continuing vertically. All 20 fruit islands passed **1,972** sampled placements against the whole rack and neighbouring slices. These are reversible load tests, not individually rigged fruit.
* Drawer beds sit at **174 / 487 / 800 mm**, **313 mm pitch**. Full-size kernel tops reach **316 / 629 / 942 mm**. The three load meshes sit on the beds with 1.5 mm minimum measured side reserve. Pull one drawer **298 mm** to work, leaving 194.5 mm above the shelf. Support the empty drawer when moving farther: **545 mm** total frees the Cloudwood drawer. There is no simulated latch or stability guarantee.
* All eight carriages have **2 mm** nominal lower running allowance. The [clearance log](review/service.json) covers 2,936 independently sampled slide positions including 602 loaded states, 792 vertical probes and 2,036 fixed-base grip rays. No exclusion hits. [Full-size restocking](review/stock.json) also checks separation of all 16 co-resident pairs transverse to travel. These are sampled tests, not continuous physics.
* [Following-worker test](review/stance.json): stand for the high loads, crouch or kneel for the low ones. Back away with the grip; longest shoulder-to-grip line 615.3 mm. No fixture hits along 9,336 radial arm probes, excluding the last 50 mm at the grip. The separate fixed-height service rays are abstract clearance probes, not a character pose. One worker at a time: do not count the working position as a simultaneous passing lane.

## Proxy circulation

[Measured plans](review/Routes.svg) · [numeric results](review/room.json) · [1.75 m scale](review/Scale.jpg)

Both walks retain **235 mm extra** beyond a 300 mm player radius, with **35 mm** to the back wall. Measurement conservatively reserves full extraction end to end rather than only the closed collision box. Doors are held open, with the two fixtures outside the swing reserves. L-10 is an 84.459 m pass through Seed bins, Supply and Repair (4,236 points per LOD); K-06 is a separate 58.637 m pass through Receiving, Supply and Ration bins (2,942 per LOD). Only the cabinet appears in K-06. No actual placement, approved room, other set dressing or Unity claim.

![Two walk cameras, L-10 on the first row, K-06 on the second](review/Walk.jpg)

Open **out/Proof-Orchard.blend** at 24 fps. Frames 1–180 show three operations; 181–1521 show the first continuous walk; 1522–2444 are the second. The cut is between two independent proxy maps. Camera positions were checked at all 2,264 walk frames after reopening. The lower-left still uses a fill-lit doorway frame from that same path; the compact loop samples the three operations at four frames per second. [Packed files and timings](review/proof.json) · [clip readback](review/clip.json).

## CORE handoff

- Metres, Y-up GLB, +Z front, centre between feet at ground. Translate **Slide_*** in local GLB +Z (Blender −Y), never the pull by itself. Keep the child payloads **Harvest_*** and **Seed_*** as separate visibility controls. Use LOD0 for interaction; LOD1 simplifies the rings and seeds; LOD2 uses thin distant shells, no loose contents. The **COL_Box** empty records one suggested closed blocking box per prop. Update the swept reserve separately during service. No runtime collider, scripts or prefabs have been installed.
- Primary MAT-07 pine, 256 px/m for ordinary tiling, bespoke graphic cards, original authored swatches. [Atlas](review/Materials.jpg) uses a shared 2048² base-colour and ORM pair with ten-pixel borders. [Atlas QA](review/atlas.json) records 28 → 5 and 65 → 10 LOD0 source-to-runtime primitives. Use one export set only; deduplicate identical atlas images at import. [Atlas reimport](review/atlas-import.json) · [vector QA](review/vectors.json) · [coplanar screen](review/surface.json). The candidate fixes a tilted foot plane, a rear brace and coincident rail ends found in development.
- Source: six packed editable masters, one separate review blend, ordinary and shared-material GLBs, analytic swatches and rebuild scripts. LODs, alternate exports, demonstration proxies, loose contents and views do **not** add catalogue IDs. Choices follow Atlas 1.2, Family-08, Sheet-01, Lantern overview and base `e7e2098b4c35fec88a01bbbb3818b49659bfbf70`. CORE owns native URP import, IK, collision policy, world fit and approval.

### Reproduce in a fresh private directory

Use Python 3 with NumPy and Pillow, Blender 4.3.2 with local NumPy, Bash and ImageMagick. Create **out**, **tmp** and **review** first. This is a rebuild recipe; do not overwrite an existing ZIP or prior revision.

```bash
set -e
mkdir -p out tmp review
b() { blender -b --factory-startup -t 2 --python-exit-code 1 -P "$1.py" -- "${@:2}"; }
python3 maps.py
b screen; b drawers; b validate AGR-06 AGR-08
b surface; b service; b stock; b stance
python3 atlas.py; b atlascheck; python3 vectors.py
b room; python3 route.py
b gallery AGR-06 AGR-08; b details; b proof render
b motion; python3 motion.py encode; b portal
bash boards.sh AGR-06 AGR-08
python3 pack.py
```

