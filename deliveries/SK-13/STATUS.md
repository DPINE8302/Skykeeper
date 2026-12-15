# SK-13 • Finn • Batch 03 • two fitting candidates for B5/RF-02
#28 • /root/finn • claim bb67d207 • source 2f31fcb594b84e46dde4944a71524c92b0061c56 • **CORE review, not Unity approval.**

| ID | State | Size X × Y × Z m | Triangles LOD0 / 1 / 2 | Moving part |
|---|---|---|---|---|
| SHP-09 | Authored, imported + sampled against unchanged cutter | .90 × .90 × .25 | 11,956 / 5,004 / 1,400 | Bearing ±70° about +Z |
| SHP-12 | Authored, imported + sampled against unchanged cutter | .30 × .50 × .30 | 10,332 / 5,012 / 1,924 | Bail 0–55° about +X |

[Helm](previews/HelmPerspective.webp) • [Stern lamp](previews/LampPerspective.webp) • [Rig sweep + route](qa/fit.json) • [Clean imports](qa/reimport.json) • [Binary + key verification](qa/audit.json)

Corrections: initial axle mapped to up instead of forward; corrected after raw quaternion review. Initial lamp bearing overlapped the bail collar; made room at the end stops and set a narrow spindle shoulder. Every sampled pose now passed the contact checks. No cutter, scene or world changes.

Existing 841-point perimeter/cabin route, 0.60 × 1.80 m proxy, 39 mm minimum visual clearance / 40 mm collision. Standing test: nearest grip at most .710 m away from an assumed shoulder point, not proof of an IK reach. Lamp trial only at (+.160,+1.433,−5.359), 15/15 sampled rear rays reached the lamp before the vessel. No active game light. Final socket, camera, moving controller, IK, materials, LOD switching and engine acceptance remain with CORE.

| Candidate | Elevations | Materials & mesh | In place |
|---|---|---|---|
| SHP-09 | [Front](previews/HelmFront.webp) / [Side](previews/HelmSide.webp) / [Rear](previews/HelmRear.webp) | [Swatches](previews/HelmMaterials.webp) / [Wire](previews/HelmWire.webp) | [Helm](previews/HelmFit1.webp) |
| SHP-12 | [Front](previews/LampFront.webp) / [Side](previews/LampSide.webp) / [Rear](previews/LampRear.webp) | [Swatches](previews/LampMaterials.webp) / [Wire](previews/LampWire.webp) | [Stern](previews/Lantern1.webp) |

[Usage and open decisions](README.md) • [Editable generator](source/build.py) • [Reproduction and verification](source/fit.py)

[Wheel to port](previews/HelmFit16.webp) • [Wheel opposite](previews/HelmFit46.webp) • [Hand reference](previews/HelmScale.webp) • [Bail lowered](previews/Lantern31.webp) • [Lamp scale](previews/LampScale.webp)

[Actual UV audit](qa/uv.json): no positive-area secondary chart overlap within any tested mesh; material-specific median sampling density 512–515 px/m across the textured children.

[SK-13-v001 manifest](v001.json) • 10035494 B, ZIP CRC and all internal SHA-256 checks verified.

[Alise website verification](https://github.com/DPINE8302/Skykeeper/issues/28#issuecomment-7744397093): private OneDrive fresh download compared byte-for-byte. 10,035,494 bytes, SHA-256 415d97096b0ba4c85be9a314d4eef68877f3dd1d17e80c3d4e0f9419b0777649. Archive unchanged; CORE review remains open.
