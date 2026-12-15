# SK-23 · Cloudwood standing timber · Fern
**Batch 04 · 2/2 authored, imported and restored from archive.** [Order #40](https://github.com/DPINE8302/Skykeeper/issues/40) · [Integration notes](README.md) · [v001 receipt](v001.json). [OneDrive website fresh download](https://github.com/DPINE8302/Skykeeper/issues/40#issuecomment-7745033631) verified byte-for-byte by Alise. CORE owns Unity and site acceptance.

![Near models](Preview/SK-23_Showcase.jpg)

| Asset | Dimensions XYZ (m) | LOD0 / 1 / 2 triangles | Trunk-only capsule |
| --- | --- | --- | --- |
| [TRE-03 Cypress](Tests/TRE-03_import.json) | 2 × 11 × 2 | 4,944 / 992 / 160 | R .24 H 4.35 m |
| [TRE-12 Dead snag](Tests/TRE-12_import.json) | 2 × 8 × 2 | 4,984 / 946 / 152 | R .36 H 4.85 m |

[Four views](Preview/FourViews.jpg) · [LODs](Preview/LODs.jpg) · [Materials](Preview/Pigments.jpg) · Wires [03](Preview/TRE-03_wire.jpg) / [12](Preview/TRE-12_wire.jpg) · [Player scale](Preview/C5_Transect.jpg) · [Eyes](Preview/C5_Eye.jpg) · [Walk](Preview/Walk.jpg) · [Root](Preview/C5_Root.jpg) · [Fungi](Preview/C5_Margin.jpg) · [Clearance & light](Preview/GroundWind.jpg).

**Changes:** corrected folded cypress foot normals and simplified the initial 176-triangle far crown. Split seven conflicting normals around the snag's fractured rim, reduced shelf tessellation. [245 + 79 connected near parts](Tests/profile.json) and [all cypress levels connected at 12 offline wind phases](Tests/wind.json), counting whole spray triangles. Reset the inspection camera to restore a true orthographic overview.

**Neutral stand:** [630 contacts](Tests/raycasts.json) on 18° ground, [1,272 directional rays](Tests/aperture.json) including 318/318 vertical clear. [Six swept volumes](Tests/traversal.json) clear, ≥2.480 m from route to wind-padded bounds, ≥2.035 m between crowns. [Capsules](Tests/capsules.json) are integration recipes, not live engine components. The stand demonstrates foot fitting, not world changes. [36,534 corner signatures](Tests/corners.json) and [six GLBs/five maps rebuilt identically](Tests/repeat.json). CORE reviews native terrain fit, flight and player volumes, mip coverage, motion, transitions and Mac performance.

**SK-23-v001.zip** • 78 entries • 14,081,661 B • SHA-256 `e7db0a4b8e5ee41c6ad51cc3fa5c57c67fcf0a740a3b109eeaabe0486cc36de0`. All 77 hashes checked on fresh extraction; two masters reopened and bank test repeated. No production binaries in Git.

