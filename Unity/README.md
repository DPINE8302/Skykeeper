# Skykeeper Refresh · RF-03

เปิดโฟลเดอร์ `Unity` ใน Unity Hub ด้วย 6000.7.0f1 แล้วเลือก **Skykeeper → RF-03 → Build or refresh terrain study** จากนั้นกด Play ใช้ลูกศรซ้ายขวาเปลี่ยนมุมกล้อง และกด 0 กลับไปดูแผนที่ทั้งโลก ไฟล์ใน `Assets/Generated` จะถูกเขียนทับเมื่อสร้างใหม่

## Open the study

1. Check out [work/RF-03](https://github.com/DPINE8302/Skykeeper/tree/work/RF-03) with the [site register](../docs/data/blueprint.json) and [watershed revision](../terrain). Open this Unity folder in **6000.7.0f1**. The project uses URP 17.7.0 and Input System 6.7.0.
2. Choose **Skykeeper → RF-03 → Build or refresh terrain study**. The command verifies the inputs, creates the study and reopens it for physics checks. It sets the generated scene first in this project's local build list. After the first run, open `Assets/Generated/Watershed9/Refresh.unity` directly.
3. Select **Sites** with Scene gizmos enabled to see planned connections. Yellow marks walking, cyan marks ship travel and magenta marks other modes. Expand the region and site to find each building's door transform. The local +Z axis points inward.
4. Press **Play** and focus Game view. Use **← / →** to cycle through the atlas shots, **0** for the overview, **1** for the rim, **2** for the snowfield, **3** for the orchard, **4** for the falls, **WASD** to fly, **Q/E** for altitude and right drag to look around. Hold Shift for 420 m/s or Control for 3.6 m/s. Flight is the default. The underground shot R-B requires a chamber that has yet to be built.

**V** ดูภาพรวมทั้งหกมุม · **N** จุดเดินในภูเขา · **T** ทางเข้าชุมชน · **J** จุดตรวจแม่น้ำ · **U** ซ่อนผิวน้ำเพื่อดูท้องน้ำ · **Y** เปิดตารางพิกัดและดูความลึกที่เมาส์ชี้

| Key | Terrain inspection |
| --- | --- |
| V | Cycle six regional views, starting with the ice-to-orchard overview. |
| I | Inspect the east shoulder, mill landing, eastern spur, ice divide, south wall and west rim. |
| J | Visit the inlet, orchard, rapids, mill junction and shallows. |
| U | Hide the water and spray. Inspect the actual bed with 1 m depth contours. Sand gives way to teal and deep blue. Collision stays enabled. |
| Y | Overlay the 512 m grid. Point at ground to read tile, X, Z, elevation and slope. Over a wet bed the readout also shows vertical depth. |
| N / T | Cycle four mountain and seven town views at eye height. |
| R / L / O | Cycle four orchard banks, tour the watersheds or follow the observatory lake circuit. |

**M** ดูขอบเกาะจากด้านบน · **H** แหลมประภาคาร · **G** มองย้อนแสงตามแนวเหว · **5** ลานเมืองหลวง · **6** ระดับสายตาในเมือง · **7** สวน · **8** สันเขา · **9** ที่ราบลุ่มและต้นน้ำ

**3** ดูโค้งแม่น้ำ · **R** สลับสี่จุดริมแม่น้ำ · **6 / 7** ดูถนนเมืองหลวงและหมู่บ้านจากระดับสายตา · **F** สลับเดินอิสระและบิน · **B** เปิดหรือปิดกล่องทดสอบขนาดอาคารขณะบิน

**F** places the camera 1.65 m above the terrain collider at the current horizontal position. An invalid start falls back to the orchard street. Right drag to look. Use **WASD** at 1.5 m/s or hold Shift for 3 m/s. Movement samples at most 22 cm apart, checking the ground, water mesh, the next 65 cm and a 0.64 m wide, 1.8 m high capsule against the 90 floor volumes. The survey stops at steep grades, unsupported edges, water and blocked lots. The survey has no jump or fall simulation. Volumes remain visible while walking. **B** toggles their visibility during flight. The dark marks show planned entrances. Their walls stop the survey at the threshold. They are disposable scale references.

**Tab** cycles landscape, neutral ground and 10 m contours with building outlines, doorways and walking guides. **P** enters or leaves the guided camera at eye height 1.65 m. Press **W/S** to follow or reverse at 1.5 m/s, Shift for 8 m/s, and **[ / ]** to switch routes. Look around while paused. Use the number keys to return to flight. The guided camera follows terrain height. Switch to F to check clearance off the line.

The terrain, water and rim generate in the Editor. Enter Play Mode for the tree and ground-cover tiles. The near layer is limited to a 9 × 9 neighbourhood of 24 m tiles, seeded in world space. It loads up to three tiles per frame in normal use. The inspection command can synchronously populate a view for testing. Distant trees retain a cheaper representation. Check transitions during flight and after large jumps.

## GitHub workflow

The [atlas anchors](../docs/data/blueprint.json), the four [RF-03 rasters](../terrain), Unity settings and generator define the study. Pull the latest reviewed changes before regenerating. Keep authored scenes and prefabs with their metadata outside `Assets/Generated`. The menu replaces the disposable scene and terrain. Generated GUIDs are local. Resolve future placement by site and door ID instead of referencing these generated objects across projects.

One metre per unit. +X east, +Z north, +Y up. Southwest origin (−4096, 0, −2304). Size 8192 × 1600 × 4608 m. The 2049² grid runs south to north at 4 × 2.25 m spacing. Every ground cell requires four land corners. Water quads require four nonzero stage samples. Their dry fringes sit below ground. The atlas and Unity require the same 2049² dimensions and all four SHA-256 values. Physics samples the revised surface at the original anchors. Keep architectural Y values separate.

## Reproduce the checks

Run from the repository root with UNITY pointing at the Editor executable. Use a graphics device for these commands and close any other Editor using this project.

```sh
"$UNITY" -batchmode -quit -projectPath "$PWD/Unity" -executeMethod Skykeeper.Editor.WorldStudy.Build -logFile -
"$UNITY" -batchmode -quit -projectPath "$PWD/Unity" -executeMethod Skykeeper.Editor.GroundAudit.Run -logFile -
"$UNITY" -batchmode -projectPath "$PWD/Unity" -executeMethod Skykeeper.Editor.StudySmoke.Run -logFile -
```

**Validate saved study** reopens the scene, checks heights, holes, 39 sites, 96 anchors and 69 poses, then raycasts both banks, the centre and the deepest sample in each of 952 river sections. It writes `Library/RouteSurvey.csv` and `Library/WalkSurvey.csv`. The second command checks the saved collider at one-metre centres and on each side of every sector line. Its per-tile summary is `Library/GroundSurvey.csv`. Rim checks require a matching top vertex on the saved terrain for every cliff column, one strip per exposed cell edge, descending columns and non-degenerate faces. The rim below ground remains visual.

The Play Mode command captures the landscape, street envelopes, clay, contours, grid and exposed bed under Library. It tests all 25 walks and both shoulders, checks 90 ground entrances three ways, rejects blocked spawns and verifies that hiding water still prevents a walk into the channel. It writes `Library/AccessSurvey.csv`. Compare all four surveys with [the RF-03 results](../worklanes/02-world-geography/README.md).

For a matched shot use `Study-58.png` through `Study-62.png` and add 500 for the corresponding exposed bed. `Study-52.png` is the overview and `Study-525.png` the grid. Frames 63–68 cover the six local inspections. These native frames stay local.
