# Lower mirror / Sunspire · SK-06 · v001

**Original cloud review candidate. S2 calibration fixture, not Unity approval.** Sol, Batch 01. Three commissioned models only. Read qa/views.png, qa/family.png, qa/rays.png, then inspect source/Sunspire-Review.blend. The qualification tests reopen the GLBs, not the illustration.

| ID | Visible model | XYZ metres, all levels | Triangles 0 / 1 / 2 | Function |
|---|---|---|---|---|
| OPT-01 | Concave mirror | 5 × 5 × 1 | 12,080 / 4,032 / 1,096 | Segmented brass back, radial splines, central aim, polished bowl |
| OPT-02 | Tilting fork | 3 × 4 × 1.5 | 12,492 / 4,828 / 1,536 | Bronze trunnion, bearing seat, handwheel, independent elevation, yaw |
| OPT-04 | Prism mount | 2 × 2 × 2 | 8,416 / 2,496 / 1,184 | Separate cut crystal, rotating mount, removable lens for cold storage |

No file format, render, scenery, collision volume or lower level counts as an additional model. Per-asset editable Blender sources are the authoring files. The review scene includes illustrative mountain flats, terrace, spindle plinth, lighting and beam paths for a local demonstration; do not import it as site geometry. The assembly study uses a 1.72 m eye height. Early studio renders document production; final geometry is authoritative in glb/, qa/views.png and the source files. One material/pose pass removed coincident fasteners from the fork without changing its silhouette; compared to the WIP this removes 192 triangles. No paid or downloaded model, external texture, agent-generated concept image, or third-party geometry is used. All textures and geometry are procedurally authored here from scratch.

## Install in a test scene

1. Import each visible GLB independently, not all overlapping LODs. Use the tested project glTF importer with metre scale, +Y up, +Z looking from the bowl centre toward the receiving side. The glTF coordinates in this note are right-handed. A +Z forward Unity conversion can mirror X for handedness (x,y,z → −x,y,z) and reverse winding/tangent handedness. Do not mirror a second time if the importer already handles this. Honor named sockets over retyping raw coordinates. Keep rotation and scale neutral on roots. qa/axis.json is an asymmetric (+1X, +2Y, +3Z) Blender → glTF → Blender marker test only; the marker was never part of the production models.
2. Place OPT-02 at floor zero. Rotate Yaw_Y about global local up. Its child Tilt_X is at (0, 3.42, 0). Elevation θ means rotation −θ about local X in glTF; the proposed playable tilt is +5°…+42°. For a demonstration of the hand motion, turn Handwheel_X at the same sign and a ratio of 0.458 / 0.246 to Tilt_X, in local axes. The belt is a static visual loop; no belt simulation.
3. OPT-01 hangs behind neither rim nor side bearings: it couples by its rear hub. Parent OPT-01 under Tilt_X at (0, 0, 0.99). Socket_Dish at +0.53 meets Socket_Coupler at −0.46 exactly. Aim_OpticalCentre is the surface vertex; Face_Normal marks the +Z axis. Aim_Fork coincides with the optical centre. For LOD switches copy the same rig pose; keep a single active collision set. Socket_Use on the control side is at (1.50, 1.27, 0) under Yaw_Y. Fit hand reach and the approach camera in CORE's actual player rig.
4. Set +26° elevation and zero yaw for the illustrative station. The incident centre line arrives from +42° elevation, and the outgoing line rises +10°. The nominal receiver is 7 m from the optical centre. Place OPT-04 at (0, 3.669525, 7.783460); Aim_Prism is 1.40 m above its base. The independent Receiver_Y indexing study covers ±30°. Socket_Interaction is (0, 0.863, −0.83) under that frame. Remove Socket_Crystal and COL_Lens for S-09's empty cold mount. The local screen-space ray illustration does not control any puzzle and is not included in the GLBs.
5. Load collision/ separately, disable renderers, and attach all named parts to matching pivots. COL_Foot and COL_Base are static. COL_Keel, COL_Arm_L/R, COL_Drive move only with yaw. COL_Trunnion and COL_Neck follow Tilt_X. COL_Plate and COL_Rear follow Dish; use the same 0.99 m offset. COL_Guard and COL_Lens follow Receiver_Y. USE_Control and USE_Mount are triggers only. Use the imported custom extras or names and qa/proxies.json. A convex compound is a movement envelope, not a beam target. Exclude these hulls from the puzzle ray query and self-collision. Do not count meshes in collision/ as art. The guard temporarily reserves a centre volume even with no crystal. No engine component or layer settings have been baked.
6. Reuse the project material IDs. MAT-04 has weathered, contact-polished and mirror variants; MAT-08 bronze has lower metallic response in oxidised pockets. MAT-03/Ashlar split-sun detailing ties the mechanisms to the civic landmark. MAT-27 is opaque, faceted, painterly colour for predictable URP readback, not physical transparent refraction. Base colour tiles are sRGB; packed ORM is linear G=roughness, B=metallic, R=1. For URP Lit map metallic to R, smoothness 1−G to A; share imported tiles after hash comparison. UV0 repeats at nominal 512 texels/m; see triangle-area-weighted densities in qa/audit.json. UV islands and maps are separated by moving part. No unique lightmap UV or baked GI; review lightmap generation locally. Focus glints, puzzle feedback and reflected scene probes are engine tasks.

## Tests and limitations

- Independent Blender 4.3.2, clean process and binary inspection under Linux. Nine glTF 2.0 binary model files plus three proxy GLBs. qa/reimport.json reports bounds, pivots, image dependencies, degeneracy and normals; qa/audit.json adds tangent length, winding, boundary and coincident edges after 1 μm positional welding within each mesh, and SHA-256 values. Discrete manufactured parts interlock intentionally; no assertion that a whole kit is one watertight solid.
- qa/sweep.json: at every integer +5°…+42° for all three LODs, no triangle intersections for dish vs static arch / footing / tuning wheel, spindle vs arch, or tuning wheel vs arch. The minimum sampled floor clearance over all visible LODs is 1.050 m. The separately labelled frame distance is a sparse vertex sample, not a guaranteed clearance bound. qa/proxies.json: two moving dish envelopes against the five fixed/yawed frame envelopes through 38 elevations. Not continuous or dynamic physics.
- qa/path.json: sampled the frame against the footing and the receiver guard/crystal against the cup and one another, every degree −30°…+30° at all three LODs. At +26° the incoming centre ray hits the actual mirror at 4.8 m. The outgoing test begins 2 mm outside the surface and first hits the lens at 6.52511 m from that offset. No intervening mount, fork or rim hit was reported. This is a line-of-sight fixture, not a full aperture simulation or a site test.
- Fit decisions needed: S-05's 3.6 m eaves are below the assembled device. Check a clear service bay position for the separate 4 m fork; use open sky for the working assembly. Do not shrink it. Approve or revise the travel range, the site pedestal, player approach, puzzle socket orientation and S2→S4 world path after terrain/roof tests. Native Unity import, materials, collision layers, full traversal, occlusion, LOD switch distances and Mac performance are outstanding.

## Reproduction

Source scripts are provided for review; inspect before executing. Python 3.12 with NumPy, Pillow, scipy, matplotlib; Blender 4.3.2 with glTF IO and Cycles CPU. g++ is used only for the optional small diagnostic plate. In a fresh copy create maps/, qa/, glb/, render/ and collision/ alongside source/. Run in order:

    python3 source/maps.py
    blender -b --factory-startup --python-exit-code 1 -P source/make.py -- all
    blender -b --factory-startup --python-exit-code 1 -P source/reopen.py
    blender -b --factory-startup --python-exit-code 1 -P source/orientation.py
    blender -b --factory-startup --python-exit-code 1 -P source/probe.py
    blender -b --factory-startup --python-exit-code 1 -P source/lightpath.py
    blender -b --factory-startup --python-exit-code 1 -P source/proxies.py
    blender -b --factory-startup --python-exit-code 1 -P source/proxy_check.py
    python3 source/audit.py
    python3 source/diagram.py
    python3 source/plate.py
    python3 source/family.py
    blender -b --factory-startup --python-exit-code 1 -P source/render.py -- walk 1440 84
    blender -b --factory-startup --python-exit-code 1 -P source/source_check.py

Use 01-front, 02-side, 04-beauty, 01-pair, 02-wire etc. in place of walk for selective renders, followed by pixel width, sample count and optional LOD index. The generated meshes are reproducible; Blender file metadata, internal numbering and render noise can vary across runs. Use original archive SHA for actual transfer checks, never a regenerated archive as evidence.
