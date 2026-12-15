# SK-25 • Two independent hinges • Finn / Batch 05
#48 • RF-02 and standalone S5 / S-11 • /root/finn • main e7e2098b4c35fec88a01bbbb3818b49659bfbf70 • claim 298d80ea6be3c7d5b9240ff576a60ef533e76220

**Review candidates, not approval.** Existing boat, lamp and waterline root stay unchanged. The portable sample has its own harness; it is not another piece of boat geometry.

| ID | Design size (m) | LOD0 / 1 / 2 | Evidence |
|---|---|---|---|
| SHP-08 oak rudder | .20 × 2 × 1 | 8,976 / 4,276 / 1,052 | [Study](previews/RudderPerspective.webp) / [Front](previews/RudderFront.webp) / [Side](previews/RudderSide.webp) / [Rear](previews/RudderRear.webp) / [Wire](previews/RudderWire.webp) / [Materials](previews/RudderMaterials.webp) / [Strakes](previews/RudderDetail.webp) |
| GLD-10 folded glider pack | .40 × .85 × .30 | 10,768 / 6,208 / 1,432 | [Study](previews/PackPerspective.webp) / [Front](previews/PackFront.webp) / [Side](previews/PackSide.webp) / [Materials](previews/PackMaterials.webp) |

[Actual stern](previews/Stern1.webp) • [Harness / 1.80 m](previews/Harness1.webp) • [Swept outlines](previews/Sweep.webp) • [Contact tests](qa/fit.json)

- The first brace clipped rotating hardware. Recessed and thinned it, then replayed 61 poses per visible tier. No moving contacts against hull, lamp or fixed support. Twelve paired upper-shoe rays meet the original transom at each visual tier. The rudder sweeps ±37°, with an aft limit near −6.503 m. CORE to reserve room behind the original stern.
- Portable pack: 61 poses per visible tier, independent 1.80 m reference. Two 24° service hinges. No sampled wearer, left/right or backing contacts. Center gap 5 mm minimum. A 1.019 m sweep is wider than the folded travel guard; do not use it as a deployed collider.
- [Clean import](qa/reimport.json) · [Editable reopening](qa/editable.json) · [UV checks](qa/uv.json) · [Binary & key audit](qa/audit.json) · [Generator](source/build.py)

[Carrier](previews/Carrier.webp) • [Neutral seat audit](qa/seat.json) • [Limit A](previews/Stern16.webp) • [Limit B](previews/Stern46.webp) • [Afterdeck gauge](previews/Afterdeck.webp) • [Rear of saddle](previews/PackRear.webp) • [Setup](README.md)

The first close-up caught coplanar pad faces behind the pack. Offset their edges, added stitch runs and raised the D-tabs, then repeated clean imports, checks and rear view. On the rudder, the dry contact becomes clearance when tested 0.1 mm aft and overlap when moved 0.1 mm forward. No original vessel or lamp bytes changed.

[Kit on inspection board](previews/Sets.webp) · [Folded linen](previews/PackDetail.webp) · [Pack wire](previews/PackWire.webp) · [Partial](previews/Harness16.webp) · [Service](previews/Harness31.webp) · [Side / garment reference](previews/HarnessSide.webp)

[SK-25-v001 receipt](v001.json) • 10066636 B, ZIP CRC and all internal SHA-256 checks verified.

[Alise website verification](https://github.com/DPINE8302/Skykeeper/issues/48#issuecomment-7745032056): private OneDrive fresh download compared byte-for-byte. 10,066,636 bytes, SHA-256 9ac1474abd0975a029c44b3ecf5d0950affb97a98e74b80c45bc3effe81f52de. Archive unchanged; CORE review remains open.
