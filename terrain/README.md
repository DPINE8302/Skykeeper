# RF-03 watershed 9

[Open the Unity study](../Unity) · [Survey and limits](../worklanes/02-world-geography)

The Unity generator reads the four committed grids directly. To change geography, run these from the repository root with NumPy 1.26.4, SciPy 1.13.1 and clang++ with C++17 support.

```sh
python3 -B terrain/landscape.py
python3 -B terrain/trails.py
python3 -B terrain/check_coast.py
python3 -B terrain/check_banks.py
python3 -B terrain/sections.py
python3 -B terrain/perimeters.py
python3 -B terrain/tiles.py
python3 -B terrain/river_sections.py
python3 -B terrain/faces.py
```

The second command runs the parcel audit in check.py and exports the dry-route search. Review revision.json and all four grids together. Regenerate the Unity study and refresh all four Unity survey CSVs after changing any input. Update the [public atlas](https://dpine8302.github.io/Skykeeper/#atlas), developer downloads and the Unity revision together. Use the latest published terrain for placement.

## Outline and relief

The [coastal spline](coast.py) follows the western harbour, north ridge, eastern buttresses, south lake and lighthouse cape. The three bands of coves and rocky recesses taper into the cloud banks. [Check the grid](check_coast.py) after each outline edit. The script reconstructs solid cells from four neighbours, rejects disconnected ground and holes, then measures margins for water, trail vertices and sites. The cliff skirt follows the same grid edges. It is visual and provides no walkable surface beyond the contour.

The highlands use a cropped [USGS 3DEP 1/3 arc-second elevation model](https://data.usgs.gov/datacatalog/data/USGS%3A3a81321b-c153-416f-98b7-cc8e5f0e17c3) from the Sierra Nevada. Source tile [n37w119](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n37w119/USGS_13_n37w119.tif), 2026-06-11 object, columns 6884–8419, rows 3533–5580. Sierra.u16 is the public-domain 1536 × 2048 sample in decimetres, little-endian. Its SHA-256 is `f9fbc6526927e4170064376fec5bfa7173d3c7e56f35d9f98c732a225b6c20c0`. The optional [source refresh](source_highlands.py) uses Rasterio and network access. The current tile can change. Normal builds use the committed window offline.

The relief function subtracts local and regional averages, rotates the remaining rock ribs and blends them above 690 m. Heights, spacing and alignment are adjusted for the game's summit and valley limits. The river floor and coastal edge stay protected.

## Scale and drainage

The first pass works at 8 × 4.5 m spacing. The ridges descend into a glacial trough with hanging valleys, inspired by the [geology of Yosemite](https://www.nps.gov/yose/learn/nature/geology.htm). The river widens into the lower valley with asymmetric banks following the [USGS meander description](https://www.usgs.gov/educational-resources/find-feature-meander).

[Priority-Flood](https://arxiv.org/abs/1511.04463) routes across depressions. Eight neighbours use metre distances. A [stream-power approximation](https://landlab.readthedocs.io/en/latest/generated/api/landlab.components.erosion_deposition.shared_stream_power.html) scales incision with the square root of contributing area times slope. Fourteen erosion passes include slope transport. Broadening the cuts avoids incising a single pixel at a time. Coefficients are art controls. After the high relief pass, a second routing on the reshaped ground cuts tributaries by up to 31.64 m before road grading. The final routing diagnostic on the coarse grid measured 15.96 km² contributing to water and 6.81 km² to the coast. It filled 37,185 dry grid samples by more than 10 cm for routing. This is an intermediate depression count. Rainfall, transport over time and a water balance remain unmodelled.

The [uplands](uplands.py) retain narrow rock divides and broader troughs. [Escarpments](escarpments.py) and [town grading](streets.py) shape the terrain at different scales. Compare the [NPS examples of arêtes and horns](https://www.nps.gov/articles/nunataksareteshorns.htm) and [glacial valleys](https://www.nps.gov/articles/ushapedvalleysfjordshangingvalleys.htm). [Trail design guidance](https://www.fs.usda.gov/sites/default/files/fs_media/fs_document/trail-maintenance-notebook.pdf#page=64) informed the use of traverses and grade changes. Angle limits here are in-game review targets.

The export refines the surface to 2049² at 4 × 2.25 m spacing. X increases eastward and rows run south to north. Relief and water use little-endian unsigned 16-bit elevations spanning 0–1600 m. Zero water means dry. Land is one byte per vertex. Ground stores three bytes per vertex for site reservations, runoff concentration and bank proximity. Each manifest entry is SHA-256 of the raw bytes.

## Orchard section

The main channel passes south of the L2 plots. The [grading pass](floodplain.py) follows the water level along the bend. It limits elevation changes along and across the grid, keeps the streets and foundation pads, and blends shallow gravel into a bench and the older river terrace. The rapids descend to the separate landing. The mill and trunk share a level at their junction. The mid-valley shoulders carry a reduced, filtered component of the same measured relief as the high peaks.

[Bank checks](check_banks.py) use the serialized terrain and water, with grid gradients in metres. The orchard window is X −2590 to −2010 and Z −960 to −620. The downstream window is X −2050 to −1550 and Z −1350 to −755. Each sample band extends from the nearest wet vertex. Pass an earlier terrain directory as the first argument for comparison. These grid slopes are distinct from the longitudinal walk angles measured by Unity.

## Channel, lake floor and outlet

[Guide points](courses.py) establish the course and starting dimensions. [River sculpting](river.py) runs after street grading. It projects terrain samples onto the nearest channel in metre space and uses curvature to locate the inner bar and outer scour. Pool depth varies independently of width. The banks blend back into the graded floodplain. Ice and rock chutes, the orchard, mill and two separate lake floors use different profiles. At the lower basin a small gravel bar divides the inlet and tapers into a submerged tongue. The level at the mill junction is shared by both arms.

The shapes draw on [stream morphology and bank processes](https://www.tceq.texas.gov/downloads/publications/rg/swqm-procedures-manual-volume-2-rg-416.pdf/%40%40download/file/rg-416.pdf#page=116) and the [mechanics of mouth bars and branching](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2006JF000574). This is an authored height field and static free surface. Ripples and foam are visual. The study does not predict discharge, sedimentation rates or bank migration.

[Cross sections](river_sections.csv) are 10 guide metres apart. The guide parameter is cumulative straight-line distance between spline controls. Each section samples both ways in 0.5 m steps until the first shore, with bisection at the first zero crossing. Distances to banks are positive. The deepest offset is positive left looking downstream. The last two columns give the downstream unit vector in X and Z. Rise is ground height 10 m beyond each bank relative to its waterline. At a junction the cut can include a second reach. Drop uses horizontal distance to the next sample and is a percentage. A separate 2 m check follows the channel centrelines. The [audit](river_sections.py) also tests both sides of the mouth bar, the secondary arm and the variation in width and depth. Both Unity surfaces split each grid square southwest to northeast.

[Tile register](tiles.csv) indexes the continuous surface in 512 m squares, A–P west to east and 1–9 north to south. A site and a tile can share a label. Site K1 occupies tile J4. The terrain is one shared grid, so adjoining tiles use identical elevations at their edges. [Slope bands](sections.csv) classify dry points by proximity to water. [Perimeters](perimeters.csv) track the grade around reserved plots.

## Whole-surface check

[Finish](finish.py) projects the relief into slope limits that change with elevation, the meltwater corridor and the gorge. [Facet projection](facets.cpp) works directly on each triangle of the active cells, using the true X and Z spacing. It removes sharp local reversals and preserves the wet mask, foundations, door approaches and waterfall. The C3 landing has a short taper into the bank. The grade solve protects its final ten metres.

[Face audit](faces.py) evaluates the committed grid. For every solid quad it measures both triangle slopes and the change in normals across the diagonal and each shared side. The north and east edges are assigned to the cell which owns the measurement, including across tile boundaries. [Faces by sector](faces.csv) reports the steeper face of each cell. The coordinates point to that cell's centre. A turn angle is the difference between neighbouring normals, distinct from slope against horizontal.

For a reproducible comparison, pass a previous terrain directory to `python3 -B terrain/faces.py`. That prints the earlier results without applying the current art thresholds or overwriting the register. The fixed Fracture corridor is 465 < X < 2050 and within 183 m in Z of the authored canyon spline. The review limits are 60° outside the corridor, 55° on dry lower ground with southwest elevation below 600 m outside it, 40° at the rim and 87.5° overall. Turns must stay below 90° everywhere, 60° outside the canyon and 34° at the edge. These thresholds identify defects in this study. They do not guarantee walkability.

The 1 m physics survey runs on the saved Unity scene separately. The actual terrain resolution remains 4 × 2.25 m. Ground area uses the exact solid-cell count. Metre-centre counts depend on which side of the 2.25 m grid a sample falls on. The two quantities can differ slightly at the rim.

## Materials

The study uses [Poly Haven CC0 assets](https://polyhaven.com/license). [Rock Face 02](https://polyhaven.com/a/rock_face_02) supplies the exposed beds. Two pieces of [Rock Moss Set 01](https://polyhaven.com/a/rock_moss_set_01) break up the shore. The mesh subsets use little-endian vertex and index counts, eight floats per vertex for position, normal and UV, then 32-bit indices. [Rock Boulder Dry](https://polyhaven.com/a/rock_boulder_dry) and [Aerial Grass Rock](https://polyhaven.com/a/aerial_grass_rock) supply tiled colour and tangent-space normal detail. Source files for the study are in [Outcrops](../Unity/Assets/Outcrops).


The [Field](../Unity/Assets/Field) subset adds [Cliff Side](https://polyhaven.com/a/cliff_side), [Forest Ground 01](https://polyhaven.com/a/forrest_ground_01), [Grass Path 2](https://polyhaven.com/a/grass_path_2) and [Stony Dirt Path](https://polyhaven.com/a/stony_dirt_path) colour, normal, occlusion and roughness maps. [Fir Tree 01](https://polyhaven.com/a/fir_tree_01) provides twig, opacity and bark maps for the nearby procedural tree geometry. All five are from the same CC0 collection.
