# Refresh • playable continent

Local Unity integration on Apple silicon, branch `codex/skykeeper-world`, based on RF-03 at `4341fc0`. Keep the survey available separately. Local production inputs are the seven December Refresh working masters, individual Refresh deliveries and First Light runtime models. Original assets, generated game data, recordings and the music master remain outside Git. This is a playable integration review. The independent art decisions and cloud work orders stay open.

## Direction

Carry the split sun from the chipped blue tile under a hand to the ring seen from the deck. Warm ivory is common to all seven landmarks. The distance between a loved house and the machinery that serves it is the central theme. Find the keeper through things that have been handled, repaired, and left out for the next shift.

| Place | View on arrival | Reason to stay |
| --- | --- | --- |
| Lantern Isle | Apple boughs and warm road caps give way to the twin spillways. A white beacon stands away from the settlement against a broken blue ridge. | Follow water past terraces to the last house. Look back at its window from the flight deck. |
| Bellwake Haven | Cross the shadow of a crane into amber light. The returning curve of the quay frames the bell above the roofs. | A launch on the stocks, rope and cargo explain what a false signal costs. |
| Cloudwood | Pass through a low green arch. See the full scale of the old tree only across the rushing channel. | Trace the diverted water through the wheel and the glasshouses to the roots. |
| Sunspire | Follow a ribbon of gold uphill. Each heavy bronze mirror frames a smaller mirror and the prismatic tower. | Read the worn extra notch that let Aven reach the boat. |
| Moonreach | Wisteria and fluted stone lean over an indigo lake. The bright and reflected halves of a window share a line. | Find the lost bearing among the moving rings, books and reflected stars. |
| The ravine | Look down through the remains of the aqueduct into spray, from sunlit grasses to the dark cobalt arch. | Descend into the counterweight works and ride the head of water back to daylight. |
| The Crown | Rise through a city in stages. Houses, gardens, arcades and the snow line become a single great stair. | Return control to the five stations. Look back down the steps before flying home. |

## First integration observations

The introduction, door walk and turn were run in Unity Play Mode with scripted movement through the live controller. The opening reached dry footing by Lantern Lighthouse. The cottage walk showed an empty passage in the first test. A subsequent look at the six First Light landmark assemblies exposed a steep wall behind the bell tower, an obstructed lower stair and a dry western shore. Those comparisons are retained locally. Captures are from the Unity game camera. Input checks and posed camera inspections are separate activities.

The initial synchronized Lantern Isle sweep measured 500 frames after warm-up, 1920 × 1080, in Unity Editor on Apple M5 Pro. Mean 19.84 ms, median 13.88 ms, p95 39.16 ms. This includes a blocking one-pixel GPU readback and Editor work, and excludes an initial forced stream load. It is a development baseline for pass 05.

### Assembly and lighting review

The original views, local camera positions and measurements for passes 01 to 10 are retained under `Unity/Recordings/Continent/Development`. A fixed inspection that intersects the ground is kept as a failed view. It does not establish player access.

The lantern now joins the first eight occupied stages of LM01 to the glazed chamber, brass cap, working lens and armillary of ST01. Bellwake retains the quays and broad steps of LM02. Its timber frame gave way to ST02’s piers, mosaics, wheel and separate swinging bell. LM03 leads to the smaller ST03 seed archive across the former watercourse. The First Light solar court, lakeside observatory and upper sanctuary now serve different functions from their later towers. The first generation has six landmark assemblies. The gorge is represented in its field studies.

Pass 07 added individual sprays to the trees. The repeated Lantern comparison averaged 20.10 ms. The next pass added the high cloud volume, with a 19.95 ms mean on the same sweep. In pass 09 the lower half of the reflected scene appeared in the wrong place. Pass 10 was checked beside its mirror buffer at three lake and three harbour views after correcting the render projection. The cost of the corrected lake pass needs a repeat.

## Current post-Fracture landscape and flight

One ongoing game scene uses the existing 39 Watershed 9 sites. The painterly intact continent informs topography and the former flow of traffic only. The severed high aqueduct, redirected river, falls, deep channel and lower workings remain part of this same world.

### Visual checks 11–22

* On the first full-altitude flight, haze hiding most of the terrain proved to be a distance error. Integrating the density between eye and ground revealed both basins.
* The first new ridge was rejected in its entirety. Pass 15 restores the original heights around the western harbour. A trial behind the eastern ice basin in pass 17 produced a wall and was discarded. The retained fold detail is computed relative to local means inside the existing high basin. The sun rays and slope exposure are calculated from that final surface. At ground level the warm lit cliff and cool far snow still need refinement.
* The Clock House and quays are now embedded in neighbouring streets. Individual crane walks and stocked rooms have further dressing and access reviews pending. The near-white shipwright shed needed restoration of material graphs with no exported colour. The bell is suspended inside the new frame.
* Seven moving meshes make the cutter. Pass 16 exposed a shroud cutting the sail under load, limited forward vision and the poor orientation on disembarking. Passes 20–22 used active flight, turns, first-person helm, lake rise and the full automated opening followed by landing. The first view on foot faces the lantern. At the Rift, five old scree blocks intersecting the gallery cut were removed from play. The tunnel, lift and route still need full movement trials.
* Session 14 at the quay recorded 24.94 ms mean, 40.95 ms p95 and 860 MiB Unity allocations. The pass 19 snow approach ran in 20.81 ms mean, 25.88 ms p95 and 798 MiB. Both are 500 synchronized Editor frames after warmup. These are different scenes and conditions. Both are provisional.

### Elevation data

High alpine folds are derived from [swissALTI3D](https://www.swisstopo.admin.ch/en/height-model-swissalti3d), source swisstopo, and the retained Sierra reference in the Watershed 9 survey uses USGS 3DEP. The alpine script reads only two 2 m windows in LV95, caches their checksums outside Git, and derives local offsets above the existing watershed. [Source credit guidance](https://www.swisstopo.admin.ch/en/conditions-geodata) applies to captures and builds. The chart carries the source credit.
