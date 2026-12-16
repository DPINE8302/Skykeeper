# RF-03 · Watershed 8

CORE · Mac · [Unity setup](../../Unity/README.md) · [work/RF-03](https://github.com/DPINE8302/Skykeeper/tree/work/RF-03) · [draft review](https://github.com/DPINE8302/Skykeeper/pull/577)

แผ่นดินทั้งหกภูมิภาคยังเชื่อมกันอยู่ กด **M** ดูแผนที่จากด้านบน **H** ดูแหลมประภาคาร และ **9** จากที่ราบเกษตรไปทางภูเขา **5** ดูระดับเมืองหลวง **G** มองผ่านหุบเหว และ **4** มองจากด้านล่าง กด **Tab** เพื่อดูรูปทรงและแนวอาคาร กด **P** ตามด้วย **W** เพื่อเดินตามแนวสำรวจที่ความสูงสายตา 1.65 เมตร

เริ่มที่ **3** ดูโค้งน้ำ กด **R** สลับสี่ตำแหน่งริมแม่น้ำ กด **6** หรือ **7** ดูระดับถนน แล้วกด **F** เดินอิสระด้วย **WASD** คลิกขวาค้างเพื่อลองหันมอง กล่องอาคารใช้ขนาดและทิศทางจากแบบ กด **B** ดูกล่องขณะบิน

## Geography and review

CORE owns the local Mac terrain study on the existing RF-03 branch. It consumes Refresh 1.2 site, connection, camera and building IDs. The atlas and the public site remain unchanged. The four grids and [terrain recipe](../../terrain) feed Unity. Grade changes affect walks, doorways, bridge seats and the L5 pier interface. Recheck L-12 and L-13 before placing decks.

Start with **V** above the divide. **N** reaches the mountain trails, **T** the city approaches and **B** the building volumes. **J** cycles the river. Use **U** to expose the bed and **Y** for coordinates and water depth. [144 tiles](../../terrain/tiles.csv) cover the shared world. 121 contain solid cells across [22.71 km² of continuous land](../../terrain/coast.json). The nearest site, trail vertex and water grid margins are 243.6 m, 108.3 m and 164.7 m respectively.

The summit reaches 1,247.6 m. Compared with Watershed 6, the [share of dry points steeper than 45°](../../terrain/sections.csv) at least 320 m from water fell from 13.23% to 3.61%. Near the tarn divide that share fell from 56.22% to 26.93% and along the high river divide from 39.34% to 11.50%. The Fracture retains sheer walls. The Crown climbs from K1 at 575 m to K4 at 654 m and descends to K5 at 628 m. The four paths total 1,217.3 m and peak at 10.5°, down from 14.3°.

The eastern snowfield feeds a 1,008 m tarn. The main channel passes the Crown and turns west around the break. The mill tributary joins it before the lower agricultural valley and 144 m terminal basin. The two town lakes retain their separate levels of 364 m and 402 m. A small branch leaves the main channel at 461 m, falls from a 438 m lip and reaches a 154 m pool. Underground discharge is a design assumption. Both ends of the break taper into land. The fault operation lowered 0.273 km² by more than 10 m, or 1.196% of the land grid before channel and foundation work.

Along the Crown route the five sites are at 575, 589, 620, 654 and 628 m. K4 is the summit. K5 sits on the lower departure terrace. K1 to K5 totals 1,311.6 m along the proposed paths, about 14.6 minutes at 1.5 m/s. Review whether the switchbacks and view reveals earn that length. The [recipe](../../terrain) describes the elevation, drainage and material sources. Only the study uses this terrain. The public atlas retains the original Refresh 1.2 relief and all shared IDs.

## River checks

[952 cross sections](../../terrain/river_sections.csv) cover the main stem, mill tributary and falls branch. The following ranges are the 5th to 95th percentiles of local measurements. Depth is the deepest point on each cut.

| Reach | Width in m | Depth in m |
| --- | --- | --- |
| Ice | 16.93–45.99 | 1.35–6.14 |
| Valley | 35.75–60.68 | 2.14–6.25 |
| Orchard | 31.29–54.96 | 2.08–5.73 |
| Rapids | 37.90–51.41 | 1.77–4.77 |
| Lower reach | 44.60–75.51 | 3.29–7.43 |
| Mill | 24.03–38.40 | 1.36–4.93 |

The three centrelines stayed wet at 2 m guide intervals. No uphill steps were measured on those samples or along the second arm of the inlet. Minimum depths were 0.95 m on the main stem, 0.97 m on the mill stream, 1.34 m on the falls and 1.47 m on the secondary arm. The deepest point fell on the outside of 271 of 276 sampled bends with absolute curvature over 4 per km in the valley, orchard, lower and mill reaches. These samples include multiple cuts through each bend.

At X −2240 the orchard's north shore rises 3.17 m over 33.75 m from the last wet grid point. The [bank test](../../terrain/check_banks.py) counted 4,818 dry points within 25 m in the orchard window. The 95th percentile grade was 15.86° and the maximum was 21.49°. The separate rapids window reaches 34.04°. This is a terrain gradient across the grid. A path traversing the same slope can be much gentler.

## Reproduction and evidence

- Rebuilt all 13 outputs from the [offline inputs](../../terrain/README.md) in a separate folder. The grids, manifest and reports matched byte for byte.
- [Unity 6000.7.0f1 and Metal](../../Unity/README.md) checked saved heights, holes, collision, 63 poses, 39 sites and 96 building anchors. The largest discrepancy between the exported grid and collider at the centre and deepest samples was 0.024 m. Both shores were checked on each cut. Play Mode tested water blocking in the exposed bed view. Captures stay local. No standalone app was created.
- [25 walks](WalkSurvey.csv) include 22 terrain legs, the observatory circuit and two access paths. They total 11,904.1 m. The steepest sampled walk reached 12.7° at S3–S4. The capsule at 1.65 m eye height checked both 1.5 m shoulders at 20,848 sections. Maximum side rise was 0.366 m. [40 direct chords](RouteSurvey.csv) remain planning measurements. Seven walking legs require decks or bridges. The 85.2° R3–R4 chord still needs a stair alignment.
- [90 ground plots](../../terrain/parcels.csv) stayed dry within ±0.16 m of floor grade. Four piers and two cavern inserts need separate geometry. [Entrance survey](AccessSurvey.csv) covers 89 walks from the site centres and the last approach from the C-07 bridge landing. All 270 short approach tests reached the threshold and stopped at the blocker. Check retaining walls around S-10, S-09, S-11, B-19 and R-01.

## Open work

The measuring capsule covers terrain and simple wall volumes. Production locomotion, interiors, thresholds and collision with the final assets still require testing. The gorge rocks, rim skirt and vegetation are visual. Review contact, collision, overhangs and LOD before production. Inspect tree transitions and ground coverage from the trail. Plume strands use a 9.81 m/s² ballistic fall. Spray, foam, field boundaries, tree shadows and reflections are approximations. Check the headwater banks, repeated rock forms, waterfall lip and distant vegetation at gameplay speed. Check performance on target hardware. R5 needs a separate undercroft and R-B remains underground. Flight, vessels, bridges, stairs, cave, lift and production dressing remain open. No asset approval or cross-lane integration is implied.
