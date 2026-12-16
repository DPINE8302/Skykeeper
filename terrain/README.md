# RF-03 watershed 2

The [Unity study](../Unity) loads the committed grids directly. [Review the proposed geography and measurements](../worklanes/02-world-geography/README.md).

For terrain authors, run `python3 -B terrain/landscape.py` from the repository root to regenerate all three grids and revision.json. Tested with NumPy 1.26.4 and SciPy 1.13.1. Review binary changes and checksums together. Preserve the original atlas. Regenerate the Unity study after any grid change and refresh the route survey.

The recipe uses site coordinates and a softened exterior mask, a broad height field fitted across ridges and passes, a local tapered rupture and descending water profiles. It reads no painted image. Relief and water store 1025 × 1025 little-endian unsigned 16-bit samples spanning 0–1600 m. Water zero is dry. The water mesh extends slightly into the banks. Land stores one byte per vertex. X increases eastward. Rows run south to north.
