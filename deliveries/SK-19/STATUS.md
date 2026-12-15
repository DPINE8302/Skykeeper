# SK-19 • The split sun • Finn / Batch 04
#37 • B5 / RF-02 • /root/finn • main e7e2098b4c35fec88a01bbbb3818b49659bfbf70 • claim b19f20c765b0e53388d910513dd4fde859d432c1

**Review candidates, not approval.** Two assets on the original SK-01 foot and wheel station from SK-13. One existing waterline root. No edits to the hull, helm, player or controller.

| ID | Design size (m) | LOD0 / 1 / 2 | Evidence |
|---|---|---|---|
| SHP-04 pine mast | .28 × 10 × .28 | 6,796 / 3,220 / 340 | [Register](previews/MastPerspective.webp) / [Mast](previews/MastFull.webp) / [Front](previews/MastFront.webp) / [Side](previews/MastSide.webp) / [Rear](previews/MastRear.webp) / [Wire](previews/MastWire.webp) / [Materials](previews/MastMaterials.webp) |
| SHP-05 cream sail | 6 × 8 × .20 | 16,868 / 6,088 / 1,700 | [Study](previews/SailPerspective.webp) / [Front](previews/SailFront.webp) / [Side](previews/SailSide.webp) / [Rear](previews/SailRear.webp) / [Wire](previews/SailWire.webp) / [Materials](previews/SailMaterials.webp) |

[Set](previews/Reef1.webp) · [Halfway](previews/Reef31.webp) · [Reefed](previews/Reef61.webp) · [Wheel stance](previews/BridgeScale.webp) · [Helm eye](previews/Eye.webp)

Repaired an LOD pivot problem: Blender suffixed alternate socket names and the fallback fit pointed the sail athwartships. Now the three mast LODs and collision expose SKT_Sail without a suffix, no guessed transform. The test fails closed on missing sail socket or swapped axes.

- [Actual fit](qa/fit.json): 841 existing + 307 foredeck positions, 3 visible LODs and collision, no sampled penetration, 39 mm least visual margin, 40 mm collision. Single root. Eye forward and shoulder rays clear through 61 poses. The mast occludes bearings −22° through −14° on a 1° fan. Do not promise an unobstructed panorama.
- In 1,891 pose/roll samples the rig swept X −2.839 to +3.039 m. This is a proposed ±15° free-sail envelope, not the pier clearance. Moor level. CORE must verify safe roll, camera, pole occlusion, draw budget, blend shapes and native Unity on Mac.
- [Clean import](qa/reimport.json) · [Editable reopening](qa/editable.json) · [Actual density and UV1 overlap](qa/uv.json) · [Binary & key checks](qa/audit.json) · [Source](source/build.py)

[Full assembly](previews/Bellwake1.webp) · [Reefed](previews/Bellwake61.webp) · [1.80 m scale](previews/RigScale.webp) · [Crew route drawing](previews/Route.webp) · [Retarget checks](qa/retarget.json) · [Setup and open gates](README.md)

The same 61 sampled channels were applied to all three static renderer tiers. The painted cloth top lowered from Y 10.586 m to 4.583 m. The mast and upper stay are still present. Never assume a reduced overhead operating envelope from reefing.

[SK-19-v001 receipt](v001.json) • 33866927 B, ZIP CRC and 57 internal SHA-256 checks verified.

[Alise website verification](https://github.com/DPINE8302/Skykeeper/issues/37#issuecomment-7745030542): private OneDrive fresh download compared byte-for-byte. 33,866,927 bytes, SHA-256 751ac57ec593b5ab4704f2204448adb9b0e423be6fcbbadda1317d1915f4bea6. Archive unchanged; CORE review remains open.
