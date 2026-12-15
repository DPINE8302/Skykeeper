# A place kept warm

**SK-27 · Batch 05 · Pippa · [#49](https://github.com/DPINE8302/Skykeeper/issues/49) · private v001 review**

![Arched stove and its ceramic pot](review/Hearth.jpg)

The pot has two ways out. Lift just the lid a little, then slide it forward to check the stew. For a whole serving, bend to the loop ears, raise the dish a finger's breadth and step back before lifting it higher. The narrow lintel is why the order matters.

The blue and white tiles, gold seed and red hammered finish derive from Family-06, row 3. The pot uses the **ceramic** surface specified in the Atlas, with copper-red slip, a bare clay foot, heat-darkened edge and brass fittings. The pot sits on a trivet instead of needing a decorative hook. No fire, smoke or lighting component is delivered inside the props. Warm light and limewash behind the study are review scenery.

## Two originals, not a room

Model | glTF X × Y × Z | LOD0 / 1 / 2 triangles | Readback
---|---|---|---
HOM-01 · tile stove | 1.40 × 1.60 × 0.80 m | 2914 / 478 / 148 | [GLB bounds and SHA](review/HOM-01-readback.json)
KIT-03 · covered stew pot | 0.40 × 0.26 × 0.36 m | 2960 / 872 / 236 | [GLB bounds and SHA](review/KIT-03-readback.json)

Both use MAT-31. Artist assignment #49 by Alise under #9, base `e7e2098b4c35fec88a01bbbb3818b49659bfbf70`, Atlas 1.2. HOM-01 has L-04 Picker Kitchen as its recorded consumer. KIT-03 has no allocated consumer. L-03 Cider Press is the ordered isolated study, not a change to the catalogue. The L-04 plan is checked separately. No installed rooms or playable engine features are counted here.

### HOM-01

![Stove / model, wire, front, side, rear](review/HOM-01.jpg)

A tiled arch, inset glazed fan, floret faces and hand-laid brick bed frame the removable bridge hob. Daylight and front fill expose the hearth in the assembly views. Mortar joints and brick depth vary across LODs. A front lip and the raised iron seat keep the bottom of the stew pot above the surface of the bridge. Local origin at rear floor, front glTF +Z. The `COL_Box` empty suggests a single 1.40 × 1.60 × 0.80 m movement blocker centred at (0, .80, .40); interaction queries must **ignore that box** to enter the opening. `SOCKET_Stew` is (0, .56, .494); `SOCKET_Work` is (0, 0, 1.262).

### KIT-03

![Pot / model, wire, front, side, rear](review/KIT-03.jpg)

A closed section under the bare foot continues through the hollow bowl to its lip. The independent `Lid` retains a child `SOCKET_Lid` as it rises. Paired real loops, not painted handle marks, flank the two grip sockets. Leave loose props free of solid world collision. At distance the underside and flange simplify. Interaction should use LOD0, especially for the narrow lid seat: the minimum sampled support width is 9.916 mm there and only 1.2 mm in the distance model.

## How it moves

![Two actual removal tests](review/Operation.webp)

[Hob bearing](review/Bearing.jpg) · [open cavity](review/Lift.jpg) · [1.75 m mannequin](review/Scale.jpg) · [motion sampling](review/clip.json)

1. **Lid only.** Lift 42 mm and slide 540 mm forward. The pot stays put. 130 poses per LOD with no body or stove hits. The lid's resting rim touches its seat at all 144 sampled directions per LOD. [Rim evidence](review/bearing.json)
2. **Whole vessel.** Lift 32 mm, withdraw 540 mm, then lift the lid 210 mm. Overhead clearance after the first lift: 45 mm. Across all three LODs, 642 stove exclusion poses and 255 separate body-to-lid lift poses clear. Foot readback finds full sampled support; 24 parallel probe rays at each tested eye radius show 9–12 mm radial clearance through the loop centres. This is an exploded mechanical check, not an unsupported one-handed game interaction. Support the withdrawn vessel before opening it. [Measured evidence](review/service.json)
3. **Approach and retreat.** L-03: 2,274 samples per LOD. L-04: 2,124. Both keep at least 162 mm spare beyond a 300 mm walking radius, with the door leaves held open. The 20 mm rear wall gap is intentional. The L-03 route reserves the press and the complete SK-21 proxy furniture footprint. A crouching body steps back with the pot, leaving 288 mm between its cylinder and the nearest part of the pot. Per plan and LOD, 218 shoulder-to-handle rays and 109 lower shoulder-to-knob rays cleared the stove. Maximum measured handle reach: 603 mm rounded up. No hand geometry, IK, moving doors, steam, safety or gameplay claim. [Layout](review/Routes.svg) · [numerical results](review/room.json)

![Review camera, ordered L-03 above / L-04 below](review/Walk.jpg)

**Scrub the private Blender proofs.** Open `out/Proof-L-03.blend` (828 frames) or `out/Proof-L-04.blend` (784). Frames 1–65: lid-first check. 66–135: whole-pot fixture. 136 to end: continuous eye-level entry, crouch, withdraw, return and exit. Both were reopened, sampled on every frame and checked for lid marker tracking. The compact loop samples the use passes from the L-04 file. [Reopen and playback record](review/proof.json)

## CORE receiver

- Six individually editable Blender sources plus two QA proofs reopened with packed images. Six self-contained standard GLBs in `out/` and six alternatives in `out/atlas/`; **pick one family**. No count for extra exports.
- Fixed two initial budget overruns (3,232 → 2,960 near, 252 → 236 far for the pot). Removed coincident brick and rear faces. Final [same-facing coplanar screen](review/surface.json) found no hits in its measured bins. This does not disallow intentional joinery, applied tile faces, or overlapping construction volumes.
- [Shared texture atlas](review/Materials.jpg) at 2048 × 1024. UV0 targets 256 px/m on tiling surfaces with explicit motif UVs. Base-colour sRGB, ORM linear (R white, G roughness, B metallic). Repack metallic from B and smoothness from 1−G for URP. Atlas reduced 77 primitives to 25 across the **six** alternatives, not measured draw calls. Geometry error was zero to recorded precision; max remap drift <0.0001 texel. [UV drift](review/atlas.json) · [clean comparisons](review/atlas-import.json) · [tangent and UV checks](review/vectors.json)
- CORE owns actual mounting, collision and interaction layers, shared material binding, mip and LOD transitions, optional lightmap UVs, lighting, hand pose, native tests and acceptance. No live installation, shared-system edit or public release.

### Private rebuild

Use a fresh directory, Python 3 with NumPy and Pillow, Blender 4.3.2, ImageMagick. Archive receipt is independent of its immutable ZIP.

```bash
set -e
mkdir -p out review tmp
python3 maps.py
B(){ blender -b --factory-startup -t 2 --python-exit-code 1 -P "$1.py" -- "${@:2}"; }
B stove; B pot; B validate HOM-01 KIT-03
B service; B bearing; B surface; B room; python3 route.py
python3 atlas.py; B atlascheck; python3 vectors.py
B gallery HOM-01 KIT-03; B details; B proof render
B motion; python3 motion.py encode
bash boards.sh HOM-01 KIT-03
python3 pack.py
```
