# RF-03 · A connected continent with a local gorge

CORE · Mac · [Unity setup and controls](../../Unity/README.md) · [work/RF-03](https://github.com/DPINE8302/Skykeeper/tree/work/RF-03) · terrain review pending

**ฉบับทดลอง** ใช้แผ่นดินต่อเนื่องทั้งหกภูมิภาค เก็บหุบเหวไว้ใกล้ Blue Arch แม่น้ำหลักจากภูเขาหิมะไหลอ้อมปากเหวลงไปทางสวน ลำน้ำสาขาแยกลงน้ำตก กด 0 ดูทั้งโลก และ 1–4 ดูริมเหว ต้นน้ำ สวน และน้ำตก

## Design for review

The pre-Fracture landscape sets the scale. From the southwest the lighthouse and orchard lead into an inhabited valley. The main channel descends from a snowfield tarn at 1,008 m past the capital, bends west of the break and reaches the lower orchard basin at 144 m. The Cloudwood mill stream joins it downhill. A side channel splits at 461 m and drops to a 154 m plunge pool beside the future arch. Underground discharge is a design assumption. The two town lakes retain their independent levels of 364 m and 402 m.

Both ends of the gorge close within the land. Its direct displacement over 10 m covers 0.28 km², about 1.13% of land samples. This measures the fault operation before channels and site grading. The undercroft still requires an independent mesh. Keep the surface above R5 intact.

The [RF-03 grids and recipe](../../terrain) supersede the atlas relief and water **for this study only**. The original 1.2 site IDs, door transforms and camera references survive. The old atlas and public site remain available for comparison. Coordinate changes with integration before promoting this layout.

## Evidence and limits

- Unity 6000.7.0f1, URP 17.7.0, macOS Metal. Rebuilt from staged sources, reopened the scene, compared heights and cutouts, probed ground under all 39 sites and checked off-land collision at the southwest corner. Counted 96 door anchors. Play Mode cycled the overview, 14 atlas poses and 4 survey views. No standalone app.
- The generator samples each channel centre every 2 m. All three stayed above the bed. The proposed profiles descend monotonically. This is a survey mesh with visual water motion. Flooding, buoyancy and discharge remain untested.
- [40 measurements](RouteSurvey.csv) sample straight lines at up to 2 m spacing. Seconds equal straight distance divided by planning speed. Grade is the maximum along the surface. Missing samples are gaps in the ground. A blocked eye line means terrain rises above the direct segment between anchors plus 1.65 m. Structures and vegetation are absent.
- L1–L2 reaches 17.8° and L3–L4 reaches 24.5°. Check the lighthouse sightline from the orchard using the actual tower height. R3–R4 reaches 84.4° and needs the planned switchback. R4 is at 191 m. R5 reserves a chamber at 180 m under surface terrain near 487 m. R-B is a future interior pose.
- Next review the river banks, town approaches, C3 bridge and R4 landing at player scale. Test the stair route and door clearance after reviewed meshes arrive. RF-01/02 flight and vessel handling, traversable paths, cliff undersides, production dressing and Mac performance remain open. No building, environment asset or character acceptance changes.
