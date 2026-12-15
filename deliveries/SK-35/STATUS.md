# SK-35 • Two layers of Cloudwood
**Fern · Batch 06 · #63 · v001**. Two C5 source candidates ready for CORE review. [OneDrive website fresh download](https://github.com/DPINE8302/Skykeeper/issues/63#issuecomment-7745413050) verified byte-for-byte by Alise.

![Two layers of Cloudwood](Preview/SK-35_Showcase.jpg)

| Model | Atlas XYZ, m | Triangles 0 / 1 / 2 | Trunk recipe |
| --- | --- | --- | --- |
| [TRE-04 • Silver fir](Preview/TRE-04_wire.jpg) | 5 × 14 × 5 | 4,990 / 996 / 160 | R .35 H 3.96 m |
| [TRE-08 • Hazel](Preview/TRE-08_wire.jpg) | 4 × 5 × 4 | 4,738 / 984 / 160 | R .35 H 2.29 m |

[Four directions](Preview/FourViews.jpg) · [LODs](Preview/LODs.jpg) · [Materials](Preview/Pigments.jpg) · [Cones](Preview/C5_Cones.jpg) · [Roots](Preview/C5_Feet.jpg) · [Low leaders](Preview/C5_Margin.jpg) · [Scale](Preview/C5_Eye.jpg) · [Walk](Preview/Walk.jpg) · [Wind](Preview/GroundWind.jpg) · [Full notes](README.md)

![12 placements on the 18° neutral bench](Preview/C5_Transect.jpg)

### Measurements
- Six imports and two [master reopens](Tests/reopen.json). [36,084 position and UV signatures](Tests/corners.json) matched; Blender byte colour conversion deltas below .00446 in linear channels. [15 regenerated files](Tests/repeat.json) matched byte-for-byte.
- Filled regular upper fir gaps with staggered inner shoots. Enlarged hazel rosettes, retuned far planes and improved the weakest side-area ratio from .742 to [.885](Tests/silhouettes.json). [Twelve deformation samples](Tests/wind.json) preserve each contact graph, counting cutouts as whole triangles.
- [472 root checks](Tests/raycasts.json), [six 36.4 m sweeps](Tests/traversal.json), [438/438 clear vertical rays](Tests/aperture.json). Low branches project beyond trunk collision. [Flat-ground visual setbacks](Tests/approach.json): player centre >3.015 m from fir and >2.520 m from hazel. Not proposed collider sizes.
- [Manifest](v001.json) · 26,631,957 bytes · SHA-256 `ae2c722b839351647cb993146a6abea91b619c3864b3a5fe34dd1da2891f4395`. Fresh extraction checked 83 hashes and repeated master reopen and bank tests.

**CORE**: native capsule, terrain and branch clearance, alpha mips, crossfades, wind, URP and Mac pending. No actual site placement, Heart Tree change or self-approval.

