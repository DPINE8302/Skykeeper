# SK-31 · S5 · Folding rails / Finn
Batch 06 · #65 · base e7e2098b4c35fec88a01bbbb3818b49659bfbf70 · claim 2cdb8959b49571f275c9593fe131e71dfa91ee88

**Two bench parts ready for CORE review. Direct GLD-10 pack mount fails.** Existing pin depth intersects the case. Holding the three rails 187 mm farther aft clears the sampled case and siblings, but increases travel depth by 112 mm. No bracket or case recut is included.

[![Two measured depth options](previews/Clearance.webp)](qa/fit.json)

| Part | Extended → nested | LOD triangles 0 / 1 / 2 | Visual evidence |
|---|---|---|---|
| GLD-01 · Keel | 2.000 → .799 m | 10,240 / 3,424 / 800 | [Perspective](previews/SparPerspective.webp) · [Front](previews/SparFront.webp) · [Rear](previews/SparRear.webp) · [Side](previews/SparSide.webp) · [Heel](previews/SparHeel.webp) · [Nested](previews/SparNested.webp) · [Wire](previews/SparWire.webp) · [Materials](previews/SparMaterials.webp) |
| GLD-02 · Wing rib | 1.500 → .621 m | 11,600 / 4,016 / 744 | [Perspective](previews/RibPerspective.webp) · [Front](previews/RibFront.webp) · [Rear](previews/RibRear.webp) · [Side](previews/RibSide.webp) · [Heel](previews/RibHeel.webp) · [Nested](previews/RibNested.webp) · [Wire](previews/RibWire.webp) · [Materials](previews/RibMaterials.webp) |

[Actual sections](previews/Sections.webp) · [Extended](previews/Pair1.webp) · [Mid-stroke](previews/Pair31.webp) · [Folded](previews/Pair61.webp) · [Case study](previews/Pack1.webp) · [Service angle](previews/Pack31.webp) · [Side clearance](previews/PackGap.webp) · [1.80 m reference](previews/Wearer.webp)

Close inspection caught the rib’s sliding brass strip extending beyond its own ferrule. Shortened and seated the strip, then reran the checks. All ten files reimported. Two independent stages per rail, 61 paired translation keys. No interstage triangle contacts in the keyed samples, and no unresolved triangle pairs in a separate swept-axis test of the axial channels. The pack fan check covers 61 poses, **not** a continuous controller test.

[Editable source check](qa/editable.json) · [GLB reimport](qa/reimport.json) · [UV density and islands](qa/uv.json) · [Binary audit](qa/audit.json) · [Section cuts](qa/sections.json) · [Axial travel](qa/travel.json) · [Pack and slide poses](qa/fit.json) · [Setup / CORE choices](README.md)

[SK-31-v001 receipt](v001.json) • 6,046,288 B, 62 member hashes and ZIP CRC verified. No gameplay, flight or Unity acceptance implied.

[Alise website verification](https://github.com/DPINE8302/Skykeeper/issues/65#issuecomment-7745411702): private OneDrive fresh download compared byte-for-byte. 6,046,288 bytes, SHA-256 29b23b25e67d2062706b8cab06b538687cd589ebb9edbac7794afac13d52ef4e. Archive unchanged; CORE review remains open.
