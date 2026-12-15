# The hull wash house
**SK-45 · Batch 08 · Pippa · [#88](https://github.com/DPINE8302/Skykeeper/issues/88) · private v001 candidate**

![Isolated wash-house fit, separate wet and dry areas](review/Entry.jpg)

The wash stand sits on the wet side. A coloured tide line crosses its basin and pale mineral deposits follow the grain of its splashback, a reference to the Bellwake lake clue. Boots stay on a slatted drain rack, with a brass drip pan below. The hanging sailor’s scarf slips over a round peg rather than clipping into a solid post.

**Scope.** L3 Orchard square is the domestic catalogue site. The actual L-16 Hull wash house plan belongs to L6 Western mooring. Only HOM-04 is assigned to that building. The rack and coat tree have no registered consumer: their use here is an isolated entrance test, not placement. Reference set: Atlas 1.2 (e7e2098b4c), Family-06 domestic source plate, Sheet-10, L-16 floor plan and material recipes.

## Three original catalogue candidates

Item | Width × height × depth | LOD0 / 1 / 2 triangles | Tests
---|---|---|---
[HOM-04 wash stand](renders/HOM-04.webp) · oak | 1.20 × 1.00 × 0.60 m | 2972 / 704 / 232 | [bounds and primitives](review/HOM-04-readback.json)
[HOM-05 boot rack](renders/HOM-05.webp) · pine | 0.90 × 0.60 × 0.45 m | 2948 / 692 / 208 | [bounds and primitives](review/HOM-05-readback.json)
[HOM-06 coat tree](renders/HOM-06.webp) · oak | 0.65 × 1.75 × 0.65 m | 2544 / 786 / 224 | [bounds and primitives](review/HOM-06-readback.json)

### Wash stand
![Wash stand perspective, wire, front, side and rear](review/HOM-04-detail.jpg)

A hollow glazed bowl with a bare clay foot sits at 764 mm, near a dry, slatted soap caddy. A 200 mm diameter probe circumference entered to 820 mm above the floor at 32 directions per LOD. The bails attach outside the inner wall. Grip **CarryBasin** at its two markers, lift 155 mm, then carry it forward 365 mm. For **WashBar** lift 80 mm, pull forward 257 mm. [Basin and mineral detail](review/Basin.jpg).

### Boot rack
![Boot rack perspective, wire, front, side and rear](review/HOM-05-detail.jpg)

Wet darkened end blocks, toe burnishing, open ankle shafts and separate pull tabs. Early extraction caught the tabs against the upper shelf. Raising that shelf and its rail 30 mm cleared both independently moving boots. Raise either **Move_StormBoot_L** or **Move_StormBoot_R** 8 mm, draw it 470 mm forward, then lift to 542 mm above its original position. [One boot out](review/Boot.jpg).

### Coat tree
![Coat tree perspective, wire, front, side and rear](review/HOM-06-detail.jpg)

Warm buffed peg ends, polished contact loop and a pair of unequal pleated tails distinguish a used coat tree from the storage rack. **ReleaseLoop** lifts 31 mm to centre on the peg, moves forward 215 mm past the rounded brass end, then drops to 260 mm below its initial level. The collar and tails move together. [Hook & braid](review/Hook.jpg) · [Scarf UV1.x](review/hem.json): a clamped quadratic hem-flex weight verified in all six scarf exports. No live cloth system.

## Motion and approach

![Five handling tests from the actual reloaded proof](review/Operation.webp)

[Mechanical checks](review/service.json). 687 sampled poses per LOD, 2,061 overall, at intervals no larger than 5 mm. The moving component cleared the other fixtures in its own imported model. Seated contact on the shelf and counter was checked separately; the scarf has running clearance. 2,373 straight grip probes from standing or crouching proxy shoulders, longest 641 mm. No hits on the fixed fixtures. Not a hand rig, footstep simulation or live interaction system. Per-operation paths are reversible.

[Measured floor plan](review/Routes.svg) · [route, swing and sight results](review/room.json) · [1.75 m person for scale](review/Scale.jpg)

The held-open entry leads into Rinse trough and onward through Records and Service. At a 300 mm proxy radius the walker retained at least **350 mm extra** along 82.2 m, 4,124 sampled positions per LOD. The back clearance is 40 mm to the inner face of the partition. Full operation envelopes have at least 525 mm of mutual separation. The wet zone starts 2.6 m past the entry reserve and leaves 1.27 m to the boot rack. The threshold stays dry by layout, not a water simulation. All three closed models were the first mesh hit in their respective rays from three horizontal entry positions and three eye heights per LOD, 81 tests total. Walls and leaf occlusion checked by sampled footprint.

![Four actual camera positions, including the open threshold](review/Walk.jpg)

Open **out/Proof-Entry.blend** at 24 fps. Frames 1–240 contain five operations, the last 1,293 frames are a continuous eye-height camera pass. On reopen, each camera step was compared with the planned route and all five operations reached their full travel. [Reopen report](review/proof.json) · [sampled WebP readback](review/clip.json).

## CORE handoff

- Metres. Local Y up, +Z front in glTF, back centre at ground. Footprints are one **COL_Box** guide per closed prop, not built colliders. Gate the separate moving parts using the envelope data. Keep LOD0 for handling; the distant meshes simplify grips, boot shafts, peg tips and scarf.
- Nine packed editable masters, review blend, nine ordinary GLBs and nine optional shared-atlas alternatives. Use one set. [Atlas](review/Materials.jpg) packs a 2048² base-colour and ORM pair with 10-pixel borders; ordinary wood UV density 256 px/m. Deduplicate at import. [Primitive counts](review/atlas.json) at LOD0: 23 → 5, 18 → 3, 15 → 3. [Atlas geometry check](review/atlas-import.json), [tangent and UVs](review/vectors.json), [flat overlap screen](review/surface.json).
- Studio portraits show the actual saved geometry. No extra count for wear states, contents, presentations or LODs. No room completion, runtime physics, final water, Unity or independent art approval. CORE owns installation, URP checks and sign-off.

### Fresh private rebuild

Use Blender 4.3.2, Python 3, NumPy, Pillow, Bash and ImageMagick in an empty private workspace. Do not run over a sealed revision.

```bash
set -e
mkdir -p out tmp review
b() { blender -b --factory-startup -t 2 --python-exit-code 1 -P "$1.py" -- "${@:2}"; }
python3 maps.py; b wash; b boot; b coat
b validate HOM-04 HOM-05 HOM-06; b service; b surface
python3 atlas.py; b atlascheck; python3 vectors.py; python3 hem.py
b room; python3 route.py; b gallery HOM-04 HOM-05 HOM-06
b details; b proof render; b motion; python3 motion.py encode
bash boards.sh HOM-04 HOM-05 HOM-06
b portrait
python3 pack.py
```

