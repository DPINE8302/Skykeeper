# Reproducing SK-10
Use a new copy, never the immutable delivery. Tested Blender 4.3.2, ordinary Python with NumPy, SciPy, Pillow and Matplotlib, Linux CPU EEVEE. Review source before executing. From package root:

    mkdir -p maps models qa renders
    python3 source/grain.py
    for stage in build check reopen; do
      blender -b --factory-startup -t 1 --python-exit-code 1 -P "source/$stage.py" -- QUA-04
    done
    for view in hero detail wire front side rear under; do
      blender -b --factory-startup -t 1 --python-exit-code 1 -P source/render.py -- QUA-04 "$view" 1140 8
    done

For comparisons, set KAI_DECK to the models folder of SK-04 v001. The walk script checks both reference hashes before analysis. No other production kit is duplicated here.

    export KAI_DECK=/path/to/SK-04/models
    blender -b --factory-startup -t 1 --python-exit-code 1 -P source/walk.py -- "$KAI_DECK"
    for view in context step eye; do
      blender -b --factory-startup -t 1 --python-exit-code 1 -P source/render.py -- B5 "$view" 1320 9
    done

For the original grid (Atlas docs/data at 2f31fcb594b84e46dde4944a71524c92b0061c56), leave Relief.raw, Water.raw and Land.u8 in the same read-only folder. The survey checks all three SHA-256 values; it never edits the source.

    python3 source/survey.py /path/to/docs/data
    python3 source/plates.py /path/to/docs/data

Context renders are cloud software-rendered studies, not Unity or in-world captures. The endpoint camera is illustrative. Environment details and recreated file hashes can vary; compare the checks against the archived originals. Draco compression was unavailable; plain self-contained GLBs were exported and independently read.
