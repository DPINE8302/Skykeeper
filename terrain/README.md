# RF-03 watershed 3

[Open the Unity study](../Unity) · [Survey and limits](../worklanes/02-world-geography)

The Unity generator reads the four committed grids directly. To change geography, run these from the repository root with NumPy 1.26.4, SciPy 1.13.1 and clang++ with C++17 support.

```sh
python3 -B terrain/landscape.py
python3 -B terrain/trails.py
```

The second command runs the parcel audit in check.py and exports the dry-route search. Review revision.json and all four grids together. Regenerate the Unity study and refresh both survey CSVs after changing any input. Keep the Refresh 1.2 atlas unchanged.

## Scale and drainage

The first pass works at 8 × 4.5 m spacing. The ridges descend into a glacial trough with hanging valleys, inspired by the [geology of Yosemite](https://www.nps.gov/yose/learn/nature/geology.htm). The river widens into the lower valley with asymmetric banks following the [USGS meander description](https://www.usgs.gov/educational-resources/find-feature-meander).

[Priority-Flood](https://arxiv.org/abs/1511.04463) routes across depressions. Eight neighbours use metre distances. A [stream-power approximation](https://landlab.readthedocs.io/en/latest/generated/api/landlab.components.erosion_deposition.shared_stream_power.html) scales incision with the square root of contributing area times slope. Fourteen erosion passes include slope transport. Broadening the cuts avoids incising a single pixel at a time. Coefficients are art controls. At the final routing pass 16.81 km² contributed to water and 7.88 km² to the coast. There were still 13,890 dry grid samples with more than 10 cm of depression fill. These numbers precede site grading. A rainfall event and water balance remain unmodelled.

The export refines the surface to 2049² at 4 × 2.25 m spacing. X increases eastward and rows run south to north. Relief and water use little-endian unsigned 16-bit elevations spanning 0–1600 m. Zero water means dry. Land is one byte per vertex. Ground stores three bytes per vertex for site reservations, runoff concentration and bank proximity. Each manifest entry is SHA-256 of the raw bytes.

## Materials

The study uses [Poly Haven CC0 assets](https://polyhaven.com/license). [Rock Face 02](https://polyhaven.com/a/rock_face_02) supplies the exposed beds. Two pieces of [Rock Moss Set 01](https://polyhaven.com/a/rock_moss_set_01) break up the shore. The mesh subsets use little-endian vertex and index counts, eight floats per vertex for position, normal and UV, then 32-bit indices. [Rock Boulder Dry](https://polyhaven.com/a/rock_boulder_dry) and [Aerial Grass Rock](https://polyhaven.com/a/aerial_grass_rock) supply tiled colour and tangent-space normal detail. Source files for the study are in [Outcrops](../Unity/Assets/Outcrops).
