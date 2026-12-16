# Skykeeper Refresh · RF-03

เปิดโฟลเดอร์ `Unity` ใน Unity Hub ด้วย 6000.7.0f1 แล้วเลือก **Skykeeper → RF-03 → Build or refresh terrain study** จากนั้นกด Play ใช้ลูกศรซ้ายขวาเปลี่ยนมุมกล้อง และกด 0 กลับไปดูแผนที่ทั้งโลก ไฟล์ใน `Assets/Generated` จะถูกเขียนทับเมื่อสร้างใหม่

## Open the study

1. Check out [work/RF-03](https://github.com/DPINE8302/Skykeeper/tree/work/RF-03) with the [site register](../docs/data/blueprint.json) and [watershed revision](../terrain). Open this Unity folder in **6000.7.0f1**. The project uses URP 17.7.0 and Input System 6.7.0.
2. Choose **Skykeeper → RF-03 → Build or refresh terrain study**. The command verifies the inputs, creates the study and reopens it for physics checks. It sets the generated scene first in this project's local build list. After the first run, open `Assets/Generated/Refresh.unity` directly.
3. Select **Sites** with Scene gizmos enabled to see planned connections. Yellow marks walking, cyan marks ship travel and magenta marks other modes. Expand the region and site to find each building's door transform. The local +Z axis points inward.
4. Press **Play** and focus Game view. Use **← / →** to cycle through the atlas shots, **0** for the overview, **1** for the rim, **2** for the snowfield, **3** for the orchard, **4** for the falls, **WASD** to fly, **Q/E** for altitude and right drag to look around. Hold Shift for 420 m/s or Control for 3.6 m/s. This is a free camera. The underground shot R-B requires a chamber that has yet to be built.

## GitHub workflow

The [atlas anchors](../docs/data/blueprint.json), the three [RF-03 rasters](../terrain), Unity settings and generator define the study. Pull the latest reviewed changes before regenerating. Keep authored scenes and prefabs with their metadata outside `Assets/Generated`. The menu replaces the disposable scene and terrain. Generated GUIDs are local. Resolve future placement by site and door ID instead of referencing these generated objects across projects.

One metre per unit. +X east, +Z north, +Y up. Southwest origin (−4096, 0, −2304). Size 8192 × 1600 × 4608 m. The 1025² grid runs south to north at 8 × 4.5 m spacing. Every ground cell requires four land corners. Water quads require four wet vertices. The old atlas elevations describe an earlier design. Physics samples the revised surface at the original anchors. Keep architectural Y values separate.

## Reproduce the checks

Run from the repository root with UNITY pointing at the Editor executable. Use a graphics device for both commands and close any other Editor using this project.

```sh
"$UNITY" -batchmode -quit -projectPath "$PWD/Unity" -executeMethod Skykeeper.Editor.WorldStudy.Build -logFile -
"$UNITY" -batchmode -projectPath "$PWD/Unity" -executeMethod Skykeeper.Editor.StudySmoke.Run -logFile -
```

**Validate saved study** reopens the saved scene. It compares heights and holes with the three verified source grids, probes collider elevations, checks the review poses and writes `Library/RouteSurvey.csv`. The second command enters Play Mode, cycles poses, captures the overview, L-A, R-A and four survey views under Library and exits. Check the log and inspect the frames. See [results and open work](../worklanes/02-world-geography/README.md).
