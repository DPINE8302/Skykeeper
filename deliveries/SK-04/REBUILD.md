# Reproduction
Use a new local copy. Generators overwrite their own outputs. Tested on Blender 4.3.2 (Linux CPU / EEVEE), Python with NumPy, SciPy and Pillow; optional Inkscape for rasterising SVGs. No service or downloaded art required for geometry. Read source before running.

From this directory:

    python3 source/grain.py
    for id in QUA-01 QUA-02 QUA-03; do
      blender -b --factory-startup -t 1 --python-exit-code 1 -P source/build.py -- "$id"
      blender -b --factory-startup -t 1 --python-exit-code 1 -P source/check.py -- "$id"
    done
    blender -b --factory-startup -t 1 --python-exit-code 1 -P source/orientation.py
    blender -b --factory-startup -t 1 --python-exit-code 1 -P source/section.py
    blender -b --factory-startup -t 1 --python-exit-code 1 -P source/render.py -- QUA-02 hero 1280 16

Use hero, wire, front, side and rear for single-ID inspection. For B5 use dry or context. For the comparative dry-fit only, set FINN_GLB and FINN_UCX to the actual approved-for-test SK-01 pair matching the SHA values in qa/Mating.json. No ship file is duplicated here.

    export FINN_GLB=/path/to/SK-01_LOD0.glb
    export FINN_UCX=/path/to/SK-01_Collision.glb
    blender -b --factory-startup -t 1 --python-exit-code 1 -P source/mate.py -- "$FINN_GLB" "$FINN_UCX"
    blender -b --factory-startup -t 1 --python-exit-code 1 -P source/clearance.py -- "$FINN_GLB" "$FINN_UCX"
    blender -b --factory-startup -t 1 --python-exit-code 1 -P source/render.py -- B5 dock 1360 10

Compressed .blend files include native editable components and all tiers. Blender headers, timestamps, hardware and raster output may differ; validate by dimensions, materials, checks and individual source/version hashes. Draco is not used; plain GLB imports succeeded. Initial headless Cycles denoising was unavailable; the final studio views were rebuilt in EEVEE. A prior non-denoised three-bay WIP is retained on the branch, not counted as a delivery.
