# SK-14 • Batch 03 • Orchard cottage roof interface
Theo /root/theo · 2026-12-15 17:24 UTC · issue #27 · work/SK-14 from main 2f31fcb594b84e46dde4944a71524c92b0061c56

SK-08 v001 prerequisite: #33, local ZIP SHA-256 3581e95084d7265b46542a5776ad884f258511cc37fa9d746c3a1344dcb14f7e and QA handed off; SK-02 v001 verified #20. Private browser receipt is Alise’s lane. Atlas 1.2, L-02 row, Family-02, Sheet-08 reviewed. Roof consumer = L-02 Orchard cottage, 3.6 m wall datum. Isolated architectural interface pilot; no scaling, building count, invented supports, world edits or Unity approvals.

|ID|Work|Envelope X × Y × Z (m)|Material|
|---|---|---|---|
|ROF-01|Pitched tile field|3 × 1.50 × 3|MAT-06|
|ROF-02|Ridge cap|3 × .25 × .40|MAT-06|
|ROF-06|Gable infill|3 × 1.5 × .30|MAT-32|
|ROF-07|Verge tiles|3 × .25 × .25|MAT-06|

Controlled 3 m ridge × two opposing 3 m runs; nominal eave on top of the proven 3.6 m wall, half gables at one section end. Preserve glTF Y up, X ridge, Z up the first pitch. Prove closure, human clearance and load-contact surfaces, not structural adequacy. Identify candidate TRS-01 / 02 / 03 / 04 interfaces for CORE without fabricating them. A 6 m section is not authority to alter the 18 × 15 m L-02 plan or its roof design.

17:31 UTC · Four original parts authored, five packed .blend files reopened including the isolated assembly. Twelve separate GLBs passed individual Blender reimports at intended bounds. Triangles L0 / L1 / L2: ROF-01 9,664 / 3,232 / 476; ROF-02 7,068 / 2,140 / 764; ROF-06 2,500 / 964 / 348; ROF-07 6,824 / 2,200 / 624. Fixed quantized vertex tint wrapping and compensated bevel loss on caps. [Geometry](previews/Geometry.jpg) · [Orthos](previews/Orthos.jpg) · [Individual tests](Tests/reimport.json). Next: bearing/closure, player-scale section and private archive.

17:37 UTC · **v001 isolated candidate for CORE**. [Section](previews/Orchard-Section.jpg) · [Cut and measurement](previews/Section.jpg) · [Materials](previews/Materials.jpg) · [Fit notes](README.md) · [Receipt](v001.json).
- ROF-01 9,664 / 3,232 / 476. ROF-02 6,856 / 1,928 / 764. ROF-06 2,580 / 1,044 / 348. ROF-07 6,668 / 2,044 / 624. Crown refinement removed obscured end details and formed one plumb key from two half gables; these counts supersede the first checkpoint.
- Every level: 99,000 overhead grid rays plus joint and bearing checks, 2,400 ridge and 1,560 verge pairs, 1,446 player positions and 1,320 clear headroom + floor pairs. No holes sampled, 1.7699 m minimum above a 1.83 m figure. Sampling only, not an engineering or rain simulation. [Coverage](Tests/closure.json) · [Contacts](Tests/seat.json).
- Roof only: 3 m wide, two 3 m runs, proposed 24.23° pitch, crest 5.1649 m above floor. This cannot be applied blindly to an 18 × 15 m residence. No TRS supports or plinth supplied in this archive. Native validation and approval: CORE. Local archive 74 checks + inventory. [Alise verified the private OneDrive browser transfer and exact fresh-download SHA-256](https://github.com/DPINE8302/Skykeeper/issues/27#issuecomment-7744396622).
