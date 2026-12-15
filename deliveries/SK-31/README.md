# Folding rails · SK-31 / S5

Finn · private review for #65 • base e7e2098b4c35fec88a01bbbb3818b49659bfbf70 • Family-13, Sheet-09, blueprint GLD-01 and GLD-02. Two original bench parts, **not an installed pack, released rig or working glider**. GLD-10 remains exactly as delivered under SK-25. No GLD-06 hardware included.

## Open and inspect

- `source/SK-31.blend` was reopened in Blender 4.3.2. Four original maps packed. The two visible authoring roots are staged ±104 mm apart for inspection, not kit offsets. The LOD variants and guards are hidden. Scrub frames 1–61.
- All exported roots are at zero. GLBs use metres, right-handed, +Y up, rail extends along +Z; in Blender the same point is (X, −Z, Y). Preserve the sockets on import. In Unity, verify the importer's handedness conversion before assigning signed axes.
- Per ID use `_Motion.glb` for the animated LOD0 **or** the static `_LOD0.glb`, not both. LOD1/2 need the same key transforms, not a new motion clock. `_Collision.glb` has three named guard meshes on a matching axial hierarchy; bind all three to one controller as a compound, not self-colliding bodies. They overlap during compression by design. No Unity colliders or prefab are assigned.
- Root `<ID>_Origin`; siblings `<ID>_Reach` and `<ID>_Tongue`, not a serial chain. Bind at frame 1. `SKT_<ID>_Heel` is fixed at local +30 mm, `SKT_<ID>_Mid` follows Reach, `SKT_<ID>_Tip` follows Tongue. Align the *heel*, not the origin, to a parent hinge. Use two positive-scale rib instances. Native reference to the pack is a placement study only.

| Part | Extended dimensions (m) | Nested length | Reach / Tongue start Z | Triangles 0 / 1 / 2 | LOD0 primitives |
|---|---|---|---|---|---|
| GLD-01 · keel | .080 × .080 × 2.000 | .799 m | .626 / 1.258 m | 10,240 / 3,424 / 800 | 15 |
| GLD-02 · rib | .080 × .100 × 1.500 | .621 m | .469 / .936 m | 11,600 / 4,016 / 744 | 17 |

Each nested pair ends at Z = .030 and .057 m respectively, without scaling. Both exported clips are named Scene: namespace by part in the importer. Each has 61 linear keys from 1/30 to 61/30 s; each sample uses a smoothstep progression over the shared 2 s span. Do not drive Reach and Tongue independently beyond those relative limits. Pack fan animation is separate.

## Evidence and limits

- The keel's rounded-square pine body has a leather stop, lapis scale and brass registration marks. The oval rib has cotton bands, narrower sleeve and blue guide collar. A close inspection caught an overlong rib inlay projecting beyond the shorter reach. Its end was brought behind the ferrule; regenerated, reimported and tested again. Decorative overlays intentionally seat into their own parent component. Not CAD solids for machining.
- UV0 uses repeatable pigmented grain, brass and wraps. MAT-07 pine median density 512–513 px/m on the mapped LOD0 pieces. Solid-color accents use glTF factors. UV1 is the unique, non-overlapping **per mesh** chart for a later bake; no shared lightmap placement, engine bake or finished URP shader is claimed. Keep the grain texture in sRGB. Translate smoothness as 1 − roughness. See `qa/uv.json` and the material plates.
- `qa/editable.json`: source-shell opening, orientation, nonmanifold edges and packed maps. `qa/reimport.json`: ten clean imports including endpoints, sockets, UVs, normals, tangents, primitives and dependencies. `qa/audit.json`: independent glTF buffer, key, material, dimension and budget checks. Each visual tier is below 24k / 10k / 3k. The number of primitives is not a frame-rate result.
- `qa/sections.json` and Sections: true triangle / plane intersections at Z +303.7 mm with the reimported frame 61 offsets. The dimensions shown are the primary pine profiles inside the collars, not the full ferrule bounds. Front / Rear are opposed broad views (−X / +X); Side looks toward +Z at the heel.
- `qa/fit.json`: 61 keyed poses per part, visual tier and guard. No sampled interstage triangle intersections. The reported vertex distances sample every third vertex at five poses; do not treat them as minimum tolerances. `qa/travel.json` additionally tests all three moving mesh pairs at each visual tier. For synchronized linear axial channels the relative displacement stays within the extrema of their keyed differences. Each triangle pair separates on a swept AABB or a projected axis across this entire interval. This is a geometric test of the bare translating rails, **not** a continuous pack, controller, force or dynamics test.

## Blocked connection: do not mount on GLD-10 yet

The GLD-10 Motion dependency is referenced by hash in `qa/fit.json`, not redistributed. The trial uses one folded keel and two folded ribs, aligned vertically by a −90° rotation around glTF X. For the ribs, use the original Fan_L / Fan_R transforms; the keel is central and fixed. The pack root is the harness contact, +Z toward the wearer.

- **Fails at the current depth.** Heel centers at (0 or ±.098, −.366, −.175) m give 4,546 / 4,420 / 4,431 intersecting triangle pairs at LOD0 against the case in the closed pose. These are pairs, not defects counted as distinct pieces.
- **Clearance study only.** Copying the hinge axes 187 mm rearward to Z −.362 m clears the pack. The folded assembly moves from .400 × .850 × .300 to .400 × .850 × .412 m. This costs 112 mm of extra travel depth. The same nested rails follow the actual pack's fan sweep through 61 samples per rail tier. Conservative plane gaps are 12.0 mm behind the case and 11.8 mm between rails at the tightest sampled points. The service envelope reaches 1.019 m wide. No bracket spans the gap. The 1.80 m mannequin gives scale only. No walking path is evaluated on a bench tool.
- **Decision for CORE:** preserve the original case and reserve an external carry envelope plus a separately designed saddle, or authorize a later internal recut. Until then these are loose parts, not a wearable assembly. Do not enlarge the closed collision envelope or alter the fan axes silently. Verify runtime sockets, clip binding, garment and environment clearance, LOD switching, draw budget and URP natively.

## Reproducibility in a scratch copy

Use Python 3 with NumPy, Blender 4.3.2 with glTF I/O, Inkscape and ImageMagick. Verify the unmodified ZIP against the separate v001 receipt and the inner `FILE_HASHES.json` before rebuilding. Do not overwrite a sealed revision. Set PACK to a private, extracted SK-25 **exports** folder.

```sh
python3 source/audit.py
b() { blender -b --factory-startup -t 1 --python-exit-code 1 -P "source/$1.py" -- "${@:2}"; }
b build
b review
b editable
b fit "$PACK"
python3 source/uv.py
python3 source/travel.py
python3 source/section.py
python3 source/palette.py GLD-01
python3 source/palette.py GLD-02
python3 source/clearance.py "$PACK"
for p in SparMaterials RibMaterials Sections Clearance; do inkscape --export-filename="previews/$p.png" "previews/$p.svg"; done
python3 source/audit.py > qa/audit.json
for view in keel rib pair; do PCT=100 SAMPLES=18 b studio "$view"; done
PCT=94 SAMPLES=16 b studio pack "$PACK" scale
```

These commands are for Bash. Archive assembly uses `source/package.py`; only the approved original motion hash can reuse the keel proofs. Changed art needs a new revision and fresh proofs. The receipt is generated with `source/manifest.py <archive> --batch 06`. Rendering and compression need not be byte-identical on a different system.

