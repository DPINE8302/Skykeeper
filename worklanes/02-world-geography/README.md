# RF-03 · Watershed 3

CORE · Mac · [Unity setup](../../Unity/README.md) · [work/RF-03](https://github.com/DPINE8302/Skykeeper/tree/work/RF-03) · [draft review](https://github.com/DPINE8302/Skykeeper/pull/577)

แผ่นดินทั้งหกภูมิภาคยังเชื่อมกันอยู่ ลอง **9** จากที่ราบเกษตรไปทางภูเขา **5** ดูระดับเมืองหลวง **G** มองผ่านหุบเหว และ **4** มองจากด้านล่าง กด **Tab** เพื่อดูรูปทรงและแนวอาคาร กด **P** ตามด้วย **W** เพื่อเดินตามแนวสำรวจที่ความสูงสายตา 1.65 เมตร

## What to judge

The eastern snowfield feeds a 1,008 m tarn. The main channel passes the Crown and turns west around the break. The mill tributary joins it before the lower agricultural valley and 144 m terminal basin. The two town lakes retain their separate levels of 364 m and 402 m. A small branch leaves the main channel at 461 m, falls from a 438 m lip and reaches a 154 m pool. Underground discharge is a design assumption. Both ends of the break taper into land. The fault operation lowered 0.273 km² by more than 10 m, or 1.104% of the land grid before channel and foundation work.

Along the Crown route the five sites are at 575, 589, 620, 654 and 628 m. K4 is the summit. K5 sits on the lower departure terrace. K1 to K5 totals 1,311.6 m along the proposed paths, about 14.6 minutes at 1.5 m/s. Review whether the switchbacks and view reveals earn that length. The [recipe](../../terrain) describes the elevation, drainage and material sources. Only the study uses this terrain. The public atlas retains the original Refresh 1.2 relief and all shared IDs.

## Tests and evidence

- Rebuilt the four 2049² rasters, [parcels](../../terrain/parcels.csv), trail geometry and [walking survey](../../terrain/walking.csv) from a separate input folder. The manifests and exported tables matched. At 2 m intervals all three channel centrelines remained wet. Minimum bed clearances were 2.70 m on the trunk, 3.72 m on the falls branch and 2.35 m on the mill stream. Uphill differences remain below a 10 cm numerical tolerance.
- The parcel audit samples rotated footprints on a half-metre grid and tests the door elevation. 90 plots met the ±0.16 m floor target and stayed dry. Four pier decks and two chamber inserts need separate geometry. Review retaining walls where grading is largest, especially R-01, B-19 and C-09.
- [Unity reproduction commands](../../Unity/README.md) cover Unity 6000.7.0f1, URP 17.7.0 and Metal. Checked source hashes, saved heights, cutouts, terrain collision, 39 sites, 96 anchors and 25 camera poses. Play Mode visits all 22 dry trails at eye height and records selected captures locally. No standalone app was created.
- [40 straight chords](RouteSurvey.csv) measure the original site connections. [22 terrain-following profiles](WalkSurvey.csv) measure the proposed walk lines against the Unity terrain collider at intervals up to 0.5 m. K3–K4 reaches the highest grade at 13.6°. Seven walking connections still need a bridge or deck. The direct R3–R4 stair chord reaches 85.2° and needs a designed stair route.

## Open work

Terrain-only raycasts do not test final character movement. The gorge rock layer is visual. Review contact, collision, overhangs and LOD before production. Tree silhouettes show scale. Plume strands use a 9.81 m/s² ballistic fall. Spray, foam, field boundaries, tree shadows and reflections are approximations. Check the headwater banks, repeated rock forms, waterfall lip and distant vegetation at gameplay speed. Check performance on target hardware. R5 needs a separate undercroft and R-B remains underground. Flight, vessels, bridges, stairs, cave, lift, building clearance and production dressing remain open. No asset approval or cross-lane integration is implied.
