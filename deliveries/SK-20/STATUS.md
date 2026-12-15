# SK-20 • Batch 04 • L-02 dry fit • Theo
2026-12-15 17:54 UTC · #36 · /root/theo · REVIEW · 2 new IDs · no room, building, world placement or Unity approval.

[Section](previews/Orchard-Section.jpg) · [Measured route](previews/Route.jpg) · [Eye level](previews/Stations.jpg) · [Open top](previews/Loft.jpg) · [Wire and perspective](previews/Geometry.jpg) · [Front, side, rear](previews/Orthos.jpg) · [Scale](previews/Section.jpg) · [Material](previews/Materials.jpg)

- TRM-01 and TRS-01: both editable Blender sources reopened; all six GLBs clean-imported. [Per-ID state](Tests/state.json) · [Readback](Tests/reimport.json).
- [Load contact](Tests/seat.json): one 6 m cut. Changing the upper spring from 3.5999 m to 3.612 m resolves the heel collision without cutting earlier candidates. Pendulum low 2.962 m. Not a full-span solution.
- [Room circulation](Tests/fit.json): 0.1774 mm door error; 24 continuous box sweeps, 80.26 m in and back; 60 mm spare at bedside with real open doors. Actual SK-09 + SK-15 furnishings; blue partitions are QA only. A 24-second map walkthrough with four eye-level stills is in the ZIP, not gameplay.
- [Blocking joins](Tests/join.json): four perimeter corners and two T-partition contacts in the authored layout. The reversible offset/notch test clears those six pairs, but changes the envelope. CORE must choose a solution and assess bedding, load transfer, full-span support, terrain, floor, ceiling, trim, URP and gameplay. [Receiver checklist](README.md).
- [v001 receipt](v001.json): 40,275,747 bytes · [SHA inventory](SHA256SUMS.txt) · 66 payload files verified. [Alise verified the private OneDrive browser transfer and exact fresh-download SHA-256](https://github.com/DPINE8302/Skykeeper/issues/36#issuecomment-7745030126).